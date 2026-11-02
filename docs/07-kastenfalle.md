# 07 – Eigene Kastenfalle: Gerüst und Auslösemechanik

**Stand 02.11.2026: Planung, Rev. 7 des Modells (Schwanzschutz: keine Schwelle, Schließkante, Lichtschranke S).** CAD-Modell: [`cad/Kastenfalle`](../cad/README.md#kastenfalle). Noch nichts gebaut oder gemessen.

Die Falle des Vereins ([01](01-falle-bestand.md)) bleibt unverändert. Hier wird eine **eigene Kastenfalle** geplant.

## Vorgaben

- Innenraum **750 × 250 × 250 mm** (L × B × H)
- Gerüst aus **Spanplatte**, selbst gesägt
- **Dach und Seitenwände aus Polycarbonat** (Zuschnitt bestellen), **ins Holz eingenutet** statt außen aufgeschraubt, damit Stöße beim Tragen das Holz treffen und nicht das Polycarbonat
- **Kleine Lüftungslöcher in den Polycarbonatteilen**, höchstens Ø 30 mm
- Auslösung mit einem **Elektromagneten**, der **oben auf der Falle** sitzt und nicht nach vorn übersteht
- **Tür: eine einzelne Polycarbonatplatte** in einer Führung aus 3D-Druck- oder Aluminiumteilen
- **Beim Schließen darf der Schwanz auf keinen Fall eingeklemmt werden** (siehe [Schwanzschutz](#schwanzschutz-nachrechnung))

## Aufbau

```
 Seitenansicht, Tür links

         Tür in der Führung (gespannt)
             │ Stirnbrett: reicht über das Dach
             │ │   Hubmagnet + Halter auf dem Dach
             ▼ ▼   ▼
             ║ ┃
           ──╫─╂─┬┬──────┐ ← Riegelstift durch das Stirnbrett
             ║ ┃ └┴──────┘
             ║ ┣━━━━━━━━━━ Dach (Polycarbonat, gelocht) ━━━━━━━━━━┓
               ┃▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀ Oberholme ▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀┃
                     Seitenwände aus Polycarbonat, gelocht        ┃ Rück-
 Öffnung 190 × 220                                                ┃ wand
                                                      Napf        ┃
         Schließkante                                 ▄▄▄         ┃
             ━━━━━━━━━━━━━━━━ Boden (Spanplatte) ━━━━━━━━━━━━━━━━┛
```

**Gerüst aus Spanplatte:** Boden, Stirnbrett, Rückwand und zwei **Oberholme** (750 × 44 × 19 mm) an den oberen Längskanten. Alle Holzteile sind 283 mm breit bzw. außen bündig, also breiter als der Kasten aus Polycarbonat.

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

- **Seitenwände** stecken ringsum in Nuten: unten im Boden, oben im Oberholm, vorn im Stirnbrett, hinten in der Rückwand. Außen bleiben 12 mm Holz stehen, das Holz steht also 12,5 mm über die Platte. Eine Wand oder ein Türrahmen trifft zuerst das Holz. Die Seitenantenne und die Lichtschranken sitzen in dieser Vertiefung auf dem Polycarbonat.
- **Dach** liegt auf den Oberholmen und der Rückwand und ist ringsum 10 mm von den Außenkanten eingerückt. Vorn steckt es in einer Nut im Stirnbrett. Es liegt bewusst nicht in einer Nut zwischen den Holmen, sonst entstünde oben eine Wanne, in der Regen steht und durch die Lüftungslöcher in die Falle läuft.
- **Nuten:** 5 mm breit (Plattendicke + 1 mm), 8 mm tief, 12 mm von der Außenkante. Sie liegen alle in Plattenflächen, keine in einer Spanplattenkante, dort würde die Spanplatte ausbrechen. Am Nutgrund bleiben je Seite 1,5 mm Luft. Polycarbonat dehnt sich bei 40 K Temperaturunterschied auf dieser Länge um ca. 1 mm je Seite.
- **Werkzeug:** Oberfräse mit 5-mm-Nutfräser oder Tischkreissäge (zwei Schnitte nebeneinander). Durchgehende Nuten (Boden, Oberholme, Rückwand) gehen auch mit der Säge. Am Stirnbrett enden die Nuten über der Seitenwand (bei 239 mm Höhe) bzw. neben dem Dach. Das geht am einfachsten mit der Oberfräse. Mit der Säge durchgehend nuten und den sichtbaren Rest oben mit einer Leiste füllen.

## Verschraubung

- **Die Seitenwände brauchen keine Schrauben.** Sie sind auf allen vier Seiten gefangen und können weder nach innen noch nach außen. Löcher wären nur im 6,5 mm schmalen Rand in der Nut möglich, dort würde das Polycarbonat ausreißen. Gegen Klappern einen Streifen dünnes Dichtband (Moosgummi, 1 mm) oder ein paar Tupfer Silikon in die Nut geben.
- **Dach mit Spax:** Löcher **Ø 7 mm** (1,5 mm Luft je Seite gegen ca. 1 mm Wärmedehnung), Halbrund- oder Linsenkopf mit **Karosseriescheibe 4,3 × 15**. Kein Senkkopf direkt auf das Polycarbonat und die Löcher nicht ansenken, der Kegel drückt die Platte auseinander. Nur handfest anziehen.
- **Druckteile** (Führungsschienen, Magnethalter): Löcher Ø 4,5, Spax mit Linsen- oder Senkkopf.
- **Das Holz wird untereinander verschraubt** und hält damit alles zusammen: Boden von unten in Stirnbrett und Rückwand, Oberholme hinten von außen durch die Rückwand. Vorn hält je Seite eine lange Schraube (4 × 50) durch Führungsschiene und Stirnbrett den Oberholm, in 240 mm Höhe und 117 mm neben der Mitte. Alle Schrauben von außen vorbohren (Ø 2,5 mm), keine Spitze darf in den Innenraum ragen.

| Wo | Stück | Spax | Einschraubtiefe | Spitze bleibt vor der Innenseite |
|---|---|---|---|---|
| Dach in die Oberholme, 20,5 mm vom Dachrand | 12 | **4 × 20** | 16 mm | 3 mm (Holm nur 19 mm dick) |
| Führungsschienen ins Stirnbrett | 12 | 4 × 25 | 13 mm | 6 mm |
| Führungsschienen durchs Stirnbrett in die Oberholme | 2 | 4 × 50 | ca. 19 mm in den Holm | – |
| Magnethalter von hinten ins Stirnbrett | 2 | **4 × 20** | 14 mm | 5 mm |
| Boden in Stirnbrett und Rückwand, Oberholme hinten | ca. 10 | 4 × 50 | ca. 30 mm | – |

Einkauf: **12 × Spax 4 × 25, 14 × Spax 4 × 20, 12 × Spax 4 × 50, 12 Karosseriescheiben 4,3 × 15**, jeweils ein paar mehr.

Die Dachschrauben liegen mindestens 61 mm neben der Dachantenne, der Hubmagnet 41 cm davor. Nach dem Anbau die Antennen trotzdem abstimmen ([08](08-erkennung-und-chippruefung.md)).

### Bohrplan

Maße in mm, Lochmitte.

| Teil | Löcher | ab Vorderkante (Tür) | quer |
|---|---|---|---|
| Dach (765,5 × 263) | 2 Reihen à 6, Ø 7 | 36,5, 174,5, 312,5, 450,5, 588,5, 726,5 | je 20,5 vom Rand (111 von der Mitte) |

| Teil | Löcher | ab Unterkante des Teils | quer |
|---|---|---|---|
| Führungsschiene, Abschnitt 1 und 3 (je 2 ×, 170,3 × 46,5 × 12) | Ø 4,5 | 20 und 150,3 | 24,75 von der Außenkante |
| Führungsschiene, Abschnitt 2 (2 ×) | Ø 4,5 | 20, **70,2** (lange Schraube in den Oberholm), 150,3 | 24,75 von der Außenkante |
| Magnethalter, Wand am Stirnbrett | Ø 4,5 Schrauben, Ø 5,2 Stiftführung | 11 über der Unterseite | Stift mittig, Schrauben je 16 daneben |

Die Abschnitte stehen von unten nach oben auf dem Boden: Abschnitt 1 von 0 bis 170 mm, 2 bis 341 mm, 3 bis 511 mm Höhe. Zwischen ca. 246 und 258 mm Höhe sitzt keine Schraube, dort liegt hinten im Stirnbrett die Nut für das Dach.

## Montage

1. Löcher ins Polycarbonat bohren (Stufenbohrer, langsam, Platte unterlegen) und beidseitig entgraten.
2. Rückwand auf den Boden schrauben.
3. Seitenwände von vorn in die Nuten von Boden und Rückwand schieben.
4. Oberholme von oben auf die Seitenwände setzen, die Nut über die Oberkante, und hinten durch die Rückwand verschrauben.
5. Stirnbrett vorn ansetzen, die Nuten über die Seitenwände, und von unten mit dem Boden verschrauben.
6. Dach von hinten in die Nut im Stirnbrett schieben und in die Oberholme schrauben.
7. Führungsschienen (je Seite 3 Abschnitte) anschrauben. Im mittleren Abschnitt sitzt die lange Schraube in den Oberholm.
8. Schließkante auf die Unterkante der Tür stecken, Tür von oben in die Schlitze schieben.
9. Magnethalter hinten auf dem Dach an das Stirnbrett schrauben. Durch seine Stiftführung die **Riegelbohrung Ø 5,5 durch das Stirnbrett** bohren. Dann die Tür so unterlegen, dass die Unterkante der Schließkante 230 mm über dem Boden liegt, und durch dieselbe Bohrung das **Riegelloch Ø 6 in die Tür** bohren. So fluchten alle Bohrungen.
10. Magnet einsetzen und den Stift einfädeln.

**Eine Platte tauschen:** Magnethalter, Bodenschrauben und die zwei langen Holmschrauben lösen, Stirnbrett samt Führung abnehmen, Dach nach vorn herausziehen, Seitenwand nach vorn herausschieben.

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

- **Tür:** eine einzelne Polycarbonatplatte, 214 × 253 × 4 mm. Gespannt hängt sie am Riegelstift, geschlossen steht sie mit der Schließkante auf dem Boden.
- **Führungsschienen:** je Seite eine gedruckte Schiene (PETG) mit Schlitz 5 mm breit und 14 mm tief, vorn 4 mm Wand, hinten 3 mm Wand zum Stirnbrett. Die Tür gleitet auf PETG statt auf Spanplatte. Je Seite 3 Abschnitte à 170 mm, damit sie auf den A1 passen. Flach auf der Rückseite drucken, die vordere Wand überbrückt den Schlitz. Die Abschnitte stumpf stoßen und die Stoßkanten im Schlitz leicht anfasen, damit die Tür nicht hängen bleibt.
- **Aluminium** geht auch: ein U-Profil mit 5–6 mm lichter Weite je Seite, auf das Stirnbrett geschraubt (über eine Leiste oder einen gedruckten Halter). Dann die Parameter `fuehr_*` an das Profil anpassen. Gedruckt ist der Schlitz genauer, und es gibt kein Metall nahe der Tür.
- **Keine Schwelle.** Der Boden geht flach durch die Türebene. Eine Schwelle vor der Tür bildet mit der fallenden Türkante eine Scherstelle für den Schwanz ([Nachrechnung](#schwanzschutz-nachrechnung)). Die Tür hält unten nur in den Führungen. Drückt die Katze dagegen, biegt sich die Unterkante in der Mitte grob 5 mm nach außen, eine Öffnung entsteht dabei nicht.
- **Schließkante:** ein gedrucktes Profil aus **TPU** (A1, 95A), 188 × 7 × 20 mm, auf die Unterkante der Tür gesteckt. Es hat unten eine Hohlkammer (5 mm), die beim Aufsetzen nachgibt. Die Tür ist um die 8 mm der Schließkante kürzer, damit der Riegel geschlossen weiter 2,5 mm über der Tür liegt.
- **Vorderste Stelle der Falle** ist der Boden, 37 mm vor dem Stirnbrett. Nach vorn ragt kein Magnet mehr.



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

1. **Gespannt:** Der Hubmagnet liegt auf dem Dach direkt hinter dem Stirnbrett. Sein Stahlstift (Ø 5 mm) läuft waagerecht durch eine Bohrung im Stirnbrett (19 mm lange Führung) und steckt im Loch der Tür, 28 mm über ihrer Unterkante. Die Riegelachse liegt 266 mm hoch, also über dem Dach.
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

**1. Scherstelle an der Schwelle (Rev. 6, behoben).** Die gedruckte Schwelle stand 12 mm hoch und lag nur **0,5 mm** vor der Tür. Ein Schwanz (ca. 10–25 mm dick) über der Schwelle wäre zwischen fallender Türkante und Schwellenkante abgeschert worden. Im Maschinenbau gilt gegen Quetschen schon für einen Finger ein Mindestspalt von 25 mm (ISO 13854). Seit Rev. 7 gibt es keine Schwelle mehr, der Boden geht flach durch die Türebene.

**2. Reichweite.** Liegt der Schwanz ausgestreckt am Boden, wo ist seine Spitze im Moment des Auslösens?

| Nase bei | Körper 40 cm | Körper 46 cm | Körper 50 cm |
|---|---|---|---|
| Napfmitte (68 cm), Schwanz 25 cm | 5 cm vor der Tür | **unter der Tür** | **unter der Tür** |
| Napfmitte (68 cm), Schwanz 30 cm | knapp vor der Tür | **unter der Tür** | **unter der Tür** |
| Lichtschranke B (65 cm), Schwanz 25 cm | 2 cm vor der Tür | **unter der Tür** | **unter der Tür** |

Schon eine mittelgroße Katze erreicht mit ausgestrecktem Schwanz die Tür. **Mit 75 cm Innenlänge lässt sich das geometrisch nicht ausschließen.** Dafür bräuchte die Falle ca. **89–92 cm** Innenlänge (50 cm Körper + 30 cm Schwanz + Napf + 2 cm Reserve).

**3. Wucht.** Die Tür (260 g) fällt 230 mm: 0,59 J, 2,1 m/s beim Aufsetzen. Trifft sie ein Hindernis, wirken grob **195 N** mit harter Kante und **73 N** mit der Hohlkammer der Schließkante. Beides ist zu viel für einen Schwanz. Die Tür darf also gar nicht erst auf ihn fallen.

**4. Sturz der Öffnung.** Zwischen Tür und Stirnbrett bleiben 3,5 mm (an der Schließkante 2 mm). Die Türunterkante passiert den Sturz in 220 mm Höhe schon nach 10 mm Fall, mit 0,44 m/s, also kaum Wucht. Ein Schwanz liegt dort, 22 cm hoch in der Türebene, praktisch nie. Die Kante trotzdem runden.

**5. Tür liegt auf dem Schwanz.** Dann rastet der Riegel nicht ein, weil die Tür zu hoch steht. Die Katze könnte die Tür hochschieben, bis das Riegelloch den Stift erreicht. Dann wäre die Falle wieder gespannt und offen. Ein weiterer Grund, warum die Tür nie auf den Schwanz fallen darf.

**Maßnahmen:**

| Maßnahme | Wogegen | Stand |
|---|---|---|
| Keine Schwelle, Boden flach durch die Türebene | Scherstelle | Rev. 7 |
| **Lichtschranke S** direkt hinter der Tür (30 mm), **8 mm über dem Boden**. Ausgelöst wird nur, wenn S und A seit 2 s frei sind ([08](08-erkennung-und-chippruefung.md#auslösen)) | Schwanz am Boden im Bereich der Tür | Rev. 7, Bohrung und Röhrchen im Modell |
| Schließkante aus TPU mit Hohlkammer | Restwucht, falls doch etwas darunter liegt | Rev. 7 |
| Sturz der Öffnung und Vorderkante des Bodens runden (R 3) | Kanten | beim Bau |
| Türkontakt (Reed-Schalter): meldet „Tür nicht ganz zu“ | Tür liegt auf etwas, Falle nicht verriegelt | offen |
| Egal wer auslöst (ESP32, Funk, Hand): Der Magnet hängt immer am ESP32, der S und A prüft | Auslösen ohne Prüfung | Konzept |

**Was bleibt:** Ein Schwanz, der **waagerecht ausgestreckt zwischen ca. 1 und 10 cm Höhe** durch die Türebene ragt, sehen weder S (8 mm) noch A (10 cm). Dagegen helfen **weitere Strahlen direkt hinter der Tür** (z. B. 5 und 12 cm hoch) oder eine **längere Falle** (89–92 cm). Mit einer Schwanzattrappe (Schlauch 10 und 25 mm dick) in mehreren Höhen testen ([06](06-testplan.md), Schritt 12).

## Zuschnittliste (Standardparameter)

Die Maße folgen den Parametern im Fusion-Skript. Ändert sich etwas, steht die neue Liste im Validierungsbericht (Körper mit Abmessungen).

| Teil | Stück | Maß in mm | Material | Bearbeitung |
|---|---|---|---|---|
| Boden | 1 | 806 × 283 | Spanplatte 19 | ragt 37 mm vor das Stirnbrett, Führung und Tür stehen darauf, flach durch die Türebene. Vorderkante runden. Oben 2 Nuten längs, durchgehend |
| Stirnbrett | 1 | 511 hoch × 283 | Spanplatte 19 | Ausschnitt 190 × 220 unten mittig, Riegelbohrung Ø 5,5 durch, mittig in 266 mm Höhe. Hinten 2 Nuten senkrecht bis 239 mm Höhe, 1 Nut waagerecht für das Dach (249,5–254,5 mm hoch, 266 mm lang, mittig) |
| Rückwand | 1 | 250 hoch × 283 | Spanplatte 19 | innen 2 Nuten senkrecht, durchgehend, ohne Löcher |
| Oberholm | 2 | 750 × 44 | Spanplatte 19 | unten 1 Nut längs, durchgehend |
| Seitenwand | 2 | 763 × 244 | Polycarbonat 4 | je 28 Lüftungslöcher Ø 10 (2 Reihen), Lichtschranken A, B und S je Ø 8,5, keine Schraublöcher |
| Dach | 1 | 765,5 × 263 | Polycarbonat 4 | 70 Lüftungslöcher Ø 10 (5 Reihen, Raster 50 × 40), 12 Schraublöcher Ø 7 |
| Tür | 1 | 214 breit × 253 hoch | Polycarbonat 4 | Loch Ø 6 mittig, 28 mm über der Unterkante (beim Einbau bohren) |
| Schließkante | 1 | 188 × 7 × 20 | TPU-Druck | U-Profil, steckt 12 mm auf der Tür, unten Hohlkammer 4 × 5 mm |
| Führungsschiene | 6 | 170,3 × 46,5 × 12 | PETG-Druck | je Seite 3 Abschnitte, Schlitz 5 × 14 mm, Schraublöcher Ø 4,5 (Bohrplan) |
| Magnethalter | 1 | 42 × 44 × 23 | PETG-Druck | Stiftführung Ø 5,2, 2 Schraublöcher Ø 4,5 |
| Riegelstift | 1 | Ø 5 × ca. 51 | Stahl | Spitze leicht gerundet, Verbindung zum Magnetanker je nach Magnet |

Alle Nuten: 5 mm breit, 8 mm tief, Außenkante der Nut 12 mm von der Außenkante des Holzteils.

**Außenmaße** des Kastens ca. 806 × 283 × 530 mm (Führung und Magnet liegen innerhalb). Die Röhrchen der Lichtschranken stehen seitlich noch je ca. 18 mm über das Holz. **Gewicht** ca. 8,9 kg, davon ca. 5,8 kg Spanplatte und 3,0 kg Polycarbonat. Mit 16-mm-Platte wird sie leichter, dann werden aber die Nutwangen dünner.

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

- **Lüftung:** 126 Löcher Ø 10 mm, nur im Polycarbonat: je Seitenwand eine Reihe unten und eine knapp unter den Oberholmen, im Dach fünf Reihen zwischen den Holmen. Zusammen ca. 99 cm² offen. Warme Luft zieht durchs Dach ab, frische kommt unten durch die Seiten nach. Die Rückwand bleibt geschlossen, Bohrungen in Spanplatte nehmen Nässe auf.
- **Sonne:** Mit durchsichtigem Dach heizt sich der Kasten in der Sonne schnell auf. Die Falle immer in den Schatten stellen und abdecken, das beruhigt die Katze auch. Die Abdeckung locker auflegen, sie darf die Dachlöcher nicht dicht verschließen.
- **UV-geschütztes Polycarbonat** bestellen (UV-Schutzschicht nach außen). Ohne Schutz vergilbt es im Freien und wird spröde.
- **Schwanz:** Ein ausgestreckter Schwanz kann bis unter die Tür reichen. Maßnahmen und Rechnung im Abschnitt [Schwanzschutz](#schwanzschutz-nachrechnung).
- **Kanten:** Alle Polycarbonatkanten entgraten, die Türunterkante runden.
- **Schrauben:** nur von außen setzen, sie dürfen nirgends in den Innenraum oder in den Türschlitz ragen. Senkköpfe im Bereich der Tür bündig versenken.
- **Polycarbonat dehnt sich** bei Wärme (ca. 2 mm auf 765 mm bei 40 K). Dafür bleibt in den Nuten Luft, im Dach und in den Leisten Löcher Ø 7 mit Karosseriescheiben (siehe [Verschraubung](#verschraubung)).
- **Lichtschranken:** Die Röhrchen stehen außen etwa 18 mm über das Holz. Beim Tragen darauf achten oder eine kleine Schutzkappe vorsehen.
- **Lüftungslöcher** mit einem scharfen Bohrer (Kunststoff- oder Stufenbohrer) bohren, langsam, Platte unterlegen. Beide Seiten entgraten, damit sich keine Kralle an einem Grat verfängt.
- **Nässe und Urin:** Spanplatte quillt. Beschichtete (melaminharzbeschichtete) Platte verwenden oder alles lackieren, die Schnittkanten besonders gut versiegeln. Auf den Boden eine herausnehmbare Unterlage legen. Langfristig wäre Siebdruckplatte robuster.
- **Tür auf Maß bohren:** Die Riegelbohrung im Stirnbrett und das Riegelloch in der Tür erst nach dem Einbau bohren, von hinten **durch die Stiftführung des Magnethalters**. Die Tür dafür in der gespannten Stellung unterlegen (Unterkante der Schließkante 230 mm über dem Boden). So fluchten alle drei Bohrungen.

## Chip-Leser in dieser Falle

**Neu (31.10.2026): Die Antennen sollen außen sitzen,** der Ring im Innenraum entfällt damit. Konzept mit Simulation, Lichtschranken und Auslösung in [08](08-erkennung-und-chippruefung.md). Im CAD-Modell (ab Rev. 3) sitzen Dach- und Seitenantenne sowie die Lichtschranken A und B als Platzhalter außen, Ring und Rahmenspule sind ausgeblendet. Die Punkte unten gelten für den Ring und bleiben als Vergleich stehen.

- **Kein Stahlgitter:** Die Simulation ([05](05-antenne.md)) rechnet mit Gitterdämpfung k = 0,5–1. Hier gibt es kein Gitter, der Ring um den Napf hat also eher mehr Reserve. Prüfen per Messung (Testplan [06](06-testplan.md)).
- **Ring passt:** Innen Ø 190 mm, außen ca. 214 mm. Seitlich bleiben je 18 mm, oben 31 mm Luft. Die Oberholme stören nicht: Wo sie beginnen (97,5 mm von der Mitte), ist der Ring nur 156 mm hoch, der Holm beginnt bei 231 mm. Ringebene 75 mm vor der Napfmitte, dazwischen 7,5 mm Luft zum Napf.
- **Napf aus Kunststoff oder Keramik**, kein Edelstahl, der verstimmt die Antenne.
- **Magnet und Stift** (Stahl) sitzen vorn auf dem Dach, gut 55 cm vom Ring entfernt, das stört nicht.
- **Lichtschranke** 650 mm hinter dem Stirnbrett in 100 mm Höhe. Sie liegt gut 3 cm hinter dem Ring und über dem Napf, wird also nicht verdeckt.

## Offene Punkte

1. Annahmen oben bestätigen (Öffnung, Plattenstärke, Nutmaße, Lochgröße).
2. **Hubmagnet auswählen** (Spannung, Hub ≥ 7 mm, Kraftkennlinie), dann `mag_*` und `riegel_hub` im Skript anpassen und den Magnethalter passend zum Lochbild machen. Haube gegen Regen.
3. **Wer löst aus?** Funk, Lichtschranke oder der ESP32 des Chip-Lesers. Weil die Falle neu ist, kann der ESP32 den Magneten direkt schalten (MOSFET mit Freilaufdiode), ein Optokoppler wie bei der Vereinsfalle ist dann nicht nötig. Damit wäre auch „Lesen vor dem Auslösen“ möglich. Das entscheidet der Verein ([04](04-hardware-konzept.md)).
4. **Entnahme der Katze:** Bisher nur über die Fronttür (Transportbox davorhalten, Riegel ziehen, Tür heben). Eventuell eine zweite Schiebetür in der Rückwand vorsehen.
5. Griff zum Anheben der Tür. **Akku und Elektronik:** in ein eigenes Gehäuse, das auf dem Dach in die Oberholme geschraubt wird oder außen an der Rückwand sitzt. Die Dachlöcher dürfen dabei nicht zugedeckt werden.
6. **Funktionstest** nach dem Bau: Tür 20-mal auslösen, jedes Mal prüfen, ob der Stift über der Tür einrastet. Mit einem Gegenstand von innen gegen die Tür drücken und hebeln.
7. **Schwanzschutz:** Reicht Lichtschranke S, oder kommen weitere Strahlen direkt hinter der Tür dazu (5 und 12 cm hoch)? Oder wird die Falle auf 89–92 cm Innenlänge verlängert? Dazu Türkontakt (Reed-Schalter) einplanen.
