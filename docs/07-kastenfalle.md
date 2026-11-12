# 07 – Eigene Kastenfalle: Gerüst und Auslösemechanik

**Stand 12.11.2026: Planung, Rev. 13 des Modells (zweite Tür hinten statt Rückwand, Riegel per Hand, Lichtschranken-Bohrung Ø 9; jedes Teil eine eigene Komponente, einzeln als STEP exportierbar; Boden mit Stirn- und Heckbrett verschraubt; [Bodenspule](#bodenspule) des Chip-Lesers in der Unterseite des Bodens).** CAD-Modell: [`cad/Kastenfalle`](../cad/README.md#kastenfalle). Noch nichts gebaut oder gemessen. Das Polycarbonat liegt im Warenkorb, siehe [Bestellung](#bestellung-polycarbonat).

Die Falle des Vereins ([01](01-falle-bestand.md)) bleibt unverändert. Hier wird eine **eigene Kastenfalle** geplant.

## Vorgaben

- Innenraum **750 × 250 × 250 mm** (L × B × H)
- Gerüst aus **Spanplatte**, selbst gesägt
- **Dach und Seitenwände aus Polycarbonat** (Zuschnitt bestellen), **ins Holz eingenutet** statt außen aufgeschraubt, damit Stöße beim Tragen das Holz treffen und nicht das Polycarbonat
- **Kleine Lüftungslöcher in den Polycarbonatteilen**, höchstens Ø 30 mm
- Auslösung mit einem **Elektromagneten**, der **oben auf der Falle** sitzt und nicht nach vorn übersteht
- **Tür: eine einzelne Polycarbonatplatte** in einer Führung aus 3D-Druck- oder Aluminiumteilen
- **Hinten eine zweite Tür statt der Rückwand**, um die Katze von beiden Seiten herauszuholen. Ohne automatischen Mechanismus, ein Riegel per Hand reicht
- **Beim Schließen darf der Schwanz auf keinen Fall eingeklemmt werden** (siehe [Schwanzschutz](#schwanzschutz-nachrechnung))

## Aufbau

```
 Seitenansicht, vorn links, hinten rechts

         Tür vorn (gespannt)                                  Heckbrett
             │ Stirnbrett                                         │ Tür hinten (zu)
             │ │   Hubmagnet + Halter                             │ │
             ▼ ▼   ▼                                              ▼ ▼
             ║ ┃                                                  ┃
           ──╫─╂─┬┬──────┐       ← Riegelstift                    ┃ ● ← Steckbolzen (zu)
             ║ ┃ └┴──────┘                                        ┃ ║
             ║ ┣━━━━━━━━━━ Dach (Polycarbonat, gelocht) ━━━━━━━━━━┫ ║
               ┃▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀ Oberholme ▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀┃ ║
                     Seitenwände aus Polycarbonat, gelocht          ║
 Öffnung 190 × 220                                   Napf           ║  Öffnung 190 × 220
         Spalt 25 mm                                 ▄▄▄            ║  Spalt 25 mm
           ━━━━━━━━━━━━━━━━━━━━ Boden (Spanplatte) ━━━━━━━━━━━━━━━━━━━━
```

**Gerüst aus Spanplatte:** Boden, Stirnbrett, **Heckbrett** und zwei **Oberholme** (750 × 44 × 19 mm) an den oberen Längskanten. Stirn- und Heckbrett sind gleich: unten die Türöffnung, oben führen sie die angehobene Tür. Alle Holzteile sind 283 mm breit bzw. außen bündig, also breiter als der Kasten aus Polycarbonat.

## Polycarbonat in Nuten

```
 Querschnitt, linke Längsseite oben und unten

             Dach: liegt auf, 10 mm eingerückt
   ══════════════════════════════════╗
             ┌───────────────────────┴──┐
             │      Oberholm    ┌─┐     │
             └──────────────────┤ ├─────┘  ← Nut 5 × 8 mm unten im Oberholm
     Innenraum                  │ │
                                │ │  ← Seitenwand 4 mm, steckt oben und unten 6,5 mm tief
                                │ │
   ┌────────────────────────────┤ ├─────┐
   │      Boden                 └─┘     │  ← Nut 5 × 8 mm oben im Boden
   └────────────────────────────────────┘
                                   ◄12►  Holz außen neben der Nut, steht 12,5 mm über
```

- **Seitenwände** stecken ringsum in Nuten: unten im Boden, oben im Oberholm, vorn im Stirnbrett, hinten im Heckbrett. Außen bleiben 12 mm Holz stehen, das Holz steht also 12,5 mm über die Platte. Eine Wand oder ein Türrahmen trifft zuerst das Holz. Die Lichtschranken sitzen in dieser Vertiefung auf dem Polycarbonat, dort läuft auch das Kabel der Bodenspule nach oben.
- **Dach** liegt auf den Oberholmen und ist seitlich 10 mm von den Außenkanten eingerückt. Vorn und hinten steckt es in einer Nut in Stirn- und Heckbrett. Es liegt bewusst nicht in einer Nut zwischen den Holmen, sonst entstünde oben eine Wanne, in der Regen steht und durch die Lüftungslöcher in die Falle läuft.
- **Nuten:** 5 mm breit (Plattendicke + 1 mm), 8 mm tief, 12 mm von der Außenkante. Sie liegen alle in Plattenflächen, keine in einer Spanplattenkante, dort würde die Spanplatte ausbrechen. Am Nutgrund bleiben je Seite 1,5 mm Luft. Polycarbonat dehnt sich bei 40 K Temperaturunterschied auf dieser Länge um ca. 1 mm je Seite.
- **Werkzeug:** Oberfräse mit 5-mm-Nutfräser oder Tischkreissäge (zwei Schnitte nebeneinander). Durchgehende Nuten (Boden, Oberholme) gehen auch mit der Säge. An Stirn- und Heckbrett enden die Nuten über der Seitenwand (bei 239 mm Höhe) bzw. neben dem Dach. Das geht am einfachsten mit der Oberfräse. Mit der Säge durchgehend nuten und den sichtbaren Rest oben mit einer Leiste füllen.

## Verschraubung

- **Die Seitenwände brauchen keine Schrauben.** Sie sind auf allen vier Seiten gefangen und können weder nach innen noch nach außen. Löcher wären nur im 6,5 mm schmalen Rand in der Nut möglich, dort würde das Polycarbonat ausreißen. Gegen Klappern einen Streifen dünnes Dichtband (Moosgummi, 1 mm) oder ein paar Tupfer Silikon in die Nut geben.
- **Dach mit Spax:** Löcher **Ø 7 mm** (1,5 mm Luft je Seite gegen ca. 1 mm Wärmedehnung), Halbrund- oder Linsenkopf mit **Karosseriescheibe 4,3 × 15**. Kein Senkkopf direkt auf das Polycarbonat und die Löcher nicht ansenken, der Kegel drückt die Platte auseinander. Nur handfest anziehen.
- **Druckteile** (Führungsschienen, Magnethalter): Löcher Ø 4,5, Spax mit Linsen- oder Senkkopf.
- **Das Holz wird untereinander verschraubt** und hält damit alles zusammen: Boden von unten in Stirn- und Heckbrett, je Wange neben der Türöffnung eine Spax 4 × 50 mit Senkkopf, 106 mm neben der Mitte. Mehr passt in die 46,5 mm breite Wange nicht: Außen liegt die Seitenwandnut, und 20 mm über dem Boden geht die unterste Schraube der Führungsschiene quer durch das Brett (zur Bodenschraube bleiben 6,75 mm). Vorn und hinten hält je Seite eine lange Schraube (4 × 50) durch Führungsschiene und Brett den Oberholm, in 240 mm Höhe und 117 mm neben der Mitte. Alle Schrauben von außen vorbohren (Ø 2,5 mm), keine Spitze darf in den Innenraum ragen.

| Wo | Stück | Spax | Einschraubtiefe | Spitze bleibt vor der Innenseite |
|---|---|---|---|---|
| Dach in die Oberholme, 20,5 mm vom Dachrand | 12 | **4 × 20** | 16 mm | 3 mm (Holm nur 19 mm dick) |
| Führungsschienen in Stirn- und Heckbrett | 24 | 4 × 25 | 13 mm | 6 mm |
| Führungsschienen durch Stirn- bzw. Heckbrett in die Oberholme | 4 | 4 × 50 | ca. 19 mm in den Holm | – |
| Magnethalter von hinten ins Stirnbrett | 2 | **4 × 20** | 14 mm | 5 mm |
| Boden von unten in Stirn- und Heckbrett, je Wange eine, 106 mm neben der Mitte | 4 | 4 × 50 Senkkopf | 31 mm in die Kante | – |

Einkauf: **24 × Spax 4 × 25, 14 × Spax 4 × 20, 8 × Spax 4 × 50 (4 davon mit Senkkopf für den Boden), 12 Karosseriescheiben 4,3 × 15, 2 Steckbolzen Ø 5** (siehe [Hintere Tür](#hintere-tür-und-herausholen-der-katze)), jeweils ein paar mehr.

Die Dachschrauben liegen mindestens 61 mm neben der Dachantenne, der Hubmagnet 41 cm davor. Die Bodenspule liegt 55 mm von den Bodenschrauben im Heckbrett entfernt. Nach dem Anbau die Antennen trotzdem abstimmen ([08](08-erkennung-und-chippruefung.md)).

### Bohrplan

Maße in mm, Lochmitte.

| Teil | Löcher | ab Vorderkante (Tür) | quer |
|---|---|---|---|
| Dach (763 × 263), Maße wie [bestellt](#bestellung-polycarbonat) | 2 Reihen à 6, Ø 7 | 37, 175, 313, 450, 588, 726 | je 21 vom Rand (110,5 von der Mitte; im Modell 20,5 und 111) |
| Boden (824 × 283), Schrauben in Stirn- und Heckbrett | 4 × Ø 4,5, von unten ansenken | 27,5 und 796,5 (Mitte von Stirn- bzw. Heckbrett) | 35,5 vom Rand (106 von der Mitte) |
| Boden, **Unterseite**: Kreisnut der [Bodenspule](#bodenspule) | Ø 200 (Nutmitte), 5 breit, 13 tief | Mitte 677 | Mitte 141,5 (Brettmitte) |
| Boden, **Unterseite**: Zuleitungsnut | 5 breit, 6 tief | Fräsermitte 777 (hinterer Scheitel der Kreisnut) | von der Kreisnut bis zur linken Längskante |

| Teil | Löcher | ab Unterkante des Teils | quer |
|---|---|---|---|
| Führungsschiene, Abschnitt 1 (vorn und hinten je 2 ×, 243 × 46,5 × 12, unten 25 mm ohne Schlitz = Anschlag) | Ø 4,5 | 20, 121,5, 223, **240,5** (lange Schraube in den Oberholm) | 24,75 von der Außenkante |
| Führungsschiene, Abschnitt 2 (vorn und hinten je 2 ×, 243 × 46,5 × 12) | Ø 4,5 | 20, 121,5, 223 | 24,75 von der Außenkante |
| Führungsschiene hinten, zusätzlich für die Steckbolzen | Ø 5,5 | Abschnitt 1: 227,5 (offen halten), Abschnitt 2: 23 (= 266 über dem Boden, verriegelt) | 6 von der Innenkante (101 von der Mitte) |
| Heckbrett, Sacklöcher für die Steckbolzen | Ø 5,5 × 8 tief, von außen | 227,5 und 266 über dem Boden | je 101 neben der Mitte |
| Magnethalter, Wand am Stirnbrett | Ø 4,5 Schrauben, Ø 5,2 Stiftführung | 11 über der Unterseite | Stift mittig, Schrauben je 16 daneben |
| Stirn- und Heckbrett, Unterkante | Ø 2,5 × 31 tief in die Kante, mittig in der Dicke. Beim Zusammenbau durch die Löcher im Boden bohren | – | je 106 neben der Mitte |

Die Abschnitte stehen von unten nach oben auf dem Boden: Abschnitt 1 von 0 bis 243 mm, Abschnitt 2 bis 486 mm Höhe. Zwischen ca. 246 und 258 mm Höhe sitzt keine Schraube, dort liegt hinten im Stirnbrett die Nut für das Dach.

## Montage

**Vorher, am losen Boden:** Kreisnut und Zuleitungsnut in die Unterseite fräsen, Spule wickeln, abgleichen und vergießen ([Bodenspule](#bodenspule)). Später lässt sich der Boden nur noch mit dem ganzen Kasten wenden. Das Kabel kommt an der linken Bodenkante heraus, 10 mm vor dem Heckbrett, und läuft dort in der Ecke zwischen Seitenwand und Heckbrett nach oben.

1. Seitenwände und Dach kommen gebohrt vom Zuschnitt ([Bestellung](#bestellung-polycarbonat)). Alle Löcher und Kanten beidseitig entgraten, die Türunterkanten runden.
2. Heckbrett auf den Boden stellen (Innenseite 37 mm vor der Hinterkante des Bodens), durch die zwei Löcher im Boden Ø 2,5 in die Kante vorbohren und von unten mit Spax 4 × 50 (Senkkopf) verschrauben.
3. Seitenwände von vorn in die Nuten von Boden und Heckbrett schieben.
4. Oberholme von oben auf die Seitenwände setzen, die Nut über die Oberkante. Hintere Führungsschienen anschrauben. Die langen Schrauben (4 × 50) gehen durch Führung und Heckbrett und halten die Oberholme hinten.
5. Dach von vorn in die Nut im Heckbrett schieben und in die Oberholme schrauben.
6. Stirnbrett vorn ansetzen, die Nuten über Seitenwände und Dachvorderkante, und von unten mit dem Boden verschrauben wie das Heckbrett. Weil das Stirnbrett zum Plattentausch abgenommen wird, diese Schrauben nur handfest anziehen. Hält eine in der Kante nicht mehr, das Loch mit Holzleim und Zahnstochern füllen und neu vorbohren.
7. Vordere Führungsschienen (je Seite 2 Abschnitte) anschrauben, der Abschnitt mit dem Anschlag unten. Dort sitzt auch die lange Schraube in den Oberholm.
8. Türunterkanten runden und entgraten, beide Türen von oben in die Schlitze schieben. Steckbolzen hinten in die oberen Löcher.
9. Magnethalter hinten auf dem Dach an das Stirnbrett schrauben. Durch seine Stiftführung die **Riegelbohrung Ø 5,5 durch das Stirnbrett** bohren. Dann die vordere Tür so unterlegen, dass ihre Unterkante 230 mm über dem Boden liegt, und durch dieselbe Bohrung das **Riegelloch Ø 6 in die Tür** bohren. So fluchten alle Bohrungen.
10. Magnet einsetzen und den Stift einfädeln.

**Eine Platte tauschen:** Magnethalter, Dachschrauben, vordere Bodenschrauben und die zwei langen Holmschrauben vorn lösen, Stirnbrett samt Führung abnehmen, Dach nach vorn herausziehen, Seitenwand nach vorn herausschieben.

## Tür und Führung

```
 Draufsicht-Schnitt, linke Führung                Wand vorn 4 mm
                                                  │
        Führungsschiene (PETG)  ┌─────────────────┴──────┐
                    Tür 4 mm  ══╪═══════════ Schlitz    │  ← Schraube ins Stirnbrett
   Mitte ◄────                  └─────────────────┬──────┘
                                                  │ Wand hinten 3 mm
   ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━  Stirnbrett
```

- **Tür:** eine einzelne Polycarbonatplatte, 214 × 236 × 4 mm, Unterkante gerundet und entgratet. Gespannt hängt sie am Riegelstift, geschlossen steht sie auf dem Anschlag in den Führungen.
- **Führungsschienen:** je Seite eine gedruckte Schiene (PETG) mit Schlitz 5 mm breit und 14 mm tief, vorn 4 mm Wand, hinten 3 mm Wand zum Stirnbrett. Die Tür gleitet auf PETG statt auf Spanplatte. Je Seite 2 Abschnitte à 243 mm, damit sie auf den A1 passen. Flach auf der Rückseite drucken, die vordere Wand überbrückt den Schlitz. Die Abschnitte stumpf stoßen und die Stoßkanten im Schlitz leicht anfasen, damit die Tür nicht hängen bleibt.
- **Aluminium** geht auch: ein U-Profil mit 5–6 mm lichter Weite je Seite, auf das Stirnbrett geschraubt (über eine Leiste oder einen gedruckten Halter). Dann die Parameter `fuehr_*` an das Profil anpassen. Gedruckt ist der Schlitz genauer, und es gibt kein Metall nahe der Tür.
- **Anschlag statt Boden:** Der Schlitz endet 25 mm über dem Boden. Die Tür bleibt darauf stehen, unter ihr bleiben 25 mm frei ([Schwanzschutz](#schwanzschutz-nachrechnung)).
- **Keine Schwelle.** Der Boden geht flach durch die Türebene, eine Schwelle wäre eine Scherstelle. Die Tür hält unten nur in den Führungen. Drückt die Katze dagegen, biegt sich die Unterkante in der Mitte grob 5 mm nach außen. Eine Öffnung, durch die sie passt, entsteht dabei nicht.
- **Keine Schließkante:** Die Tür setzt auf nichts auf, eine weiche Kante bringt nichts mehr (bis Rev. 8 gab es eine aus TPU). Die Tür ist um den Spalt kürzer, damit der Riegel geschlossen weiter 2,5 mm über ihr liegt.
- **Vorderste Stelle der Falle** ist der Boden, 37 mm vor der Innenseite des Stirnbretts (18 mm vor seiner Außenseite). Nach vorn ragt kein Magnet mehr.



## Hintere Tür und Herausholen der Katze

Statt der Rückwand sitzt hinten ein **Heckbrett** mit derselben Öffnung (190 × 220 mm) wie vorn und davor eine **zweite Tür**. Tür und Führungsschienen sind dieselben Teile wie vorn, nur ohne Magnet und ohne Riegelloch. Geschlossen steht auch sie auf dem Anschlag, 25 mm über dem Boden.

**Warum eine Schiebetür und keine Klappe:** Beim Umsetzen wird eine Transportbox dicht vor die Öffnung gehalten, dann geht die Tür nach oben. Eine Klappe würde zwischen Falle und Box im Weg sein.

**Riegel per Hand:** je Seite ein **Steckbolzen Ø 5 mm** (Stahl, mit Ring oder Kopf, an einer Schnur an der Falle gesichert). Er geht von außen durch die Führungsschiene in ein Sackloch im Heckbrett, mitten über der Türecke im Schlitz. Es gibt zwei Löcher je Seite:

| Loch | Höhe | Wirkung |
|---|---|---|
| oben | 266 mm | **verriegelt:** Der Bolzen liegt 2,5 mm über der geschlossenen Tür, sie lässt sich nicht hochschieben (wie vorn der Riegelstift) |
| unten | 227,5 mm | **offen halten:** Die angehobene Tür steht auf den Bolzen. Beim Umsetzen hat man beide Hände frei |

Die Bolzenköpfe bleiben innerhalb der Bodenkante, hinten ragt nichts über.

**Katze herausholen, hinten:**

1. Transportbox mit offener Tür dicht vor die hintere Öffnung halten oder mit Spanngurten an der Falle festmachen.
2. Beide Steckbolzen ziehen, Tür hochschieben, Bolzen in die unteren Löcher stecken. Die Tür bleibt offen.
3. Die Katze läuft meist von selbst in die dunkle Box. Falle vorn abdecken, Box nicht.
4. Bolzen ziehen, Tür langsam absenken (sie steht auf dem Anschlag, 25 mm Spalt), Bolzen oben einstecken. Box schließen.

Der Napf steht direkt vor der hinteren Öffnung. Einen flachen Napf nehmen, über den die Katze steigen kann.

**Katze herausholen, vorn:** Transportbox vor die Fronttür halten, Riegelstift zurückziehen (Magnet bestromen oder hinten am Stift ziehen), Tür hochschieben, bis der Stift im Loch einrastet. Danach Stift ziehen, die Tür fällt auf den Anschlag.

**Beim Fangen** bleibt die hintere Tür zu und verriegelt.

## Auslösemechanik: Riegel am Hubmagneten

```
  gespannt                                      zu und verriegelt

  Tür  Stirnbrett  Halter  Magnet               Tür  Stirnbrett  Halter  Magnet
   ║    ┃          ┌─┐ ┌──────┐                       ┃          ┌─┐ ┌──────┐
 ──╫────┨──────────┼─┼─┤      │ ← Stift         ──────┨──────────┼─┼─┤      │ ← Stift über
   ║    ┃          └─┴─┴──────┘                  ║    ┃          └─┴─┴──────┘   der Tür
   ║    ┣━━━━━━━━━━━━━━━━━━━━━━━ Dach            ║    ┣━━━━━━━━━━━━━━━━━━━━━━━ Dach
   ║    ┃                                        ║    ┃
   Tür hängt am Stift, Öffnung frei              Tür unten, lässt sich nicht hochschieben
```

1. **Gespannt:** Der Hubmagnet liegt auf dem Dach direkt hinter dem Stirnbrett. Sein Stahlstift (Ø 5 mm) läuft waagerecht durch eine Bohrung im Stirnbrett (19 mm lange Führung) und steckt im Loch der Tür, 36 mm über ihrer Unterkante. Die Riegelachse liegt 266 mm hoch, also über dem Dach.
2. **Auslösen:** Der Hubmagnet zieht den Stift um mindestens 7 mm zurück, bis hinter die Tür. Die Tür fällt 230 mm (frei ca. 0,22 s).
3. **Verriegelt:** Der Magnet wird stromlos, seine Feder schiebt den Stift wieder vor. Weil die Tür so hoch ist, dass ihre Oberkante 2,5 mm unter dem Stift liegt, sitzt der Stift jetzt über der Tür. Die Katze kann die Tür nicht hochschieben. Das ist die Aushebelsicherung, ohne weiteres Teil.

**Strom fließt nur beim Auslösen** (mindestens 0,5 s, damit der Stift erst zurückkommt, wenn die Tür unten ist). Fällt der Akku aus, bleibt die Tür offen.

**Spannen:** Stift hinten am Magneten zurückziehen (oder den Magneten kurz bestromen), Tür hochschieben, bis der Stift ins Loch schnappt. Die Stiftspitze dafür leicht runden.

**Hubmagnet (Kaufteil, noch offen):**

- Typ **Zugmagnet mit Rückstellfeder** (stromlos ausgefahren)
- Hub **≥ 7 mm**. Bei weniger Hub `stift_vor` (Überstand vor der Tür, 2 mm) verkleinern, aber nicht unter 1 mm.
- Baugröße im Modell 30 × 20 × 16 mm (Platzhalter). Der Magnet liegt oben im Freien: später eine kleine **Haube** gegen Regen drucken.
- **Kraft am Hubanfang** (voller Hub, dort ist ein Zugmagnet am schwächsten) laut Kennlinie **≥ ca. 3 N**: Federkraft plus Reibung des Stifts unter der ca. 250 g schweren Tür. Annahme, ungeprüft.
- **Spannung** passend zur Versorgung wählen. Am 2S-Akku des Chip-Lesers (6,0–8,4 V) bringt ein 12-V-Magnet nur einen Teil seiner Kraft, besser ein 6-V-Typ.
- Wie Stift und Anker verbunden werden, hängt vom gewählten Magneten ab (Gewinde im Anker, Klemmhülse, oder der Anker ist selbst der Stift).

**Warum kein Haftmagnet?** Ein Haftmagnet, der die Tür offen hält, braucht dauernd Strom und lässt die Tür bei leerem Akku zufallen. Dann sitzt eventuell eine Katze in der Falle, ohne dass jemand Bescheid weiß.

## Schwanzschutz: Nachrechnung

**Vorgabe:** Beim Schließen darf der Schwanz auf keinen Fall eingeklemmt werden. Gerechnet mit [`sim/schwanz.py`](../sim/schwanz.py), Maße wie im CAD-Modell. Die Katzenmaße sind Schätz- und Literaturwerte, an Vereinskatzen nachmessen.

### Lösung: Die Tür bleibt 25 mm über dem Boden stehen (Rev. 8)

Der Schlitz der Führungsschienen endet unten 25 mm über dem Boden. Darauf setzt die Tür mit ihren Ecken auf. Unter der Tür bleiben **25 mm frei**, auch wenn die Katze die Tür bis an den Riegel anhebt (27,5 mm). Das ist rein mechanisch, ohne Lichtschranke und ohne Elektronik:

- **Schwanz** (ca. 10–25 mm dick mit Fell) und **Pfote** (flach am Boden ca. 15–25 mm hoch) passen unter die Tür. Die Tür erreicht sie nicht.
- **25 mm** entspricht dem Mindestspalt, den der Maschinenbau gegen das Quetschen eines Fingers fordert (ISO 13854). Wer auf Nummer sicher gehen will, nimmt 30 mm (Parameter `spalt_unten`).
- **Der Riegel rastet immer ein**, weil die Tür nie auf etwas aufliegt. Vorher (Rev. 7) hätte eine Tür, die auf dem Schwanz liegt, den Riegel blockiert.
- **Keine Schwelle**, der Boden geht flach durch die Türebene. Unter der Tür gibt es also keine feste Kante, an der etwas abgeschert werden könnte.
- Die Tür fällt nur noch 205 mm (242 g). Die Führungen passen dadurch in **zwei Abschnitten** auf den A1, und die Falle wird 2,5 cm niedriger.

### Was dazu gerechnet wurde

**1. Scherstelle an der Schwelle (Rev. 6, behoben in Rev. 7).** Die gedruckte Schwelle stand 12 mm hoch und lag nur **0,5 mm** vor der Tür. Ein Schwanz über der Schwelle wäre zwischen fallender Türkante und Schwellenkante abgeschert worden.

**2. Reichweite.** Liegt der Schwanz ausgestreckt am Boden, wo ist seine Spitze im Moment des Auslösens?

| Nase bei | Körper 40 cm | Körper 46 cm | Körper 50 cm |
|---|---|---|---|
| Napfmitte (68 cm), Schwanz 25 cm | 5 cm vor der Tür | **unter der Tür** | **unter der Tür** |
| Napfmitte (68 cm), Schwanz 30 cm | knapp vor der Tür | **unter der Tür** | **unter der Tür** |
| Lichtschranke B (65 cm), Schwanz 25 cm | 2 cm vor der Tür | **unter der Tür** | **unter der Tür** |

Schon eine mittelgroße Katze erreicht mit ausgestrecktem Schwanz die Tür. Mit 75 cm Innenlänge lässt sich das geometrisch nicht verhindern, dafür bräuchte die Falle ca. 89–92 cm. Deshalb der Spalt unter der Tür.

**3. Wucht.** Die Tür (242 g) fällt 205 mm: 0,49 J, 2 m/s. Am Boden trifft sie nichts mehr. Ragt ein Schwanz **in der Luft** durch die Türebene, wird er getroffen und nach unten in den Spalt gedrückt. Eingeklemmt wird er nicht, er weicht aus, deshalb ist die Kraft klein. Eine weiche Schließkante ist dafür nicht nötig, die Türunterkante wird nur gerundet.

**4. Sturz der Öffnung.** Zwischen Tür und Stirnbrett bleiben 3,5 mm. Die Tür passiert den Sturz in 220 mm Höhe schon nach 10 mm Fall mit 0,44 m/s, also kaum Wucht. Ein Schwanz liegt dort, 22 cm hoch in der Türebene, praktisch nie. Die Kante trotzdem runden.

### Worauf man achten muss

- **Nichts Dickes in den Spalt legen.** Eine Unterlage im Kasten darf höchstens 2–3 mm dick sein. Kein Futter und keine Decke an die Tür.
- **Sehr junge Kätzchen:** Ein Kopf passt nicht durch 25–28 mm. Für Kätzchen unter ca. 8 Wochen trotzdem mit dem kleinsten Tier prüfen, das gefangen werden soll.
- **Pfote draußen:** Die Katze kann durch den Spalt nach draußen greifen. Die Falle deshalb wie üblich abdecken und nicht unbeaufsichtigt dort stehen lassen, wo Hunde oder Füchse hinkommen.
- **Anschlag dämpfen (optional):** Ein Streifen Moosgummi (1–2 mm) auf dem Anschlag im Schlitz macht das Aufsetzen leiser. Die Tür steht dann um diese Dicke höher. Damit der Riegel weiter einrastet, `sperr_spalt` um dieselbe Dicke vergrößern.
- **Auslösen nur, wenn A seit 2 s frei ist** ([08](08-erkennung-und-chippruefung.md#auslösen)), damit die Katze ganz drin ist. Eine Lichtschranke nur für den Schwanz ist nicht mehr nötig.

## Zuschnittliste (Standardparameter)

Die Maße folgen den Parametern im Fusion-Skript. Ändert sich etwas, steht die neue Liste im Validierungsbericht (Körper mit Abmessungen).

**Polycarbonat bestellen:** Zeichnungen mit allen Bohrungen in [`cad/Kastenfalle/zuschnitt/Zuschnitt_Polycarbonat.pdf`](../cad/Kastenfalle/zuschnitt/Zuschnitt_Polycarbonat.pdf), dazu je Teil eine DXF. Zusammen 5 Platten, 0,67 m², 142 Bohrungen. Das Riegelloch der vorderen Tür nicht mitbestellen, es wird beim Einbau gebohrt (Montage, Schritt 9).

**Spanplatte:** Zeichnungen mit Ausschnitten, Nuten und Sacklöchern in [`cad/Kastenfalle/zuschnitt/Zuschnitt_Spanplatte.pdf`](../cad/Kastenfalle/zuschnitt/Zuschnitt_Spanplatte.pdf). Alle Seitenwandnuten liegen 12 bis 17 mm von der Außenkante, das ist eine Anschlageinstellung für alle Teile. Der Boden ist mit vier Spax von unten mit Stirn- und Heckbrett verschraubt (siehe [Verschraubung](#verschraubung)). Die Kreisnut der [Bodenspule](#bodenspule) steht auf dem eigenen Blatt „Boden, Unterseite“.

| Teil | Stück | Maß in mm | Material | Bearbeitung |
|---|---|---|---|---|
| Boden | 1 | 824 × 283 | Spanplatte 19 | ragt vorn und hinten je 18 mm über Stirn- bzw. Heckbrett (37 mm vor deren Innenseite), Führungen und Türen stehen darauf, flach durch die Türebenen. Kanten runden. Oben 2 Nuten längs, durchgehend. 4 Löcher Ø 4,5 für die Schrauben in Stirn- und Heckbrett, unten angesenkt. Unten Kreisnut Ø 200 × 5 × 13 für die Bodenspule und Zuleitungsnut 5 × 6 zur linken Kante |
| Stirnbrett | 1 | 486 hoch × 283 | Spanplatte 19 | Ausschnitt 190 × 220 unten mittig, Riegelbohrung Ø 5,5 durch, mittig in 266 mm Höhe. Hinten 2 Nuten senkrecht bis 239 mm Höhe, 1 Nut waagerecht für das Dach (249,5–254,5 mm hoch, 266 mm lang, mittig). Unten 2 Vorbohrungen Ø 2,5 in der Kante (beim Zusammenbau) |
| Heckbrett | 1 | 486 hoch × 283 | Spanplatte 19 | wie das Stirnbrett: Ausschnitt 190 × 220 unten mittig, innen 2 Nuten senkrecht bis 239 mm Höhe und 1 Nut für das Dach. Statt der Riegelbohrung 4 Sacklöcher Ø 5,5 × 8 für die Steckbolzen (Bohrplan). Unten 2 Vorbohrungen Ø 2,5 in der Kante (beim Zusammenbau) |
| Oberholm | 2 | 750 × 44 | Spanplatte 19 | unten 1 Nut längs, durchgehend |
| Seitenwand | 2 | 763 × 244 | Polycarbonat 4 | je 28 Lüftungslöcher Ø 10 (2 Reihen), Lichtschranken A und B je Ø 9, keine Schraublöcher |
| Dach | 1 | 763 × 263 | Polycarbonat 4 | 70 Lüftungslöcher Ø 10 (5 Reihen, Raster 50 × 40), 12 Schraublöcher Ø 7 |
| Tür vorn | 1 | 214 breit × 236 hoch | Polycarbonat 4 | Loch Ø 6 mittig, 36 mm über der Unterkante (beim Einbau bohren). Unterkante runden |
| Tür hinten | 1 | 214 breit × 236 hoch | Polycarbonat 4 | ohne Loch. Unterkante runden |
| Führungsschiene | 8 | 243 × 46,5 × 12 | PETG-Druck | vorn und hinten je Seite 2 Abschnitte, hinten zusätzlich 2 Löcher Ø 5,5 für die Steckbolzen, Schlitz 5 × 14 mm, im unteren Abschnitt endet der Schlitz 25 mm über dem Boden (Anschlag). Schraublöcher Ø 4,5 (Bohrplan) |
| Magnethalter | 1 | 42 × 44 × 23 | PETG-Druck | Stiftführung Ø 5,2, 2 Schraublöcher Ø 4,5 |
| Riegelstift | 1 | Ø 5 × ca. 51 | Stahl | Spitze leicht gerundet, Verbindung zum Magnetanker je nach Magnet |
| Steckbolzen | 2 | Ø 5, ca. 20 mm Schaft + Kopf/Ring | Stahl | z. B. Steckbolzen mit Ring oder 5-mm-Stahlstift mit umgebogenem Griff, an einer Schnur sichern |

Alle Nuten für das Polycarbonat: 5 mm breit, 8 mm tief, Außenkante der Nut 12 mm von der Außenkante des Holzteils.

**Außenmaße** des Kastens ca. 824 × 283 × 505 mm (Führung und Magnet liegen innerhalb). Die Röhrchen der Lichtschranken stehen seitlich noch je ca. 18 mm über das Holz. **Gewicht** ca. 11 kg, davon ca. 6,6 kg Spanplatte, 3,2 kg Polycarbonat und 1,2 kg gedruckte Führungen. Mit 16-mm-Platte wird sie leichter, dann werden aber die Nutwangen dünner.

## Bestellung Polycarbonat

**Stand 04.11.2026: im Warenkorb von kunststoffplattenonline.de, noch nicht bestellt.** Produkt: „Polycarbonat Platte transparent 4 mm“. Zusammen 144,01 € inkl. MwSt. und 9,91 € Versand. Damit stehen 4 mm Plattendicke und Ø 10 für die Lüftung fest, sobald bestellt ist.

| Teil | Stück | Maß in mm | Kante | Preis je Stück |
|---|---|---|---|---|
| Seitenwand | 2 | 763 × 244 | gefräst | 37,73 € |
| Dach | 1 | 763 × 263 | gefräst | 50,84 € |
| Tür | 2 | 214 × 236 | gesägt | 3,90 € |

Der Shop misst von der linken Kante und von der Unterkante der Platte bis zur Lochmitte. Er nimmt Lage und Durchmesser nur in 0,1 cm an, also in ganzen Millimetern. Maße in mm, die Breite von 763 liegt waagerecht:

| Teil | Löcher | Ø | von links | von unten |
|---|---|---|---|---|
| Seitenwand | 28 Lüftung | 10 | 57, 107, 157, 207, 257, 307, 357, 406, 456, 506, 556, 606, 656, 706 | 37 und 224 |
| Seitenwand | 2 Lichtschranken A und B | 9 | 182 und 657 | 107 |
| Dach | 70 Lüftung | 10 | wie Seitenwand | 52, 92, 132, 171, 211 |
| Dach | 12 Schrauben | 7 | 37, 175, 313, 450, 588, 726 | 21 und 242 |

**Abweichungen vom CAD-Modell:**

- Das Modell legt die Löcher auf x,5 mm, die Bestellung liegt bis zu 0,5 mm daneben. Die Spalten sind symmetrisch zur Plattenmitte gerundet, in der Mitte beträgt ihr Abstand deshalb 49 statt 50 mm. Die Lüftung und die Dachschrauben (Löcher Ø 7) brauchen diese Genauigkeit nicht.
- Die obere Lochreihe der Seitenwand ist auf 224 abgerundet, damit mindestens die 8 mm Abstand zum Oberholm bleiben (`lueft_rand`).
- Lichtschranken Ø 9 statt 8,5 (`ls_loch` ab Rev. 11). Ø 8 wäre für die M8-Fassung zu eng.
- Das Riegelloch der vorderen Tür ist nicht bestellt, es wird beim Einbau gebohrt.

**Einbau:**

- **Seitenwände:** Beide Platten sind gleich, bei einer zeigt die andere Fläche nach außen. Die Kante, von der das Loch 182 mm entfernt ist, kommt zur Fronttür, die Lochreihe mit 37 mm nach unten. So fluchten die Lichtschranken.
- **Dach:** Die Lochlage ist bis auf 0,5 mm symmetrisch, die Platte kann beliebig herum liegen.
- **Türen:** Der Shop gibt für gesägte Kanten ±1 mm an (ungeprüft). Das passt, die Luft im Schlitz bleibt je Seite 1,5–2,5 mm, der Sperrspalt am Riegel 1,5–3,5 mm. Der Spalt von 25 mm unter der Tür ändert sich nicht, er hängt nur am Anschlag.

**UV und Kosten:**

- Der Shop nennt „UV-Beständigkeit: Ja“ und eine beidseitige Schutzfolie, aber keine bestimmte UV-Seite (ungeprüft). Ist bei der Lieferung doch eine Seite markiert, zeigt sie bei einer Seitenwand nach innen.
- Mit Bohrungen bietet der Shop nur noch gefräste Kanten an, das kostet ca. 16 € je Platte, dazu 0,24 € je Loch. Ohne Bohrungen lägen Seitenwände und Dach bei ca. 44 € statt 126,30 €.

## Getroffene Annahmen, bitte bestätigen oder ändern

| Annahme | Grund | Alternative |
|---|---|---|
| **Öffnung 190 × 220 mm** statt voller Querschnitt | Neben der Öffnung brauchen Türüberdeckung, Führung und Schrauben je ca. 30 mm. Die Schrauben der Führungsschienen liegen bei ±117 mm, je knapp 8 mm vom Schlitz und von der Seitenwandnut. | Stirnbrett breiter als der Kasten, dann ist eine breitere Öffnung möglich |
| **Spanplatte 19 mm** | Bei 8 mm tiefen Nuten bleiben 11 mm Holz unter der Nut | 16 mm, leichter, dann Nuten höchstens 6–7 mm tief |
| **Nuten 5 × 8 mm**, 12 mm Holz außen | Übliche Werte aus dem Möbelbau für 19-mm-Spanplatte, genug Überstand als Stoßschutz | Parameter `nut_t`, `nut_spiel`, `nut_luft`, `nut_wand` |
| **Seitenwände ohne Schrauben** | In der Nut gefangen, Bohrungen am Rand würden ausreißen | Wenn doch verschraubt werden soll: Platte in einen Falz legen und mit einer aufgeschraubten Holzleiste halten (wie eine Glasleiste am Fenster). Dann gehen die Schrauben durch die Leiste, nicht durch das Polycarbonat |
| **Lüftungslöcher Ø 10 mm** (Vorgabe: höchstens 30) | Bei ca. 10 mm passt keine Pfote durch. Zwischen etwa 15 und 30 mm kann eine Jungtierpfote durchrutschen und beim Zurückziehen hängen bleiben. Lieber mehr kleine Löcher. | Parameter `lueft_d`, Abstand `lueft_raster`, `lueft_raster_quer` |
| Stift **Ø 5 mm**, Sperrspalt **2,5 mm** | | Parameter `stift_d`, `sperr_spalt` |

## Tierschutz und Bau

- **Lüftung:** 126 Löcher Ø 10 mm, nur im Polycarbonat: je Seitenwand eine Reihe unten und eine knapp unter den Oberholmen, im Dach fünf Reihen zwischen den Holmen. Zusammen ca. 99 cm² offen. Warme Luft zieht durchs Dach ab, frische kommt unten durch die Seiten nach. Das Heckbrett bleibt ohne Lüftungslöcher, Bohrungen in Spanplatte nehmen Nässe auf.
- **Sonne:** Mit durchsichtigem Dach heizt sich der Kasten in der Sonne schnell auf. Die Falle immer in den Schatten stellen und abdecken, das beruhigt die Katze auch. Die Abdeckung locker auflegen, sie darf die Dachlöcher nicht dicht verschließen.
- **UV-geschütztes Polycarbonat** bestellen (UV-Schutzschicht nach außen). Ohne Schutz vergilbt es im Freien und wird spröde.
- **Schwanz:** Ein ausgestreckter Schwanz kann bis unter die Tür reichen. Maßnahmen und Rechnung im Abschnitt [Schwanzschutz](#schwanzschutz-nachrechnung).
- **Kanten:** Alle Polycarbonatkanten entgraten, die Türunterkante runden.
- **Schrauben:** nur von außen setzen, sie dürfen nirgends in den Innenraum oder in den Türschlitz ragen. Senkköpfe im Bereich der Tür bündig versenken.
- **Polycarbonat dehnt sich** bei Wärme (ca. 2 mm auf 765 mm bei 40 K). Dafür bleibt in den Nuten Luft, im Dach und in den Leisten Löcher Ø 7 mit Karosseriescheiben (siehe [Verschraubung](#verschraubung)).
- **Lichtschranken:** Die Röhrchen stehen außen etwa 18 mm über das Holz. Beim Tragen darauf achten oder eine kleine Schutzkappe vorsehen.
- **Lüftungslöcher** kommen gebohrt vom Zuschnitt. Beide Seiten entgraten, damit sich keine Kralle an einem Grat verfängt. Selbst bohren nur mit einem scharfen Bohrer (Kunststoff- oder Stufenbohrer), langsam, Platte unterlegen.
- **Nässe und Urin:** Spanplatte quillt. Beschichtete (melaminharzbeschichtete) Platte verwenden oder alles lackieren, die Schnittkanten besonders gut versiegeln. Auf den Boden eine herausnehmbare Unterlage legen. Langfristig wäre Siebdruckplatte robuster.
- **Tür auf Maß bohren:** Die Riegelbohrung im Stirnbrett und das Riegelloch in der Tür erst nach dem Einbau bohren, von hinten **durch die Stiftführung des Magnethalters**. Die Tür dafür in der gespannten Stellung unterlegen (Unterkante 230 mm über dem Boden). So fluchten alle drei Bohrungen.

## Chip-Leser in dieser Falle

**31.10.2026: Die Antennen sollen außen sitzen,** der Ring im Innenraum entfällt damit. Konzept mit Simulation, Lichtschranken und Auslösung in [08](08-erkennung-und-chippruefung.md). **12.11.2026 (Rev. 13): Dachantenne außen und eine Ringspule in der Unterseite des Bodens vor dem Napf** (Vorgabe: Antenne in den Boden fräsen, Boden bleibt glatt). Im CAD-Modell sitzen Dachantenne, Bodenspule und die Lichtschranken A und B als Platzhalter, die Seitenantenne (Alternative zur Bodenspule), Ring und Rahmenspule sind ausgeblendet.

### Bodenspule

Eine selbst gewickelte Ringspule liegt in einer Kreisnut in der **Unterseite** des Bodens. Die Oberseite wird nicht angefasst: keine Fuge, keine Stufe, nichts für Krallen und Nässe. Warum diese Lage und Größe, steht in [08](08-erkennung-und-chippruefung.md#antenne-im-boden-am-napf). Zeichnung: Blatt „Boden, Unterseite“ in [`Zuschnitt_Spanplatte.pdf`](../cad/Kastenfalle/zuschnitt/Zuschnitt_Spanplatte.pdf).

| | Maß | Parameter |
|---|---|---|
| Kreisnut, Ø der Nutmitte | 200 mm (Fräszirkel: Radius 100 bis Fräsermitte) | `spule_d` |
| Nutbreite | 5 mm, gleicher Fräser wie die Nuten für das Polycarbonat | `spule_nut_b` |
| Nuttiefe von unten | 13 mm, darüber bleiben 6 mm stehen | `spule_rest` |
| Mitte | 640 mm hinter dem Stirnbrett (677 ab Vorderkante Boden), Brettmitte. Das sind 40 mm vor der Napfmitte | `spule_vor_napf` |
| Zuleitungsnut | 5 breit, 6 tief, Fräsermitte 777 ab Vorderkante, vom hinteren Scheitel der Kreisnut gerade zur linken Längskante | `spule_zul_t` |

- **Abstände:** 22 mm bis zur Seitenwandnut, 55 mm bis zu den Bodenschrauben im Heckbrett, 7,5 mm vor dem Heckbrett. Die Zuleitungsnut kreuzt unter der linken Seitenwandnut, dazwischen bleiben 5 mm Holz, deshalb ist sie nur 6 mm tief.
- **Fräsen:** Brett mit der Unterseite nach oben, Kreisnut mit dem Fräszirkel in zwei bis drei Zustellungen. Frästiefe an einem Reststück einstellen und nachmessen. Das Loch für den Zirkeldorn höchstens 10 mm tief, es darf oben nicht durchkommen. Nuten danach lackieren, die Spanplatte ist dort offen.
- **Wickeln:** Startwert **34 Windungen** Kupferlackdraht 0,3 mm für 580 µH (WL-134), an den Nutgrund gelegt. Das Bündel ist nur gut 2 mm dick. Anfang und Ende verdrillt durch die Zuleitungsnut führen.
- **Abgleichen, dann vergießen:** ein paar Windungen mehr wickeln, mit dem LCR-Meter auf die Induktivität der Originalantenne des Moduls abnehmen. Erst wenn die Spule am Modul liest, die Nuten mit Epoxidharz vergießen und bündig abziehen. Danach lässt sich nichts mehr ändern.
- **Kabel:** kommt an der linken Bodenkante 10 mm vor dem Heckbrett heraus und läuft in der Ecke zwischen Seitenwand und Heckbrett nach oben zur Elektronik auf dem Dach. Dort steht das Holz 12,5 mm über, das Kabel liegt geschützt und außerhalb des Innenraums. Die Zuleitung gehört zum Schwingkreis: kurz halten, verdrillen, nach dem Verlegen nachstimmen.
- **Einkauf:** ca. 25 m Kupferlackdraht 0,3 mm, Epoxidharz zum Vergießen, Lack für die Nuten.
- **Untergrund:** Auf Blech (Ladefläche, Blechtisch, Gitterrost) liest die Bodenspule kaum ([08](08-erkennung-und-chippruefung.md#antenne-im-boden-am-napf)). Zwei Holzleisten als Kufen unter dem Boden geben Abstand und schützen den Kabelaustritt. Sie sind noch nicht im Modell.
- **Erst messen, dann fräsen:** Die Induktivität der Originalantenne ist noch nicht gemessen. Vor dem Fräsen eine Probespule lose unter den Boden legen und mit dem Transponder testen ([06](06-testplan.md), Schritt 11).

### Ring innen (entfällt, nur zum Vergleich)

Die Punkte unten gelten für den Ring um den Napf und bleiben als Vergleich stehen.

- **Kein Stahlgitter:** Die Simulation ([05](05-antenne.md)) rechnet mit Gitterdämpfung k = 0,5–1. Hier gibt es kein Gitter, der Ring um den Napf hat also eher mehr Reserve. Prüfen per Messung (Testplan [06](06-testplan.md)).
- **Ring passt:** Innen Ø 190 mm, außen ca. 214 mm. Seitlich bleiben je 18 mm, oben 31 mm Luft. Die Oberholme stören nicht: Wo sie beginnen (97,5 mm von der Mitte), ist der Ring nur 156 mm hoch, der Holm beginnt bei 231 mm. Ringebene 75 mm vor der Napfmitte, dazwischen 7,5 mm Luft zum Napf.
- **Napf aus Kunststoff oder Keramik**, kein Edelstahl, der verstimmt die Antenne.
- **Magnet und Stift** (Stahl) sitzen vorn auf dem Dach, gut 55 cm vom Ring entfernt, das stört nicht.
- **Lichtschranke** 650 mm hinter dem Stirnbrett in 100 mm Höhe. Sie liegt gut 3 cm hinter dem Ring und über dem Napf, wird also nicht verdeckt.

## Offene Punkte

1. Annahmen oben bestätigen (Öffnung, Plattenstärke, Nutmaße, Lochgröße).
2. **Hubmagnet auswählen** (Spannung, Hub ≥ 7 mm, Kraftkennlinie), dann `mag_*` und `riegel_hub` im Skript anpassen und den Magnethalter passend zum Lochbild machen. Haube gegen Regen.
3. **Wer löst aus?** Funk, Lichtschranke oder der ESP32 des Chip-Lesers. Weil die Falle neu ist, kann der ESP32 den Magneten direkt schalten (MOSFET mit Freilaufdiode), ein Optokoppler wie bei der Vereinsfalle ist dann nicht nötig. Damit wäre auch „Lesen vor dem Auslösen“ möglich. Das entscheidet der Verein ([04](04-hardware-konzept.md)).
4. **Entnahme der Katze:** vorn oder hinten, siehe [Hintere Tür](#hintere-tür-und-herausholen-der-katze). Erledigt mit Rev. 10. Die Transportbox des Vereins an der Öffnung (190 × 220 mm) ausprobieren.
5. Griff zum Anheben der Tür. **Akku und Elektronik:** in ein eigenes Gehäuse, das auf dem Dach in die Oberholme geschraubt wird. Hinten ist jetzt die Tür. Die Dachlöcher dürfen dabei nicht zugedeckt werden.
6. **Funktionstest** nach dem Bau: Tür 20-mal auslösen, jedes Mal prüfen, ob der Stift über der Tür einrastet. Mit einem Gegenstand von innen gegen die Tür drücken und hebeln.
7. **Schwanzschutz:** Spalt unter der Tür (25 mm) mit dem kleinsten Tier prüfen, das gefangen werden soll, und mit Schwanzattrappen nachstellen ([06](06-testplan.md), Schritt 12).
8. **Bodenspule:** Induktivität der Originalantenne messen und Vorversuch mit einer Probespule, bevor gefräst wird. Platz des zweiten Lesemoduls und Kabelweg festlegen. Kufen unter dem Boden ja oder nein.
