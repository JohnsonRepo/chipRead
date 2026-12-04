# 07 – Eigene Kastenfalle: Gerüst und Auslösemechanik

**Stand 04.12.2026: Planung, Rev. 27 des Modells. Neu: [Elektronik und Hubmagnet am Heck](#am-heck-weit-weg-von-der-spule-rev-27), [Riegelstange aus GFK](#auslösemechanik-riegel-am-hubmagneten) (Rev. 27), damit kein elektrisches oder magnetisches Teil nah an der Eingangsspule sitzt. Davor: [Eingangsspule](#eingangsspule-im-stirnbrett-rev-23) und breitere Falle (Rev. 23), [Seitenwände mit Spiel](#seitenwände-mit-spiel-rev-24) (Rev. 24), [Dämpfer auf dem Anschlag](#dämpfer-und-haltbarkeit-der-tür-rev-25) (Rev. 25), [Dach in der Nut mit Spiel](#dach-in-der-nut-rev-26) und Dachleisten (Rev. 26).** Der Entwickler hat eine gekaufte Rahmenantenne 35,5 × 36 cm (innen frei, 2 mm dick), der Reader liest damit. Nach seinen Tests ist eine Spule direkt am Eingang, durch die die Katze läuft, viel besser als alle anderen Antennen. Sie steckt jetzt versteckt im Stirnbrett und mit dem unteren Schenkel im Boden, dafür ist die Falle innen 330 statt 250 mm breit. Dach-, Seiten-, Boden- und Rahmenspule mit Hauben, Spulenhaltern und Kufen sind aus dem Modell entfernt ([unten](#frühere-antennen-bis-rev-22)). Bis Rev. 22: zweite Tür hinten statt Rückwand, Riegel per Hand, Lichtschranken-Bohrung Ø 9, jedes Teil eine eigene Komponente, einzeln als STEP exportierbar (Rev. 11), Boden mit Stirn- und Heckbrett verschraubt (Rev. 12), Elektronik auf dem Dach mit Gehäuse und Akkufach, Kamerahaube, Türschranke (Rev. 12); Lichtschranke A startet die Videoaufnahme (Rev. 13); Abdeckungen der Lichtschranken (Rev. 15); Stoß der Führungsschienen nicht mehr an einem Loch (Rev. 17); Kamerahaube für die Arducam B0423 mit IMX462 (Rev. 18); Materialblock (Rev. 21). CAD-Modell: [`cad/Kastenfalle`](../cad/README.md#kastenfalle), Schaltung: [10](10-schaltung.md). Noch nichts gebaut. Das Polycarbonat liegt im Warenkorb, siehe [Bestellung](#bestellung-polycarbonat): **Seit Rev. 23 ist nur das Dach anders (763 × 336 statt 263 mm, 96 statt 68 Lüftungslöcher), seit Rev. 26 ohne Schraublöcher, seit Rev. 27 mit anderem Lochbild (95 Löcher, die fehlenden liegen jetzt hinten).** Seitenwände und Türen bleiben gleich.

Die Falle des Vereins ([01](01-falle-bestand.md)) bleibt unverändert. Hier wird eine **eigene Kastenfalle** geplant.

## Vorgaben

- Innenraum **750 × 330 × 250 mm** (L × B × H). Ursprünglich 250 mm breit. Seit Rev. 23 ist die Falle breiter, damit die Eingangsspule (innen frei 355 mm) neben den Seitenwänden im Stirnbrett Platz hat. Die Länge bleibt (Vorgabe 02.12.2026)
- Gerüst aus **Spanplatte**, selbst gesägt
- **Dach und Seitenwände aus Polycarbonat** (Zuschnitt bestellen), **ins Holz eingenutet** statt außen aufgeschraubt, damit Stöße beim Tragen das Holz treffen und nicht das Polycarbonat. **Seitenwände und Dach mit Spiel**, nicht ganz fest, damit sich eine Katze nicht verletzt (Vorgaben 02.12. und 03.12.2026)
- **Kleine Lüftungslöcher in den Polycarbonatteilen**, höchstens Ø 30 mm
- Auslösung mit einem **Elektromagneten**, der **oben auf der Falle** sitzt und nicht nach vorn übersteht
- **Tür: eine einzelne Polycarbonatplatte** in einer Führung aus 3D-Druck- oder Aluminiumteilen
- **Hinten eine zweite Tür statt der Rückwand**, um die Katze von beiden Seiten herauszuholen. Ohne automatischen Mechanismus, ein Riegel per Hand reicht
- **Beim Schließen darf der Schwanz auf keinen Fall eingeklemmt werden** (siehe [Schwanzschutz](#schwanzschutz-nachrechnung))
- **Chip-Leser: nur eine Spule direkt am Eingang**, durch die die Katze läuft, **im Gerüst versteckt** und vor Wasser und anderen äußeren Einflüssen geschützt (Vorgabe 02.12.2026, siehe [Eingangsspule](#eingangsspule-im-stirnbrett-rev-23))
- **Genug Abstand zwischen der Eingangsspule und elektrischen oder magnetischen Bauteilen** (Vorgabe 04.12.2026). Deshalb sitzen Elektronikgehäuse, Akku und Hubmagnet seit Rev. 27 hinten, vorn bleibt kein Metall ([Am Heck](#am-heck-weit-weg-von-der-spule-rev-27))
- **Akku und Elektronik in einem eigenen Gehäuse auf dem Dach**, seit Rev. 27 hinten, auf den hinteren Dachleisten in die Oberholme geschraubt, ohne die Lüftungslöcher zuzudecken. Der Akku lässt sich von außen wechseln, die Elektronik bleibt verschlossen (siehe [Elektronik auf dem Dach](#elektronik-auf-dem-dach-rev-12))

## Aufbau

```
 Seitenansicht, vorn links, hinten rechts

         Tür vorn (gespannt)                                  Heckbrett
             │ Stirnbrett                                         │ Tür hinten (zu)
             │ │ Riegelführung                Elektronikgehäuse   │ │
             ▼ ▼ ▼                                    ▼           ▼ ▼
             ║ ┃┌┐                           ┌───────────────────┐┃
             ║ ┃││                           │ Akku, Platine     │┃
             ║ ┃││                           └─┬───────────────┬─┘┃
           ──╫─╂┤├═ Riegelstange (GFK) im Rohr ╪══════[Magnet]═╪═╡┃ ● ← Steckbolzen (zu)
             ║ ┃└┘▄▄▄▄▄ Dachleisten ▄▄▄▄▄▄   ▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄ ┃ ║
             ║ ┣━━━━━━━━━━ Dach (Polycarbonat, gelocht) ━━━━━━━━━━┫ ║
               ┃▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀ Oberholme ▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀┃ ║
                     Seitenwände aus Polycarbonat, gelocht          ║
 Öffnung 190 × 220                                   Napf           ║  Öffnung 190 × 220
      Spalt 26,5 mm                                  ▄▄▄            ║  Spalt 26,5 mm
           ━━━━━━━━━━━━━━━━━━━━ Boden (Spanplatte) ━━━━━━━━━━━━━━━━━━━━
```

**Gerüst aus Spanplatte:** Boden, Stirnbrett, **Heckbrett**, zwei **Oberholme** (750 × 62 × 19 mm) an den oberen Längskanten und darauf je Seite zwei **Dachleisten** (352,5 × 47 × 19 mm, Rev. 26), die das Dach halten. Stirn- und Heckbrett sind gleich: unten die Türöffnung, oben führen sie die angehobene Tür. Alle Holzteile sind 400 mm breit bzw. außen bündig, also 62 mm breiter als der Kasten aus Polycarbonat. In diesem Rand liegt im Stirnbrett die Eingangsspule.

**Seit Rev. 27** stehen Hubmagnet und Elektronikgehäuse hinten auf dem Dach, direkt vor dem Heckbrett. Vorn sitzt nur die **Riegelführung** aus PETG an der Innenseite des Stirnbretts. Die **Riegelstange aus GFK** läuft in einem GFK-Rohr über das Dach vom Magneten bis durch das Stirnbrett, im Rohr darüber die Zuleitung der Eingangsspule ([Auslösemechanik](#auslösemechanik-riegel-am-hubmagneten)).

## Polycarbonat in Nuten

```
 Querschnitt, linke Längsseite oben und unten

                         ┌─ Dachleiste ─┐   Dach: in der Nut aus Oberholm
   ══════════════════════╗──┘            │   und Dachleiste, 32 mm eingerückt
             ┌───────────┴───────────────┤   (Schnitt vergrößert: unten)
             │      Oberholm    ┌─┐      │
             └──────────────────┤ ├──────┘  ← Nut 6 × 8 mm unten im Oberholm
     Innenraum                  │ │
                                │ │  ← Seitenwand 4 mm, steckt oben und unten 6,5 mm tief
                                │ │
   ┌────────────────────────────┤ ├─────┐
   │      Boden                 └─┘     │  ← Nut 6 × 8 mm oben im Boden
   └────────────────────────────────────┘
                                   ◄─30─►  Holz außen neben der Nut, steht 31 mm über
```

- **Seitenwände** stecken ringsum in Nuten: unten im Boden, oben im Oberholm, vorn im Stirnbrett, hinten im Heckbrett. Außen bleiben 30 mm Holz stehen, das Holz steht also 31 mm über die Platte (bis Rev. 22: 12,5 mm). Die Wände sitzen bewusst nicht fest, sie haben Spiel ([unten](#seitenwände-mit-spiel-rev-24)). In diesem Rand liegt im Stirnbrett die Spulennut der Eingangsspule. Eine Wand oder ein Türrahmen trifft zuerst das Holz. Die Lichtschranken sitzen in dieser Vertiefung auf dem Polycarbonat.
- **Dach** steckt seit Rev. 26 ebenfalls ringsum in Nuten, mit Spiel und ohne Schrauben: vorn und hinten in Stirn- und Heckbrett, an den Längsseiten zwischen Oberholm und aufgeschraubter Dachleiste ([unten](#dach-in-der-nut-rev-26)). Es ist seitlich 32 mm von den Außenkanten eingerückt (bis Rev. 22: 10 mm), so endet seine Nut im Stirnbrett 6,5 mm vor der Spulennut. Bis Rev. 25 lag es auf den Oberholmen und war verschraubt.
- **Nuten:** 6 mm breit (Plattendicke + 2 mm, je Seite 1 mm Spiel, bis Rev. 23 5 mm), 8 mm tief, 30 mm von der Außenkante. Sie liegen alle in Plattenflächen, keine in einer Spanplattenkante, dort würde die Spanplatte ausbrechen. Am Nutgrund bleiben je Seite 1,5 mm Luft. Polycarbonat dehnt sich bei 40 K Temperaturunterschied auf dieser Länge um ca. 1 mm je Seite.
- **Werkzeug:** Oberfräse mit 6-mm-Nutfräser (derselbe wie für die Spulennut) oder Tischkreissäge (zwei Schnitte nebeneinander). Durchgehende Nuten (Boden, Oberholme) und der Falz der Dachleisten gehen auch mit der Säge. An Stirn- und Heckbrett enden die Nuten über der Seitenwand (bei 239 mm Höhe) bzw. neben dem Dach. Das geht am einfachsten mit der Oberfräse. Mit der Säge durchgehend nuten und den sichtbaren Rest oben mit einer Leiste füllen.

### Seitenwände mit Spiel (Rev. 24)

**Vorgabe 02.12.2026:** Die Seitenwände dürfen nicht ganz fest sitzen, sie brauchen etwas Spiel, damit sich eine Katze in der Falle nicht verletzt.

```
 Schnitt durch die Bodennut, vergrößert

        innen │ Seitenwand 4 mm │ außen
              │                 │
   ═══════════╪═╗             ╔═╪════════  Bodenoberseite
              ║▒│             │▒║
              ║▒│             │▒║  ▒ weiches Dichtband 1,5 mm,
              ║▒│             │▒║    auf 1 mm zusammengedrückt
              ║ └─────────────┘ ║
              ╚═════════════════╝  Nut 6 × 8 mm, unten 1,5 mm Luft
```

- **Spiel:** Die Nuten sind 6 statt 5 mm breit, die 4-mm-Platte hat also je Seite 1 mm Luft (`nut_spiel` = 2 mm). Ihre Kanten können bis ca. 17° kippen, die Wand liegt in den Nuten frei auf, statt eingespannt zu sein. Grob gerechnet biegt sie sich bei einem Stoß von 100 N mitten auf die Wand ca. 6 mm durch statt ca. 3 mm eingespannt: Sie gibt nach und federt zurück. Polycarbonat bricht dabei nicht.
- **Kein offener Spalt:** Ein Spalt von 1–2 mm, der beim Anstoßen auf- und zugeht, wäre eine Klemmstelle für eine Kralle, gerade unten am Boden und vorn am Stirnbrett. Deshalb klebt je Seite ein **weiches Dichtband** (Zellkautschuk oder Moosgummi, selbstklebend, ca. 1,5 × 6 mm) am Plattenrand, auf allen vier Kanten, wo die Platte in der Nut steckt (6,5 mm Rand). Es wird auf ca. 1 mm zusammengedrückt, hält die Wand mittig, lässt sie nachgeben und schließt den Spalt. Die Wand klappert auch nicht.
- **Kein Silikon, kein Kleber, keine Schrauben** in den Nuten der Seitenwände: Das würde sie wieder fest machen. (Bis Rev. 23 stand hier noch „ein paar Tupfer Silikon gegen Klappern“, das gilt nicht mehr.)
- **Einschieben:** Die Unterkante gleitet beim Einbau 75 cm durch die Bodennut. Dichtband dort mit etwas Seifenwasser benetzen.
- **Was sich nicht ändert:** Zuschnitt und Bohrungen des Polycarbonats bleiben gleich, die Platte steckt weiter 6,5 mm tief. Das Dach lag in Rev. 24 noch auf und war verschraubt, seit Rev. 26 steckt es genauso mit Spiel in einer Nut ([Dach in der Nut](#dach-in-der-nut-rev-26)). Die Abdeckungen der Lichtschranken stehen jetzt 1,5 mm vor der Wand (bisher 0,5), damit die Wand frei bleibt.

### Dach in der Nut (Rev. 26)

**Vorgabe 03.12.2026:** Die Dachplatte soll wie die Seitenwände in einer Nut sitzen und braucht ebenfalls etwas Spiel.

```
 Schnitt durch die linke Längsseite oben (vergrößert, nicht maßstäblich)

          innen                                                 außen
                         ┌──────────────────────────────────────┐
                         │ Dachleiste 47 × 19 (Spanplatte)       │
                         │ Lippe 13 mm               Spax 4 × 35 │
                         ├───────────────────┐         ▼         │
                          ▒▒ Dichtband oben  │ Falz 16,5 × 6     │
   ═══════ Dach 4 mm ══════════════════════  │ 1,5 mm Luft       │
     ▒▒ Dichtband unten                      │ am Grund          │
   ┌─────────────────────────────────────────┴───────────────────┤
   │ Oberholm 62 × 19                     ┌─┐                    │
   └──────────────────────────────────────┤ ├────────────────────┘
                                          │ │ Seitenwand
```

- **Nut an den Längsseiten:** Dort gibt es keine Plattenfläche, in die eine Nut für ein waagerechtes Dach passt. Der Oberholm liegt flach, seine Innenseite ist eine Spanplattenkante, und dort fräsen wir keine Nut. Deshalb entsteht die Nut aus zwei Teilen, wie bei einer Glasleiste am Fenster: unten der Oberholm, oben eine **aufgeschraubte Dachleiste** mit einem **Falz 16,5 × 6 mm** in ihrer Unterseite. Das Dach steckt 15 mm unter ihrer Lippe, am Falzgrund bleiben 1,5 mm Luft für die Wärmedehnung. Vorn und hinten steckt es wie bisher 6,5 mm tief in der Nut im Stirn- und Heckbrett, die jetzt 250 bis 256 mm hoch liegt (1 mm höher als bisher).
- **Spiel:** Die Nut ist ringsum 6 mm hoch, das 4-mm-Dach hat oben und unten je 1 mm Luft. Es liegt nicht mehr auf dem Holz, sondern schwebt mittig auf Dichtband, deshalb sitzt es 1 mm höher (Unterseite 251, Oberseite 255 mm). **Keine Schrauben mehr durchs Dach**, kein Silikon, kein Kleber. Springt eine Katze gegen das Dach, gibt es nach und federt zurück wie die Seitenwände.
- **Dichtband:** dasselbe wie bei den Seitenwänden (1,5 mm, auf ca. 1 mm zusammengedrückt). **Unten** auf den Oberholm an seine Innenkante, denn dort ist die Fuge von innen zu sehen und keine Kralle soll hineingeraten. **Oben** unter die Lippe der Dachleiste an ihre Innenkante. **Vorn und hinten** wie bei den Seitenwänden beidseitig an den Plattenrand.
- **Regen:** Bis Rev. 25 lag das Dach bewusst nicht zwischen Leisten. Sonst entsteht oben eine Wanne aus Leisten, Stirn- und Heckbrett, in der Regen steht und durch die Lüftungslöcher in die Falle läuft. Deshalb ist die Dachleiste geteilt: je Seite **zwei Leisten 352,5 mm**, mit **15 mm Lücke vorn, in der Mitte und hinten**. An den Lücken läuft das Wasser über die Dachkante auf den Oberholm und nach außen ab. Dicht ist ein gelochtes Dach ohnehin nicht: Bei Regen die Falle abdecken, wie wegen der Sonne.
- **Gehäusefüße:** Sie stehen jetzt auf den Dachleisten und sind mit Spax 4 × 45 durch Fuß und Leiste in den Oberholm geschraubt. Durchs Dach geht keine Schraube mehr. In Rev. 26 auf den vorderen Leisten, seit Rev. 27 auf den hinteren, 20 bis 70 mm vor dem Heckbrett.
- **Was gleich bleibt:** Dachgröße 763 × 336 mm und die 96 Lüftungslöcher (seit Rev. 27 95, anders verteilt). Magnethalter, Riegel und Türen liegen wie in Rev. 25, die Tür bleibt 236 mm hoch. Über dem ganz angehobenen Dach hat der Magnethalter noch 0,5 mm Luft, die Kamerahaube 1 mm (dazwischen Moosgummi).
- **Was sich ändert:** Im Polycarbonat entfallen die 12 Schraublöcher Ø 7. Dazu kommen 4 Dachleisten aus Spanplatte (Zeichnung im [Zuschnitt](../cad/Kastenfalle/zuschnitt/Zuschnitt_Spanplatte.pdf)). Statt 10 × Spax 4 × 20 mit Karosseriescheiben und 2 × 4 × 30 braucht es 10 × 4 × 35 Senkkopf und 2 × 4 × 45, alle aus Edelstahl A2. Das Dichtband wird ca. 4,5 m länger.
- **Einbau:** Dach von hinten einschieben, nach dem Heckbrett die Dachleisten aufschrauben ([Montage](#montage)).

## Verschraubung

- **Die Seitenwände brauchen keine Schrauben.** Sie sind auf allen vier Seiten gefangen und können nicht herausfallen. Löcher wären nur im 6,5 mm schmalen Rand in der Nut möglich, dort würde das Polycarbonat ausreißen. Sie sollen auch nicht fest sitzen: je Seite 1 mm Spiel mit weichem Dichtband, ohne Silikon ([Seitenwände mit Spiel](#seitenwände-mit-spiel-rev-24)).
- **Auch das Dach braucht seit Rev. 26 keine Schrauben.** Es steckt mit Spiel in der Nut aus Oberholm und Dachleiste ([Dach in der Nut](#dach-in-der-nut-rev-26)). Verschraubt werden nur die **Dachleisten**: je Leiste 3 Spax 4 × 35 mit Senkkopf durch die Leiste in den Oberholm, 184,75 mm neben der Mitte. Die Löcher Ø 4,5 oben ansenken.
- **Druckteile** (Führungsschienen, Riegelführung, Magnethalter): Löcher Ø 4,5, Spax mit Linsen- oder Senkkopf.
- **Das Holz wird untereinander verschraubt** und hält damit alles zusammen: Boden von unten in Stirn- und Heckbrett, je Seite eine Spax 4 × 50 mit Senkkopf, **191 mm neben der Mitte**, also außen neben der Spulennut (Rev. 23). Weiter innen geht es vorn nicht mehr: Unter dem Stirnbrett liegt im Boden die Quernut der Eingangsspule über die ganze Spulenbreite. Hinten sitzen die Schrauben an derselben Stelle. Vorn und hinten hält je Seite eine lange Schraube (4 × 50) durch Führungsschiene und Brett den Oberholm, in 240 mm Höhe und 151 mm neben der Mitte. Alle Schrauben von außen vorbohren (Ø 2,5 mm), keine Spitze darf in den Innenraum oder in die Spulennut ragen.
- **Metall bei der Spule:** Die vorderen Bodenschrauben liegen 8 mm neben der Wicklung, die Schrauben der vorderen Führungsschienen 24 mm. Für diese besser **Edelstahl A2** nehmen (nicht magnetisch), Stahl verstimmt die Spule etwas. Ebenso die vier Schrauben der Riegelführung, die oberen sitzen 40 mm unter der Wicklung. Die Schrauben der Führungsschienen sitzen nicht in Höhe der oberen Spulennut (die Spitze reicht bis 6 mm vor die Rückseite, die Nut ist 8 mm tief).

| Wo | Stück | Spax | Einschraubtiefe | Spitze bleibt vor der Innenseite |
|---|---|---|---|---|
| Dachleisten in die Oberholme, 184,75 mm neben der Mitte (A2) | 10 | **4 × 35** Senkkopf | 16 mm | 3 mm (Holm nur 19 mm dick) |
| Füße des Elektronikgehäuses durch die hinteren Dachleisten in die Oberholme, 45 mm vor dem Heckbrett (statt 2 Leistenschrauben, A2) | 2 | **4 × 45** | 16 mm | 3 mm |
| Elektronikgehäuse von innen ins Heckbrett (Rev. 27) | 2 | **4 × 16** | 13 mm | 6 mm vor der Außenseite, an der die hintere Tür läuft |
| Führungsschienen in Stirn- und Heckbrett (vorn A2) | 20 | 4 × 25 | 13 mm | 6 mm |
| Führungsschienen durch Stirn- bzw. Heckbrett in die Oberholme (vorn A2) | 4 | 4 × 50 | ca. 19 mm in den Holm | – |
| Riegelführung von innen ins Stirnbrett, die unteren durch Senkungen im Block (A2, Rev. 27) | 4 | **4 × 20** | 14 mm | 5 mm vor der Vorderseite, an der die Tür läuft |
| Magnethalter von innen ins Heckbrett (Rev. 27) | 2 | **4 × 20** | 14 mm | 5 mm |
| Boden von unten in Stirn- und Heckbrett, je Seite eine, 191 mm neben der Mitte (vorn A2) | 4 | 4 × 50 Senkkopf | 31 mm in die Kante | – |

Einkauf: **20 × Spax 4 × 25, 6 × Spax 4 × 20, 8 × Spax 4 × 50 (4 davon mit Senkkopf für den Boden), 10 × Spax 4 × 35 Senkkopf, 2 × Spax 4 × 45, 2 × Spax 4 × 16, 2 Steckbolzen Ø 5** (siehe [Hintere Tür](#hintere-tür-und-herausholen-der-katze)), jeweils ein paar mehr. In Edelstahl A2: vorn 10 × 4 × 25, 4 × 4 × 20, 2 × 4 × 50 und 2 × 4 × 50 Senkkopf, dazu alle 4 × 35 und 4 × 45 (oben auf der Falle im Regen). Karosseriescheiben braucht es seit Rev. 26 nicht mehr.

**Seit Rev. 27 liegt vorn kein Metall mehr:** Riegelstange und Rohre sind aus GFK, die Riegelführung aus PETG. Hubmagnet, Gehäuse und Akku sitzen 667 bis 719 mm hinter der Spule (bis Rev. 26: Magnet 78 mm unter dem oberen Schenkel, Akku 32 mm dahinter). Die Spule trotzdem erst fertig eingebaut abgleichen: Ihre Zuleitung ist jetzt ca. 85 cm lang ([Eingangsspule](#eingangsspule-im-stirnbrett-rev-23)).

### Bohrplan

Maße in mm, Lochmitte.

| Teil | Löcher | ab Vorderkante (Tür) | quer |
|---|---|---|---|
| Dachleiste (4 ×, 352,5 × 47), seit Rev. 26 statt der Löcher im Dach | 3 × Ø 4,5, oben ansenken | 30, 176,25, 322,5 ab ihrem Ende. Die Leisten liegen 15 bis 367,5 und 382,5 bis 735 hinter dem Stirnbrett | 15,25 von der Außenkante (184,75 von der Mitte) |
| Boden (824 × 400), Schrauben in Stirn- und Heckbrett | 4 × Ø 4,5, von unten ansenken | 27,5 und 796,5 (Mitte von Stirn- bzw. Heckbrett) | 9 vom Rand (191 von der Mitte) |
| Boden, **Quernut** der [Eingangsspule](#eingangsspule-im-stirnbrett-rev-23) | 6 breit, 11 tief, von oben | 27 bis 33 (Fräsermitte 30), liegt unter dem Stirnbrett | 18 bis 382, also 182 nach jeder Seite |
| Stirnbrett, **Spulennut** (Innenseite) | 6 breit, 8 tief | senkrecht von der Unterkante bis 356,5 hoch, quer von 350,5 bis 356,5 hoch | senkrecht 18 bis 24 vom Rand (176 bis 182 von der Mitte), quer über 364 |

| Teil | Löcher | ab Unterkante des Teils | quer |
|---|---|---|---|
| Führungsschiene, Abschnitt 1 (vorn und hinten je 2 ×, 250 × 71 × 12, unten 25 mm ohne Schlitz = Anschlag) | Ø 4,5 | 20, 125, **240,5** (lange Schraube in den Oberholm) | 15 von der Außenkante (151 von der Mitte) |
| Führungsschiene, Abschnitt 2 (vorn und hinten je 2 ×, 236 × 71 × 12) | Ø 4,5 | 20, 118, 216 | 15 von der Außenkante |
| Führungsschiene hinten, zusätzlich für die Steckbolzen | Ø 5,5 | Abschnitt 1: 227,5 (offen halten), Abschnitt 2: 17,5 (= 267,5 über dem Boden, verriegelt) | 6 von der Innenkante (101 von der Mitte) |
| Heckbrett, Sacklöcher für die Steckbolzen | Ø 5,5 × 8 tief, von außen | 227,5 und 267,5 über dem Boden | je 101 neben der Mitte |
| Riegelführung, Wand am Stirnbrett (Rev. 27) | 4 × Ø 4,5, die unteren von hinten mit Senkung Ø 10 im Block; Stangenführung Ø 5,2 | Schrauben 11 und 54 über der Unterseite (Riegelachse 267,5 und 310,5 über dem Boden), Stange 11 | Stange mittig, Schrauben je 16 daneben |
| Magnethalter, Wand am Heckbrett (Rev. 27) | 2 × Ø 4,5; Stangenführung Ø 6 im Stutzen | 11 über der Unterseite (267,5 über dem Boden) | Stange mittig, Schrauben je 16 daneben |
| Stirn- und Heckbrett, Innenseite | Ø 2,5 vorbohren, mit der Bohrlehre_Magnethalter anzeichnen (am Heckbrett nur die unteren 2 Löcher); am Heckbrett zusätzlich 2 × für das Gehäuse (Bohrlehre_Gehaeuse) | – | – |
| Stirn- und Heckbrett, Unterkante | Ø 2,5 × 31 tief in die Kante, mittig in der Dicke. Beim Zusammenbau durch die Löcher im Boden bohren | – | je 191 neben der Mitte |

Die Abschnitte stehen von unten nach oben auf dem Boden: Abschnitt 1 von 0 bis 250 mm, Abschnitt 2 bis 486 mm Höhe. Der Stoß liegt 7,25 mm über dem Loch der langen Schraube und 14,75 mm unter dem oberen Steckloch, und keine Türkante läuft über ihn (bis Rev. 16 lag er bei 243 mm, nur 0,25 mm über dem Schraubenloch). Zwischen ca. 247 und 259 mm Höhe sitzt keine Schraube, dort liegt hinten im Stirnbrett die Nut für das Dach, ebenso nicht zwischen 348 und 359 mm (obere Spulennut). Die Schienen enden seit Rev. 23 15 mm hinter ihren Schrauben (71 mm breit statt bis zur Außenkante), das spart Druckmaterial.

## Montage

**Vorher, am liegenden Stirnbrett:** Eingangsspule nachmessen (innen frei quer und hoch, Wicklung breit und dick, wo die Zuleitung abgeht, wie lang sie ist) und die Maße im Skript eintragen (`es_*`), dann die Spulennut ins Stirnbrett und die Quernut in den Boden fräsen ([Eingangsspule](#eingangsspule-im-stirnbrett-rev-23)). Nuten lackieren, die Spanplatte ist dort offen. Stirnbrett mit der Innenseite nach oben auf zwei Leisten legen, Spule an den Nutgrund drücken (ihr unterer Schenkel steht 11 mm über die Unterkante), Zuleitung in der oberen Nut zur Lücke 4 mm links der Mitte führen. **Am Modul probelesen**, Spule dabei frei von Metall. Erst dann Silikon in die Nut und die sechs Abdeckleisten bündig eindrücken, um die Zuleitung nur Silikon. Das Brett ab jetzt nicht auf den überstehenden Schenkel stellen.

1. Seitenwände und Dach kommen mit den Lüftungslöchern vom Zuschnitt ([Bestellung](#bestellung-polycarbonat)). Alle Löcher und Kanten beidseitig entgraten, die Türunterkanten runden.
2. **Stirnbrett zuerst** (Rev. 23, wegen der Spule): senkrecht von oben auf den Boden setzen (Innenseite 37 mm hinter der Vorderkante des Bodens), dabei taucht der untere Schenkel in die Quernut. Durch die zwei Löcher im Boden Ø 2,5 in die Kante vorbohren und von unten mit Spax 4 × 50 (Senkkopf, Edelstahl A2) verschrauben.
3. Dichtband auf beide Seiten der Plattenränder kleben ([Seitenwände mit Spiel](#seitenwände-mit-spiel-rev-24)), dann die Seitenwände von hinten in die Nuten von Boden und Stirnbrett schieben (Unterkante mit Seifenwasser). Ihre vordere untere Ecke taucht dabei in die Quernut, 1,5 mm über der Wicklung. Kein Silikon in diese Nuten.
4. Oberholme von oben auf die Seitenwände setzen, die Nut über die Oberkante. Oben auf jeden Oberholm an seine Innenkante Dichtband kleben (Auflage des Daches). Vordere Führungsschienen (je Seite 2 Abschnitte, der mit dem Anschlag unten) anschrauben. Die langen Schrauben (4 × 50) gehen durch Führung und Stirnbrett und halten die Oberholme vorn. Vorn Edelstahl A2.
5. Dichtband vorn und hinten beidseitig an den Dachrand kleben, Dach von hinten auf das Dichtband der Oberholme legen und in die Nut im Stirnbrett schieben. Nicht schrauben.
6. Heckbrett hinten ansetzen, die Nuten über Seitenwände und Dachhinterkante, und von unten mit dem Boden verschrauben wie das Stirnbrett. Hintere Führungsschienen mit den langen Schrauben anschrauben. Weil das Heckbrett zum Plattentausch abgenommen wird, diese Schrauben nur handfest anziehen. Hält eine in der Kante nicht mehr, das Loch mit Holzleim und Zahnstochern füllen und neu vorbohren. Dann die **Dachleisten** (Rev. 26): Dichtband unter die Lippe an ihre Innenkante kleben, die Leisten außen bündig auf die Oberholme legen, Lippe über der Dachkante, 15 mm Lücke vorn, in der Mitte und hinten. Durch ihre Löcher Ø 2,5 in den Oberholm vorbohren und mit Spax 4 × 35 (Senkkopf, A2) festschrauben. Die hinterste Schraube der hinteren Leisten (45 mm vor dem Heckbrett) erst mit dem Gehäusefuß setzen (Schritt 11).
7. **Bodenleiste:** Silikon in die Quernut in der Türöffnung, die Bodenleiste bündig eindrücken, abziehen. Die Fuge zwischen Stirnbrett und Boden vorn und hinten mit einer dünnen Silikonnaht schließen, darunter bleibt die Quernut ein geschlossener Kanal.
8. Türunterkanten runden und entgraten, beide Türen von oben in die Schlitze schieben. Steckbolzen hinten in die oberen Löcher.
9. **Riegel (Rev. 27):** Riegelführung mit den zwei unteren Schrauben (Spax 4 × 20, A2) vorläufig an das Stirnbrett schrauben, Lage mit der Bohrlehre_Magnethalter. Durch ihre Stangenführung die **Riegelbohrung Ø 5,5 durch das Stirnbrett** bohren. Dann die vordere Tür so unterlegen, dass ihre Unterkante 230 mm über dem Boden liegt, und durch dieselbe Bohrung das **Riegelloch Ø 6 in die Tür** bohren. So fluchten alle Bohrungen. Riegelführung wieder abschrauben.
10. Magnethalter hinten an das Heckbrett schrauben (2 Spax 4 × 20, untere Löcher der Bohrlehre), Hubmagnet einsetzen, die Kupplung (Gewindehülse) auf das Ende seines Ankers. Zuleitung der Eingangsspule durch das obere Rohr ziehen. Beide Rohre hinten in die Sockel des Magnethalters stecken, vorn die Riegelführung auf die Rohre schieben, dabei die Zuleitung in ihren Kanal an der Seite zum Stirnbrett legen; die Wand deckt die Lücke der Abdeckleisten zu. Riegelführung mit allen vier Schrauben festschrauben. Riegelstange (GFK Ø 5, vorn leicht gerundet) von vorn durch Stirnbrett, Riegelführung und Rohr bis in die Kupplung schieben und deren Länge so einstellen, dass die Spitze gespannt 2 mm vor der Tür steht.
11. **Elektronik** ([unten](#elektronik-auf-dem-dach-rev-12)), seit Rev. 27 hinten: Kamera hochkant an die Halteplatte der Kamerahaube schrauben, ihr Stecker zeigt zum Spalt an der Fachwand. Das Flachbandkabel durch den Spalt und den Schlitz nach oben führen, die IR-Strahler in die Seitenfächer, ihre Leitungen durch die Löcher daneben. Kamerahaube von innen an den Gehäuseboden schrauben. Die Füße auf die hinteren Dachleisten setzen und mit je einer Spax 4 × 45 durch das hinterste Loch der Leiste (45 mm vor dem Heckbrett) in den Oberholm schrauben. Lesemodul im Elektronikfach auf Abstandsbolzen setzen. Gehäuse aufsetzen, dabei die Zuleitung der Eingangsspule aus dem Stutzen des Magnethalters durch die Kabelverschraubung M12 im Gehäuseboden führen, ebenso die Leitung des Hubmagneten. Von innen mit 4 × M4 auf die Arme der Füße und mit 2 × Spax 4 × 16 ins Heckbrett schrauben (mit der Bohrlehre_Gehaeuse anzeichnen, Ø 2,5 vorbohren). Zuleitung ans Lesemodul.
12. **Lichtschranken** ([unten](#abdeckungen-der-lichtschranken-rev-15)): LED bzw. Fototransistor von hinten in die Fassung der Abdeckung schieben, Kabel durch die Nut nach oben führen, Fassung und Nut mit schwarzem Heißkleber schließen. Moosgummi auf die Strebenenden, die Abdeckung schräg in die Vertiefung setzen, den Lichtkanal auf die Bohrung ausrichten und gerade drücken. Sender auf die eine Seite, Empfänger gegenüber.
13. **Riegel prüfen:** Magnet bestromen, die Spitze muss hinter die Tür zurückgehen (Hub ≥ 7 mm), stromlos wieder 2 mm vor der Tür stehen. Die Stange darf im Rohr nicht klemmen.
14. **Eingangsspule prüfen:** Mit Akku im Fach, Gehäuse und Hubmagnet montiert den Leser einschalten, abgleichen (die lange Zuleitung bringt Kapazität mit) und mit dem Testchip in der Türöffnung lesen ([06](06-testplan.md)). Liest er schlechter als auf dem Tisch, mit und ohne Akku vergleichen.

**Eine Platte tauschen:** von hinten, die Spule bleibt unberührt. Seit Rev. 27 zuerst das Gehäuse lösen (Akku heraus, Deckel auf, Zuleitung und Magnetleitung abklemmen bzw. ablöten, 2 Spax im Heckbrett und die zwei Fußschrauben 4 × 45 heraus, Gehäuse mit den Füßen abheben) und den Magnethalter vom Heckbrett schrauben, die Rohre hinten aus seinen Sockeln ziehen. Dann hintere Führungsschienen samt langen Holmschrauben und hintere Bodenschrauben lösen, Heckbrett nach hinten abziehen, Seitenwand nach hinten herausschieben. Für das Dach zusätzlich die hinteren Dachleisten abschrauben. Dann gleitet das Dach nach hinten heraus, unter den vorderen Leisten hindurch (Dichtband mit etwas Seifenwasser benetzen). Das Stirnbrett geht nur nach oben ab (der Schenkel steckt in der Quernut), also erst Dach und Seitenwände heraus.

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

- **Tür:** eine einzelne Polycarbonatplatte, 214 × 236 × 4 mm, Unterkante gerundet und entgratet. Gespannt hängt sie an der Riegelstange, geschlossen steht sie auf dem Anschlag in den Führungen.
- **Führungsschienen:** je Seite eine gedruckte Schiene (PETG) mit Schlitz 5 mm breit und 14 mm tief, vorn 4 mm Wand, hinten 3 mm Wand zum Stirnbrett. Die Tür gleitet auf PETG statt auf Spanplatte. Je Seite 2 Abschnitte (250 und 236 mm), damit sie auf den A1 passen. Flach auf der Rückseite drucken, die vordere Wand überbrückt den Schlitz. Die Abschnitte stumpf stoßen und die Stoßkanten im Schlitz leicht anfasen, damit die Tür nicht hängen bleibt.
- **Aluminium** geht auch: ein U-Profil mit 5–6 mm lichter Weite je Seite, auf das Stirnbrett geschraubt (über eine Leiste oder einen gedruckten Halter). Dann die Parameter `fuehr_*` an das Profil anpassen. Gedruckt ist der Schlitz genauer, und es gibt kein Metall nahe der Tür.
- **Anschlag statt Boden:** Der Schlitz endet 24,5 mm über dem Boden, darauf klebt ein Dämpfer aus Moosgummi (2 mm, Rev. 25). Die Tür steht auf ihm 26,5 mm über dem Boden, beim Aufprall mit ganz zusammengedrücktem Dämpfer bleiben 25 mm frei ([Schwanzschutz](#schwanzschutz-nachrechnung), [Dämpfer](#dämpfer-und-haltbarkeit-der-tür-rev-25)).
- **Keine Schwelle.** Der Boden geht flach durch die Türebene, eine Schwelle wäre eine Scherstelle. Die Tür hält unten nur in den Führungen. Drückt die Katze dagegen, biegt sich die Unterkante in der Mitte grob 5 mm nach außen. Eine Öffnung, durch die sie passt, entsteht dabei nicht.
- **Keine Schließkante:** Die Tür setzt auf nichts auf, eine weiche Kante bringt nichts mehr (bis Rev. 8 gab es eine aus TPU). Die Tür ist um den Spalt kürzer, damit der Riegel geschlossen weiter 2,5 mm über ihr liegt.
- **Vorderste Stelle der Falle** ist der Boden, 37 mm vor der Innenseite des Stirnbretts (18 mm vor seiner Außenseite). Nach vorn ragt kein Magnet mehr.



### Dämpfer und Haltbarkeit der Tür (Rev. 25)

**03.12.2026, Wunsch des Entwicklers:** Die Tür soll nicht nach einigen Auslösungen kaputtgehen. Polycarbonat hält den Aufprall gut aus: Die Tür (242 g) fällt 204 mm, das sind ca. 0,5 J, so viel wie ein Smartphone aus 25 cm Höhe. Polycarbonat bleibt auch bei −40 °C zäh. Eher nutzt sich der Anschlag in der Führung ab, und kaputt geht eine PC-Tür meist an Reinigern oder Kerben, nicht am Aufprall.

```
 Schlitz der Führung, unteres Ende (Schnitt quer zur Tür)

        │ Tür │
        │     │   zu: 26,5 mm über dem Boden
      ┌─┴─────┴─┐
      │▓▓▓▓▓▓▓▓▓│  Dämpfer, Moosgummi 2 mm, beim Aufprall bis ca. 0,5 mm
      ├─────────┤  Schlitzende 24,5 mm
      │ Führung │
   ═══╧═════════╧═══ Boden
```

- **Dämpfer:** je Führung ein Stück Moosgummi (Zellkautschuk, selbstklebend) 5 × 15 × 2 mm auf dem Anschlag, vier Stück (vorn und hinten je zwei, `Daempfer_*` im Modell). Er fängt die Tür auf ca. 1,5 mm Weg ab statt hart: schont Tür und Führung und macht das Zufallen leiser, das erschreckt die Katze weniger.
- **Schwanzschutz bleibt:** Der Schlitz endet 0,5 mm unter den 25 mm (`daempf_min`), so bleiben unter der Tür auch beim Aufprall mit ganz zusammengedrücktem Dämpfer **25 mm** frei. Zu steht sie auf 26,5 mm, angehoben bis an den Riegel 29 mm. Wie stark der gekaufte Gummi sich zusammendrücken lässt, am Stück messen und `daempf_min` eintragen.
- **Tür bleibt 236 mm hoch:** Riegelstift und Magnethalter liegen um den Dämpferhub (1,5 mm) höher, die Riegelachse also 267,5 statt 266 mm, das Riegelloch in der Tür 37,5 statt 36 mm über der Unterkante. Beides wird ohnehin erst beim Einbau gebohrt. Das Polycarbonat bleibt wie bestellt.
- **Nachkleben:** Der Dämpfer setzt sich mit der Zeit. Steht die geschlossene Tür unter 26 mm oder rastet der Riegel nicht mehr sauber über ihr ein, das Stück tauschen (Dauertest in [06](06-testplan.md), Schritt 12).
- **Reiniger:** Polycarbonat bekommt von Alkohol, Spiritus, Aceton, Verdünner und ammoniakhaltigen Reinigern Spannungsrisse (erst weiße Haarlinien, dann reißt es, oft vom Riegelloch aus). Nur lauwarmes Wasser mit neutraler Seife. Desinfektionsmittel nur, wenn es für Polycarbonat freigegeben ist. Urin abwaschen.
- **Kerben vermeiden:** Die Türen kommen mit gesägten Kanten. Unterkante entgraten und runden, die beiden unteren Ecken mit der Feile auf ca. 2–3 mm Radius runden (sie setzen auf den Dämpfer auf).
- **Riegelloch bohren:** scharfer Bohrer, niedrige Drehzahl, wenig Druck, Platte unterlegen, beide Seiten entgraten. Ein stumpfer Bohrer erhitzt den Rand, dort beginnen später Risse.
- **Kein Acrylglas (Plexiglas, PMMA):** sieht gleich aus, ist aber spröde und springt besonders bei Kälte. UV-geschütztes Polycarbonat nehmen.

## Hintere Tür und Herausholen der Katze

Statt der Rückwand sitzt hinten ein **Heckbrett** mit derselben Öffnung (190 × 220 mm) wie vorn und davor eine **zweite Tür**. Tür und Führungsschienen sind dieselben Teile wie vorn, nur ohne Magnet und ohne Riegelloch. Geschlossen steht auch sie auf dem Anschlag, 25 mm über dem Boden.

**Warum eine Schiebetür und keine Klappe:** Beim Umsetzen wird eine Transportbox dicht vor die Öffnung gehalten, dann geht die Tür nach oben. Eine Klappe würde zwischen Falle und Box im Weg sein.

**Riegel per Hand:** je Seite ein **Steckbolzen Ø 5 mm** (Stahl, mit Ring oder Kopf, an einer Schnur an der Falle gesichert). Er geht von außen durch die Führungsschiene in ein Sackloch im Heckbrett, mitten über der Türecke im Schlitz. Es gibt zwei Löcher je Seite:

| Loch | Höhe | Wirkung |
|---|---|---|
| oben | 267,5 mm | **verriegelt:** Der Bolzen liegt 2,5 mm über der geschlossenen Tür, sie lässt sich nicht hochschieben (wie vorn die Riegelstange) |
| unten | 227,5 mm | **offen halten:** Die angehobene Tür steht auf den Bolzen. Beim Umsetzen hat man beide Hände frei |

Die Bolzenköpfe bleiben innerhalb der Bodenkante, hinten ragt nichts über.

**Katze herausholen, hinten:**

1. Transportbox mit offener Tür dicht vor die hintere Öffnung halten oder mit Spanngurten an der Falle festmachen.
2. Beide Steckbolzen ziehen, Tür hochschieben, Bolzen in die unteren Löcher stecken. Die Tür bleibt offen.
3. Die Katze läuft meist von selbst in die dunkle Box. Falle vorn abdecken, Box nicht.
4. Bolzen ziehen, Tür langsam absenken (sie steht auf dem Dämpfer, 26,5 mm Spalt), Bolzen oben einstecken. Box schließen.

Der Napf steht direkt vor der hinteren Öffnung. Einen flachen Napf nehmen, über den die Katze steigen kann.

**Katze herausholen, vorn:** Transportbox vor die Fronttür halten, Magnet bestromen (siehe [Spannen](#auslösemechanik-riegel-am-hubmagneten)), Tür hochschieben, bis die Stange im Loch einrastet. Danach noch einmal bestromen, die Tür fällt auf den Anschlag. Ohne Akku geht es nur hinten.

**Beim Fangen** bleibt die hintere Tür zu und verriegelt.

## Auslösemechanik: Riegel am Hubmagneten

```
  gespannt                                      zu und verriegelt

  Tür  Stirnbrett  Riegelführung                Tür  Stirnbrett  Riegelführung
   ║    ┃┌───┐                                        ┃┌───┐
 ──╫────┨┤   ├════ Stange zum Magneten          ──────┨┤   ├════ Stange über
   ║    ┃└───┘        am Heck                    ║    ┃└───┘           der Tür
   ║    ┣━━━━━━━━━━━━━━━━━━━━━━━ Dach            ║    ┣━━━━━━━━━━━━━━━━━━━━━━━ Dach
   ║    ┃                                        ║    ┃
   Tür hängt an der Stange, Öffnung frei         Tür unten, lässt sich nicht hochschieben
```

1. **Gespannt:** Der Hubmagnet liegt seit Rev. 27 hinten auf dem Dach, am Heckbrett unter dem Elektronikgehäuse. Er hält über eine Kupplung die **Riegelstange aus GFK** (Ø 5 mm, ca. 756 mm lang). Sie läuft in einem GFK-Rohr über das Dach nach vorn, durch die Riegelführung an der Innenseite des Stirnbretts und die Bohrung im Stirnbrett (19 mm lange Führung) und steckt im Loch der Tür, 37,5 mm über ihrer Unterkante. Die Riegelachse liegt 267,5 mm hoch, also über dem Dach (bis Rev. 24 266 mm, dann 1,5 mm höher wegen des Dämpfers).
2. **Auslösen:** Der Hubmagnet zieht die Stange um mindestens 7 mm zurück, bis hinter die Tür. Die Tür fällt 204 mm (frei ca. 0,20 s) auf den Dämpfer.
3. **Verriegelt:** Der Magnet wird stromlos, seine Feder schiebt die Stange wieder vor. Weil die Tür so hoch ist, dass ihre Oberkante 2,5 mm unter der Stange liegt, sitzt die Stange jetzt über der Tür. Die Katze kann die Tür nicht hochschieben. Das ist die Aushebelsicherung, ohne weiteres Teil.

**Strom fließt nur beim Auslösen** (mindestens 0,5 s, damit die Stange erst zurückkommt, wenn die Tür unten ist). Fällt der Akku aus, bleibt die Tür offen.

**Spannen:** Den Magneten bestromen, Tür hochschieben, bis die Stange ins Loch schnappt. Die Spitze dafür leicht runden. Bis Rev. 26 ging das auch per Hand am Stift hinten am Magneten; am Heck sitzt die Kupplung jetzt unter dem Gehäuse und ist schlecht zu greifen. **Offen:** Vorschlag für die Firmware: Taster gedrückt halten zieht den Riegel, höchstens einige Sekunden am Stück (Erwärmung des Magneten). Oder ein Griff an der Kupplung, der seitlich unter dem Gehäuse herausragt.

**Riegelstange aus GFK (Rev. 27, Entscheidung des Entwicklers 04.12.2026):** Vorgabe ist genug Abstand zwischen der Eingangsspule und elektrischen oder magnetischen Bauteilen ([Am Heck](#am-heck-weit-weg-von-der-spule-rev-27)). Bis Rev. 26 lag der Hubmagnet direkt hinter dem Stirnbrett, 78 mm unter dem oberen Schenkel, und sein Stahlstift ging durch die Öffnung der Spule. GFK (glasfaserverstärkter Kunststoff) leitet nicht und ist nicht magnetisch, die Spule merkt die Stange nicht.

- **Kaufteile:** GFK-Vollstab Ø 5 mm (Drachen- oder Modellbau, 1 m) und zwei GFK-Rohre 8 × 6 mm (je 643 mm, aus 1 m). Ein Rohr führt die Stange, das zweite, 10 mm darüber, die Zuleitung der Eingangsspule. Die Rohre stecken nur in den Sockeln von Riegelführung und Magnethalter (12 mm tief, je Ende 1 mm Luft), zum Tauschen einen Halter abschrauben.
- **Kräfte:** Beim Auslösen zieht der Magnet, die Stange ist auf Zug belastet. Zurück schiebt sie die Feder mit wenigen N, im Rohr kann sie nicht ausknicken. Frei ist sie nur vor dem Magneten, auf ca. 33 mm.
- **Länge:** Die Kupplung (Gewindehülse auf dem Anker) stellt sie ein: gespannt steht die Spitze 2 mm vor der Tür. Wärmedehnung der Stange bei 40 K ca. 0,2 mm, das spielt keine Rolle.
- **Riegelführung** (PETG, 42 × 52 × 106 mm) an der Innenseite des Stirnbretts: unten Stangenführung Ø 5,2 und die zwei Rohrsockel, darüber eine Wand bis über die Spulennut. Sie deckt die Lücke der Abdeckleisten zu, aus der die Zuleitung kommt, und führt sie in einem Kanal an der Seite zum Stirnbrett nach unten ins obere Rohr. 4 Spax 4 × 20 aus Edelstahl A2, die unteren durch Senkungen Ø 10 im Block, die oberen 40 mm unter der Wicklung.
- **Magnethalter** (PETG, 87 × 44 × 28 mm) am Heckbrett: der alte Halter mit einem Stutzen für die Rohre, dazwischen Platz für Ankerende, Kupplung und Hub. Die Zuleitung tritt im Stutzen nach oben aus, zur Kabelverschraubung im Gehäuseboden. 2 Spax 4 × 20, Kopf und Bit gehen durch je eine seitlich offene Aussparung im Stutzen.

**Hubmagnet (Kaufteil, noch offen):**

- Typ **Zugmagnet mit Rückstellfeder** (stromlos ausgefahren)
- Hub **≥ 7 mm**. Bei weniger Hub `stift_vor` (Überstand vor der Tür, 2 mm) verkleinern, aber nicht unter 1 mm.
- Baugröße im Modell 30 × 20 × 16 mm (Platzhalter). Der Magnet liegt seit Rev. 27 unter dem Elektronikgehäuse, dort vor direktem Regen geschützt.
- **Kraft am Hubanfang** (voller Hub, dort ist ein Zugmagnet am schwächsten) laut Kennlinie **≥ ca. 3 N**: Federkraft plus Reibung der Stange unter der ca. 250 g schweren Tür und im Rohr. Annahme, ungeprüft.
- **Spannung** passend zur Versorgung wählen. Am 2S-Akku des Chip-Lesers (6,0–8,4 V) bringt ein 12-V-Magnet nur einen Teil seiner Kraft, besser ein 6-V-Typ.
- Wie Stange und Anker verbunden werden, hängt vom gewählten Magneten ab: im Modell eine Gewindehülse (Kupplung, 20 mm Platz vor dem Magneten), die zugleich die Länge einstellt. Hat der Anker kein Gewinde, eine Klemmhülse.

**Warum kein Haftmagnet?** Ein Haftmagnet, der die Tür offen hält, braucht dauernd Strom und lässt die Tür bei leerem Akku zufallen. Dann sitzt eventuell eine Katze in der Falle, ohne dass jemand Bescheid weiß.

## Schwanzschutz: Nachrechnung

**Vorgabe:** Beim Schließen darf der Schwanz auf keinen Fall eingeklemmt werden. Gerechnet mit [`sim/schwanz.py`](../sim/schwanz.py), Maße wie im CAD-Modell. Die Katzenmaße sind Schätz- und Literaturwerte, an Vereinskatzen nachmessen.

### Lösung: Die Tür bleibt 25 mm über dem Boden stehen (Rev. 8)

Der Schlitz der Führungsschienen endet unten 24,5 mm über dem Boden, darauf klebt ein Dämpfer aus 2 mm Moosgummi (Rev. 25). Auf ihm setzt die Tür mit ihren Ecken auf und steht 26,5 mm über dem Boden. Unter der Tür bleiben **mindestens 25 mm frei**, auch im Moment des Aufpralls, wenn der Dämpfer ganz zusammengedrückt ist. Angehoben bis an den Riegel sind es 29 mm. Das ist rein mechanisch, ohne Lichtschranke und ohne Elektronik:

- **Schwanz** (ca. 10–25 mm dick mit Fell) und **Pfote** (flach am Boden ca. 15–25 mm hoch) passen unter die Tür. Die Tür erreicht sie nicht.
- **25 mm** entspricht dem Mindestspalt, den der Maschinenbau gegen das Quetschen eines Fingers fordert (ISO 13854). Wer auf Nummer sicher gehen will, nimmt 30 mm (Parameter `spalt_unten`).
- **Der Riegel rastet immer ein**, weil die Tür nie auf etwas aufliegt. Vorher (Rev. 7) hätte eine Tür, die auf dem Schwanz liegt, den Riegel blockiert.
- **Keine Schwelle**, der Boden geht flach durch die Türebene. Unter der Tür gibt es also keine feste Kante, an der etwas abgeschert werden könnte.
- Die Tür fällt nur noch 204 mm (242 g). Die Führungen passen dadurch in **zwei Abschnitten** auf den A1, und die Falle wird 2,5 cm niedriger.

### Was dazu gerechnet wurde

**1. Scherstelle an der Schwelle (Rev. 6, behoben in Rev. 7).** Die gedruckte Schwelle stand 12 mm hoch und lag nur **0,5 mm** vor der Tür. Ein Schwanz über der Schwelle wäre zwischen fallender Türkante und Schwellenkante abgeschert worden.

**2. Reichweite.** Liegt der Schwanz ausgestreckt am Boden, wo ist seine Spitze im Moment des Auslösens?

| Nase bei | Körper 40 cm | Körper 46 cm | Körper 50 cm |
|---|---|---|---|
| Napfmitte (68 cm), Schwanz 25 cm | 5 cm vor der Tür | **unter der Tür** | **unter der Tür** |
| Napfmitte (68 cm), Schwanz 30 cm | knapp vor der Tür | **unter der Tür** | **unter der Tür** |
| Lichtschranke B (65 cm), Schwanz 25 cm | 2 cm vor der Tür | **unter der Tür** | **unter der Tür** |

Schon eine mittelgroße Katze erreicht mit ausgestrecktem Schwanz die Tür. Mit 75 cm Innenlänge lässt sich das geometrisch nicht verhindern, dafür bräuchte die Falle ca. 89–92 cm. Deshalb der Spalt unter der Tür.

**3. Wucht.** Die Tür (242 g) fällt 204 mm: 0,48 J, 2 m/s, auf den Dämpfer. Am Boden trifft sie nichts mehr. Ragt ein Schwanz **in der Luft** durch die Türebene, wird er getroffen und nach unten in den Spalt gedrückt. Eingeklemmt wird er nicht, er weicht aus, deshalb ist die Kraft klein. Eine weiche Schließkante ist dafür nicht nötig, die Türunterkante wird nur gerundet.

**4. Sturz der Öffnung.** Zwischen Tür und Stirnbrett bleiben 3,5 mm. Die Tür passiert den Sturz in 220 mm Höhe schon nach 10 mm Fall mit 0,44 m/s, also kaum Wucht. Ein Schwanz liegt dort, 22 cm hoch in der Türebene, praktisch nie. Die Kante trotzdem runden.

### Worauf man achten muss

- **Nichts Dickes in den Spalt legen.** Eine Unterlage im Kasten darf höchstens 2–3 mm dick sein. Kein Futter und keine Decke an die Tür.
- **Sehr junge Kätzchen:** Ein Kopf passt nicht durch 26,5–29 mm (zu auf dem Dämpfer bis angehoben an den Riegel, Rev. 25; vorher 25–27,5 mm). Für Kätzchen unter ca. 8 Wochen trotzdem mit dem kleinsten Tier prüfen, das gefangen werden soll.
- **Pfote draußen:** Die Katze kann durch den Spalt nach draußen greifen. Die Falle deshalb wie üblich abdecken und nicht unbeaufsichtigt dort stehen lassen, wo Hunde oder Füchse hinkommen.
- **Anschlag gedämpft (seit Rev. 25 fest im Modell):** 2 mm Moosgummi auf dem Anschlag, der Schlitz endet dafür tiefer und der Riegel liegt höher, Spalt und Riegel stimmen also weiter ([Dämpfer](#dämpfer-und-haltbarkeit-der-tür-rev-25)).
- **Auslösen nur, wenn A seit 2 s frei ist** ([08](08-erkennung-und-chippruefung.md#auslösen)), damit die Katze ganz drin ist. Eine Lichtschranke nur für den Schwanz ist nicht mehr nötig.

## Elektronik auf dem Dach (Rev. 12)

Schaltung und Bedienung stehen in [10](10-schaltung.md), alle Kaufteile in [`hardware/stueckliste.md`](../hardware/stueckliste.md). Im CAD-Modell sind die Gehäuse Druckteile, die Elektronik steht als Platzhalter in der Gruppe `Elektronik`.

```
 Ansicht von vorn (von der Tür her) auf das Gehäuse am Heck, seit Rev. 27 (links im Bild die linke Seite der Falle)

      ┌──────────── Elektronikgehäuse 250 breit, 90 tief, 130 hoch ───────────┐ 444
      │  Elektronikfach: HAT, Pi, Lochraster,     ║  Akkufach: NP-F-Akku      │
      │  Lesemodul. Deckel: Taster, Schalter      ║  Klappe, Scharnier vorn   │
  ┌───┴──┬─────────────────────────────────────────────────────────────┬──┴───┐ 310
  │ Fuß  │ Arm   ┌Kamerahaube┐  ┌Magnet┐                          Arm  │ Fuß  │  55 mm Luft
  ├──────┤                                                              ├──────┤ 269
  │Leiste├━━━━━━━┷━━━━━━━━━━━┷━━┷━━━━━━┷━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┤Leiste│ Dach 255
   Oberholm                                                              Oberholm
```

- **Wo (Rev. 27):** hinten auf dem Dach, direkt vor dem Heckbrett (667 bis 757 mm hinter der Spulenebene, x = 660 bis 750 mm). Von hinten ist das Gehäuse nicht zu sehen (Oberkante 444 mm, Heckbrett 486 mm), nichts ragt über die Falle, die hintere Tür bleibt frei. Bis Rev. 26 stand es vorn, 20 mm hinter dem oberen Schenkel der Eingangsspule ([Am Heck](#am-heck-weit-weg-von-der-spule-rev-27)).
- **Lüftung:** Kein Teil liegt auf einem Lüftungsloch. Das Gehäuse steht auf zwei Füßen, 55 mm über dem Dach. Unter ihm liegen 4 Dachlöcher (letzte Lochspalte) mit freier Luft darüber, das Gehäuse beschattet sie nur. Unter Kamerahaube und Magnethalter entfallen seit Rev. 27 drei Dachlöcher (x = 700 mm, y = 0, 40 und 80 mm), sie wären dort zugedeckt. Im Dach sind es damit 95 Löcher, 8 mm Luft zum nächsten (Rev. 18 bis 26: 96, damals fehlten zwei vorn rechts unter der Kamerahaube).
- **Füße (Rev. 23 L-förmig, Rev. 26 auf den Dachleisten):** Seit die Falle breiter ist, liegen die Oberholme neben dem 250 mm breiten Gehäuse (138 bis 200 mm neben der Mitte). Jeder Fuß steht auf der hinteren Dachleiste (154 bis 199 mm neben der Mitte, 20 bis 70 mm vor dem Heckbrett, vor der hinteren Ablauflücke) und greift mit einem Arm 25 × 15 mm unter den Gehäuseboden. Der Arm schwebt 40 mm über den Dachlöchern. 50 × 99 × 41 mm, auf der Seite liegend drucken.
- **Befestigung:** Die Füße sind mit Spax 4 × 45 durch die Dachleiste in die Oberholme geschraubt, statt deren vorderster Schraube 4 × 35 (siehe [Verschraubung](#verschraubung)). Durchs Dach geht keine Schraube. Das Gehäuse sitzt mit 4 × M4 in Gewindeeinsätzen auf den Armen der Füße und ist von innen mit 2 × Spax 4 × 16 ins Heckbrett geschraubt, die Spitze bleibt 6 mm vor der Außenseite, an der die hintere Tür läuft. Alle Schrauben sind nur bei offenem Gehäuse erreichbar. **Die Falle nicht am Gehäuse tragen.**
- **Akkufach** (von der Tür aus rechts): Der NP-F-Akku steckt senkrecht auf der Akkuplatte an der Trennwand, Platz bis NP-F970 (51 mm dick), darüber 44 mm zum Greifen. Klappe mit Scharnier am Heckbrett (Edelstahlstift Ø 3): Geöffnet lehnt sie am Heckbrett, ein Neodym-Magnet 6 × 3 hält sie zu. Akku und Bedienung also von hinten. Regenschürze an der Stirnseite, Ablauf Ø 5 im Boden. Die Akkuleitung geht durch die Trennwand ins Elektronikfach.
- **Elektronikfach** (von der Tür aus links): HAT und Pi nebeneinander auf 8-mm-Bolzen, darüber die Lochrasterplatine mit ESP32-Board, Wandler und Funkempfänger. LTE-Flachantenne innen an der Rückwand, die 433-MHz-Drahtantenne senkrecht innen an der Wand. Deckel mit 4 × M3 in Gewindeeinsätzen und Dichtband, darauf **Taster mit Leuchtring** und **Kippschalter AUTO/FUNK**, dazu der Aufkleber mit den Bedienschritten.
- **Kabel (Rev. 27):** Verschraubungen M12 im Gehäuseboden (Hubmagnet, Eingangsspule, rechter Kabelkanal) und in der linken Stirnseite (linker Kabelkanal), ein Druckausgleichselement M12. Selbstklebende Kabelkanäle außen an den Oberholmen von der Türschranke T (15 mm hinter dem Stirnbrett) bis zum Gehäuse, von dort senkrecht neben den Lüftungslöchern zu den Röhrchen. Links und rechts nur über das Gehäuse verbinden, keine Leiterschleife um den Kasten ([10](10-schaltung.md#aufbau)).
- **Kamera** (Rev. 18): Arducam B0423 mit dem Sensor IMX462 ([10](10-schaltung.md#kamera-und-ir-strahler)), Platine 38 × 38 mm, Objektiv M12. Die Kamerahaube sitzt unter dem Gehäuse neben dem Magnethalter (von der Tür aus links) und reicht bis 72 mm vor das Heckbrett (71 × 70 × 53 mm). Kamera und zwei IR-Strahler (je eine kleine Platine mit zwei 5-mm-LEDs, 940 nm) sind seit Rev. 27 45° zur Tür hin geneigt und blicken durch das Dach. Ihre Fächer sind bis aufs Dach getrennt (Moosgummi), sonst spiegeln sich die IR-LEDs im Polycarbonat. Die Kamera sitzt **hochkant**, die lange Bildseite längs der Falle. Laut Bericht (Rev. 27) sieht sie von 5° bis 78° gegen die Senkrechte: den Boden von ca. 6 cm vor dem Heckbrett bis zum Stirnbrett, den Kopf einer Katze am Napf bei 10° (fast senkrecht von oben) und Lichtschranke A bei 73°, flach, aber quer über die ganze Breite. Die Katze läuft jetzt auf die Kamera zu (bis Rev. 26 sah sie sie von hinten). Gerechnet ist mit 80° × 45° (Arducam-Doku), die Produktseite nennt 90° × 74°. Sie filmt nur ins Innere.
- **Kamera einbauen:** Die Platine sitzt mit M2-Schrauben auf 3-mm-Hülsen an der geneigten Halteplatte. Ihr Stecker zeigt zum 2-mm-Spalt an der Fachwand, dort läuft das Flachbandkabel nach oben und durch den Schlitz (24 × 3 mm) in Kopfplatte und Gehäuseboden zum Pi. Platine, Filterblock und Objektiv sind im Modell Platzhalter (`kam_pl`, `kam_pd`, `kam_fb`, `kam_fh`, `kam_ob`, `kam_oh`): **erst messen, dann die Haube drucken.**
- **Lesemodul (Rev. 23, Rev. 27):** im Elektronikfach auf 18-mm-Bolzen (Platzhalter 36 × 36 × 12 mm, Typ noch offen; mit der Steuerplatine aus [15](15-steuerplatine.md) sitzt der Leser auf der Platine). Die Zuleitung der Eingangsspule verlässt die Spulennut oben 4 mm links der Mitte, wo zwischen den oberen Abdeckleisten eine Lücke bleibt. Seit Rev. 27 läuft sie im Kanal der Riegelführung nach unten, im GFK-Rohr über das Dach nach hinten, im Stutzen des Magnethalters nach oben und durch eine Kabelverschraubung M12 in den Gehäuseboden: ca. 85 cm, verdrillt, nirgends frei. Bis Rev. 26 ging sie direkt durch die Vorderwand des Gehäuses.
- **Türschranke T** (Entscheidung 05.11.2026, [10](10-schaltung.md#lichtschranken)): 25 mm hinter dem Stirnbrett, also 48 mm hinter der geschlossenen Tür, 80 mm hoch, Bohrungen Ø 8,5 in beiden Seitenwänden wie bei A und B. Solange sie belegt ist, fällt die Tür nicht. Sie bleibt als einziges elektrisches Teil nah an der Spule: nur kleine Bauteile, Leitungen verdrillt, gepulst nur, während der Leser nicht sendet. Den Schwanz am Boden schützt weiter der 25-mm-Spalt, die Türschranke schützt eine Katze, die erst halb drin ist, eine zweite Katze in der Tür und die Hände beim Aufstellen.
- **Lichtschranke A** (Entscheidung 05.11.2026, [10](10-schaltung.md#kamera-und-ir-strahler)): 175 mm hinter dem Stirnbrett, startet eine Videoaufnahme. So sieht man, welches Tier hereinkommt und ob ein anderes Tier die Falle ausgelöst hat. Die Kamera sieht diese Stelle (Bericht ab Rev. 13).
- **Drucken:** PETG, in der Sonne besser ASA, helle Farbe; die Kamerahaube schwarz. Das Gehäuse auf dem Boden stehend drucken, Deckel und Klappe flach. Das größte Teil ist 250 mm breit und passt auf den A1. **Erst drucken, wenn Akkuplatte, Board, Taster, Schalter und Kamera da sind**: Ihre Maße im Modell sind Platzhalter.
- **Noch offen:** Maße der Kaufteile messen und eintragen. Lage des Reedkontakts für den Türkontakt.

### Am Heck, weit weg von der Spule (Rev. 27)

**Vorgabe des Entwicklers (04.12.2026):** „Der Elektronikkasten ist noch viel zu nah an der Spule. Ich brauche genug Abstand zwischen der Spule und elektrischen/magnetischen Bauteilen.“ Bis Rev. 26 stand das Gehäuse direkt hinter dem Stirnbrett, 20 mm hinter dem oberen Schenkel der Eingangsspule, der Hubmagnet lag 78 mm unter ihm und sein Stahlstift ging durch die Spulenöffnung. Für den Riegel hat der Entwickler die Schubstange aus GFK gewählt ([Auslösemechanik](#auslösemechanik-riegel-am-hubmagneten)).

| Teil | Abstand zur Spulenebene | Feld dort, Anteil am Feld in der Spulenmitte |
|---|---|---|
| Elektronikgehäuse, Vorderwand | 667 mm | höchstens 2,3 % |
| NP-F-Akku | 693 mm | 1,8 % |
| Hubmagnet | 719 mm | 1,8 % |
| bis Rev. 26: Gehäuse | 20 mm | über 100 % |

Gerechnet nach Biot-Savart wie in `sim/` (Rechteck durch die Mitte der Wicklung, ohne Metall, im Skript `spulenfeld()`), im Bericht mit der Grenze 5 %. Die Verstimmung durch Metall fällt etwa mit dem Quadrat dieses Anteils. Zum Vergleich: Neben der Spulenhalterung galten 30 cm mit ca. 4 % als gut (`sim/boxabstand.py`). Weiter weg geht es nicht, das Gehäuse steht am Heckbrett.

- **Gedreht:** Gehäuse, Füße, Kamerahaube, Lesemodul und Magnethalter sind um die Mitte der Falle gedreht (im Skript `Gedreht`, `am_heck()`), Maße und Teile bleiben gleich. Bedienung, Akkuklappe und Aufkleber sind jetzt hinten.
- **Vorn** sitzen nur noch die Riegelführung aus PETG, die Spitze der GFK-Stange, die Rohre und die Türschranke T. Kein Metall außer den Edelstahlschrauben.
- **Zuleitung der Spule** ca. 85 cm statt einige Zentimeter, verdrillt im GFK-Rohr. Sie bringt Kapazität in den Schwingkreis: im fertigen Aufbau abgleichen ([06](06-testplan.md), Schritt 23). Liest die Spule eingebaut schlechter als auf dem Tisch, liegt das eher an der Zuleitung als am Gehäuse.
- **Dach:** Unter Kamerahaube und Magnethalter fehlen jetzt drei Löcher hinten statt zwei vorn rechts. Das Dach im Warenkorb mit der neuen Zeichnung bestellen ([Bestellung](#bestellung-polycarbonat)).
- **Plattentausch:** Vor dem Heckbrett müssen jetzt Gehäuse und Magnethalter herunter, sie sind ins Heckbrett geschraubt und stehen auf den hinteren Dachleisten ([Montage](#montage)). Dafür die Zuleitung im Gehäuse lösbar anschließen oder mit Reserve verlegen.
- **Nicht geprüft:** In Fusion ist Rev. 27 noch nicht gelaufen, nur gegen die Nachbildung (`pruefen.py`).

## Abdeckungen der Lichtschranken (Rev. 15)

Sechs Abdeckungen, für Sender und Empfänger der Lichtschranken T, A und B auf beiden Seiten. Sie halten die Bauteile vor den Bohrungen, schirmen Streulicht ab und schützen Bauteile und Kabel vor Regen und Tieren. Ohne Schrauben, ohne neue Löcher, kein Lüftungsloch wird zugedeckt.

```
 Seitenwand von außen (Lichtschranke B)            Schnitt durch die Abdeckung

        Oberholm                                      Seitenwand
 ━━━━━━━━━━━━━━━━━━━━━━━━━━━                            ┃│
   ○      ║║        ○  ← Lüftungslöcher                  ┃│┌───────────────┐
          ║║ Strebe mit Kabelnut                         ┃│├ Kabel ────────┤
          ║╚══════┐                                Bohrung ════ Lichtkanal ▐LED▌ Raum
          ║  Steg │ ◉ Röhrchen vor der Bohrung           ┃│└───────────────┘
          ║═══════┘                                     ┃│
   ○      ║         ○                                   ┃│
 ━━━━━━━━━━━━━━━━━━━━━━━━━━━ Boden
```

- **Jede Abdeckung ist zugleich das Röhrchen:** Ein Lichtkanal Ø 5 mm führt von der Bohrung in der Seitenwand nach außen, an seinem Ende sitzt die IR-LED bzw. der Fototransistor (5 mm) in einer Fassung, 21 mm hinter der Wand. Aus schwarzem PETG gedruckt schirmt die Abdeckung Streulicht ab ([10](10-schaltung.md#lichtschranken)). Eine M8-Fassung in der Bohrung braucht es nicht.
- **Halt:** Eine Strebe reicht vom Boden bis zum Oberholm. Mit Moosgummi an den Enden ist die Abdeckung dazwischen eingeklemmt. Die Streben stehen zwischen den Lochspalten: bei T und A direkt an der Lichtschranke, bei B 25 mm davor (625 mm), weil B genau in einer Lochspalte liegt. Ein Steg verbindet dort Strebe und Röhrchen.
- **Kabel:** von der Fassung über dem Lichtkanal zurück zur Wand, in der Nut der Strebe nach oben und oben heraus zum Kabelkanal. Die Nut nach dem Verlegen mit schwarzem Heißkleber schließen, damit kein Licht von hinten an den Fototransistor kommt.
- **Überstand:** Seit Rev. 23 steht das Holz 31 mm über die Seitenwände, die Abdeckungen ragen nur noch 6 mm darüber hinaus (vorher 24 mm). Die Streben sind entsprechend länger (bis zur Außenkante).
- **Drucken:** schwarzes PETG, liegend auf der Wandseite. Dann steht der Lichtkanal senkrecht und wird rund. Das größte Maß ist 229 mm.

## Zuschnittliste (Standardparameter)

Die Maße folgen den Parametern im Fusion-Skript. Ändert sich etwas, steht die neue Liste im Validierungsbericht (Körper mit Abmessungen).

**Polycarbonat bestellen:** Zeichnungen mit allen Bohrungen in [`cad/Kastenfalle/zuschnitt/Zuschnitt_Polycarbonat.pdf`](../cad/Kastenfalle/zuschnitt/Zuschnitt_Polycarbonat.pdf), dazu je Teil eine DXF. Zusammen 5 Platten, 0,73 m², 157 Bohrungen (seit Rev. 26 ohne die 12 Schraublöcher im Dach, seit Rev. 27 ein Dachloch weniger). Das Riegelloch der vorderen Tür nicht mitbestellen, es wird beim Einbau gebohrt (Montage, Schritt 9).

**Spanplatte:** Zeichnungen mit Ausschnitten, Nuten und Sacklöchern in [`cad/Kastenfalle/zuschnitt/Zuschnitt_Spanplatte.pdf`](../cad/Kastenfalle/zuschnitt/Zuschnitt_Spanplatte.pdf). Alle Seitenwandnuten liegen 30 bis 36 mm von der Außenkante, das ist eine Anschlageinstellung für alle Teile. Die Spulennut im Stirnbrett liegt 18 bis 24 mm von der Außenkante (zweite Anschlageinstellung), die Quernut im Boden 27 bis 33 mm hinter seiner Vorderkante. Der Boden ist mit vier Spax von unten mit Stirn- und Heckbrett verschraubt (siehe [Verschraubung](#verschraubung)). Der Boden ist ab Rev. 23 im Maßstab 1:5 gezeichnet, das Blatt „Boden, Unterseite“ entfällt.

| Teil | Stück | Maß in mm | Material | Bearbeitung |
|---|---|---|---|---|
| Boden | 1 | 824 × 400 | Spanplatte 19 | ragt vorn und hinten je 18 mm über Stirn- bzw. Heckbrett (37 mm vor deren Innenseite), Führungen und Türen stehen darauf, flach durch die Türebenen. Kanten runden. Oben 2 Nuten längs, durchgehend, und die Quernut 6 × 11 für die Eingangsspule unter dem Stirnbrett (gestoppt, 364 lang). 4 Löcher Ø 4,5 für die Schrauben in Stirn- und Heckbrett, unten angesenkt |
| Stirnbrett | 1 | 486 hoch × 400 | Spanplatte 19 | Ausschnitt 190 × 220 unten mittig, Riegelbohrung Ø 5,5 durch, mittig in 267,5 mm Höhe. Hinten 2 Nuten senkrecht bis 239 mm Höhe, 1 Nut waagerecht für das Dach (250–256 mm hoch, 339 mm lang, mittig), Spulennut 6 × 8 als U: senkrecht von der Unterkante bis 356,5 mm, 176–182 mm neben der Mitte, oben quer von 350,5 bis 356,5 mm. Unten 2 Vorbohrungen Ø 2,5 in der Kante (beim Zusammenbau) |
| Heckbrett | 1 | 486 hoch × 400 | Spanplatte 19 | wie das Stirnbrett: Ausschnitt 190 × 220 unten mittig, innen 2 Nuten senkrecht bis 239 mm Höhe und 1 Nut für das Dach. Statt der Riegelbohrung 4 Sacklöcher Ø 5,5 × 8 für die Steckbolzen (Bohrplan). Unten 2 Vorbohrungen Ø 2,5 in der Kante (beim Zusammenbau) |
| Oberholm | 2 | 750 × 62 | Spanplatte 19 | unten 1 Nut längs, durchgehend |
| Dachleiste | 4 | 352,5 × 47 | Spanplatte 19 | unten Falz 16,5 × 6 an der Innenkante, durchgehend; 3 Löcher Ø 4,5, oben angesenkt ([Dach in der Nut](#dach-in-der-nut-rev-26)) |
| Seitenwand | 2 | 763 × 244 | Polycarbonat 4 | je 28 Lüftungslöcher Ø 10 (2 Reihen), Lichtschranken T, A und B je Ø 9, keine Schraublöcher |
| Dach | 1 | 763 × 336 | Polycarbonat 4 | 95 Lüftungslöcher Ø 10 (7 Reihen, Raster 50 × 40, hinten unter Kamerahaube und Magnethalter 3 ausgelassen, Rev. 27), keine Schraublöcher (seit Rev. 26). Lochbild nicht symmetrisch, Einbaulage beachten |
| Tür vorn | 1 | 214 breit × 236 hoch | Polycarbonat 4 | Loch Ø 6 mittig, 37,5 mm über der Unterkante (beim Einbau bohren). Unterkante und untere Ecken runden |
| Tür hinten | 1 | 214 breit × 236 hoch | Polycarbonat 4 | ohne Loch. Unterkante und untere Ecken runden |
| Dämpfer | 4 | 5 × 15 × 2 | Moosgummi, selbstklebend | auf den Anschlag jeder Führung ([Dämpfer](#dämpfer-und-haltbarkeit-der-tür-rev-25)) |
| Führungsschiene | 4 + 4 | 250 bzw. 236 × 71 × 12 | PETG-Druck | vorn und hinten je Seite 2 Abschnitte, hinten zusätzlich 2 Löcher Ø 5,5 für die Steckbolzen, Schlitz 5 × 14 mm, im unteren Abschnitt endet der Schlitz 25 mm über dem Boden (Anschlag). Schraublöcher Ø 4,5 (Bohrplan) |
| Riegelführung | 1 | 42 × 52 × 106 | PETG-Druck | vorn am Stirnbrett (Rev. 27): Stangenführung Ø 5,2, 2 Rohrsockel Ø 8,4 × 12, Kanal für die Zuleitung, 4 Schraublöcher Ø 4,5, die unteren mit Senkung Ø 10 |
| Magnethalter | 1 | 87 × 44 × 28 | PETG-Druck | hinten am Heckbrett (Rev. 27): Stutzen mit 2 Rohrsockeln, Austritt der Zuleitung nach oben, 2 Schraublöcher Ø 4,5 mit seitlicher Aussparung |
| Riegelstange | 1 | Ø 5 × ca. 756 | GFK-Vollstab | Spitze leicht gerundet, hinten in die Kupplung (Gewindehülse) am Magnetanker, Länge dort einstellen |
| Rohr | 2 | 8 × 6 × 643 | GFK-Rohr | eins für die Riegelstange, eins für die Zuleitung der Eingangsspule, Enden entgraten |
| Steckbolzen | 2 | Ø 5, ca. 20 mm Schaft + Kopf/Ring | Stahl | z. B. Steckbolzen mit Ring oder 5-mm-Stahlstift mit umgebogenem Griff, an einer Schnur sichern |
| Elektronikgehäuse | 1 | 90 × 250 × 136 | ASA oder PETG, hell | Akkufach und Elektronikfach, 4 Schraubdome für Einsätze M3, Gelenkaugen, Löcher für Verschraubungen ([Elektronik](#elektronik-auf-dem-dach-rev-12)) |
| Deckel Elektronikfach | 1 | 90 × 164,5 × 4 | ASA oder PETG | Taster Ø 16, Kippschalter Ø 6,5, 4 × Ø 3,4 |
| Klappe Akkufach | 1 | 96 × 87,5 × 16 | ASA oder PETG | Gelenkauge, Regenschürze, Magnettasche |
| Fuß Elektronikgehäuse | 2 | 50 × 99 × 41, L-förmig | ASA oder PETG | steht auf der hinteren Dachleiste, Senkung für Spax 4 × 45, Arm unter dem Gehäuse mit 2 Einsätzen M4 |
| Kamerahaube | 1 | 71 × 70 × 53 | PETG schwarz | Kamerafach für die Arducam B0423 mit Kabelspalt, 2 IR-Fächer, geneigte Halteplatten, Kabelschlitz 24 × 3, 2 Einsätze M3 |
| Scharnierstift | 1 | Ø 3 × 81 | Edelstahl | Stab ablängen, entgraten |
| Abdeckung Lichtschranke T und A | 4 | 24 × 229 × 36,5 | PETG schwarz | Röhrchen mit Lichtkanal Ø 5 und Fassung für das 5-mm-Bauteil, Strebe mit Kabelnut ([Abdeckungen](#abdeckungen-der-lichtschranken-rev-15)) |
| Abdeckung Lichtschranke B | 2 | 42 × 229 × 36,5 | PETG schwarz | wie T und A, Strebe 25 mm davor mit Steg |
| Abdeckleisten Spulennut, Stirnbrett | 4 + 2 | 177,6 × 5,4 × 5,5 (senkrecht), 173,3 und 165,3 × 5,4 × 5,5 (oben) | PETG oder ASA, dunkel | in Silikon bündig in die Spulennut, am liegenden Stirnbrett. Oben bleibt 4 mm links der Mitte eine Lücke von 12 mm für die Zuleitung ([Eingangsspule](#eingangsspule-im-stirnbrett-rev-23)) |
| Abdeckleiste Quernut, Boden | 1 | 189,4 × 5,4 × 7,5 | PETG oder ASA, dunkel | in Silikon bündig in die Quernut in der Türöffnung, die Katze läuft darüber |
| Eingangsspule | 1 | innen frei 355 × 360, Wicklung 2 dick | Kaufteil | vorhanden (gekaufte Rahmenantenne). Breite der Wicklung, Lage und Länge der Zuleitung noch messen |

Alle Nuten für das Polycarbonat: 6 mm breit, 8 mm tief, Außenkante der Nut 30 mm von der Außenkante des Holzteils (Seitenwände und Dach mit 1 mm Spiel je Seite und Dichtband). Für die Längsseiten des Daches bildet der Falz 16,5 × 6 in den Dachleisten mit dem Oberholm die Nut. Spulennut und Quernut: 6 mm breit, 8 bzw. 11 mm tief.

**Außenmaße** des Kastens ca. 824 × 400 × 505 mm (Führung und Magnet liegen innerhalb, bis Rev. 22 283 mm breit). Die Abdeckungen der Lichtschranken stehen seitlich je ca. 6 mm über das Holz, die Kabelkanäle ca. 12 mm. Das Elektronikgehäuse liegt innerhalb dieser Maße. **Gewicht** grob geschätzt ca. 15 kg, davon ca. 9,8 kg Spanplatte, 3,5 kg Polycarbonat und 1,8 kg gedruckte Führungen (aus den Flächen hochgerechnet, der Validierungsbericht in Fusion nennt den genauen Wert). Dazu kommt die Elektronik mit Gehäuse und Akku, geschätzt 1–1,5 kg. Mit 16-mm-Platte wird sie leichter, dann werden aber die Nutwangen dünner.

## Bestellung Polycarbonat

**Stand 04.11.2026: im Warenkorb von kunststoffplattenonline.de, noch nicht bestellt.** Produkt: „Polycarbonat Platte transparent 4 mm“. Zusammen 144,01 € inkl. MwSt. und 9,91 € Versand. Damit stehen 4 mm Plattendicke und Ø 10 für die Lüftung fest, sobald bestellt ist.

**Ab Rev. 23 (02.12.2026) muss im Warenkorb nur das Dach geändert werden:** 763 × **336** statt 263 mm, 96 Lüftungslöcher in 7 statt 5 Reihen, **seit Rev. 26 (03.12.2026) ohne die 12 Schraublöcher Ø 7** (das Dach steckt in einer Nut), **seit Rev. 27 (04.12.2026) mit 95 Löchern:** Die drei fehlenden liegen hinten unter Kamerahaube und Magnethalter, bis Rev. 26 fehlten zwei vorn rechts. Seitenwände und Türen bleiben gleich. Maße aus der neuen [Zeichnung](../cad/Kastenfalle/zuschnitt/Zuschnitt_Polycarbonat.pdf) übernehmen, die Tabellen unten zeigen noch den Stand vom 04.11.2026 (Dach mit 70 Löchern, Seitenwände mit 2 statt 3 Lichtschranken).

| Teil | Stück | Maß in mm | Kante | Preis je Stück |
|---|---|---|---|---|
| Seitenwand | 2 | 763 × 244 | gefräst | 37,73 € |
| Dach | 1 | 763 × 263 (ab Rev. 23: 763 × 336) | gefräst | 50,84 € (wird teurer) |
| Tür | 2 | 214 × 236 | gesägt | 3,90 € |

Der Shop misst von der linken Kante und von der Unterkante der Platte bis zur Lochmitte. Er nimmt Lage und Durchmesser nur in 0,1 cm an, also in ganzen Millimetern. Maße in mm, die Breite von 763 liegt waagerecht:

| Teil | Löcher | Ø | von links | von unten |
|---|---|---|---|---|
| Seitenwand | 28 Lüftung | 10 | 57, 107, 157, 207, 257, 307, 357, 406, 456, 506, 556, 606, 656, 706 | 37 und 224 |
| Seitenwand | 2 Lichtschranken A und B | 9 | 182 und 657 | 107 |
| Dach | 70 Lüftung | 10 | wie Seitenwand | 52, 92, 132, 171, 211 |
| Dach | ~~12 Schrauben~~ (entfallen seit Rev. 26) | 7 | 37, 175, 313, 450, 588, 726 | 21 und 242 |

**Abweichungen vom CAD-Modell:**

- Das Modell legt die Löcher auf x,5 mm, die Bestellung liegt bis zu 0,5 mm daneben. Die Spalten sind symmetrisch zur Plattenmitte gerundet, in der Mitte beträgt ihr Abstand deshalb 49 statt 50 mm. Die Lüftung braucht diese Genauigkeit nicht.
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
| **Öffnung 190 × 220 mm** statt voller Querschnitt | Neben der Öffnung brauchen Türüberdeckung, Führung und Schrauben je ca. 30 mm. Seit Rev. 23 ist die Falle breiter, die Öffnung blieb gleich (die Schrauben der Führungsschienen liegen jetzt bei ±151 mm auf dem Oberholm). | breitere Öffnung möglich, dann Tür und Führungen anpassen; die Spule umschließt sie bis 355 mm |
| **Spanplatte 19 mm** | Bei 8 mm tiefen Nuten bleiben 11 mm Holz unter der Nut | 16 mm, leichter, dann Nuten höchstens 6–7 mm tief |
| **Nuten 6 × 8 mm** (je Seite 1 mm Spiel, Vorgabe 02.12.2026), 30 mm Holz außen (darin die Spulennut, außen 18 mm Holz) | Tiefe aus dem Möbelbau für 19-mm-Spanplatte, genug Überstand als Stoßschutz. Die Breite gibt der Wand Spiel, das Dichtband schließt den Spalt | Parameter `nut_t`, `nut_spiel`, `nut_luft`, `es_rand` |
| **Seitenwände ohne Schrauben** | In der Nut gefangen, Bohrungen am Rand würden ausreißen | Wenn doch verschraubt werden soll: Platte in einen Falz legen und mit einer aufgeschraubten Holzleiste halten (wie eine Glasleiste am Fenster). Dann gehen die Schrauben durch die Leiste, nicht durch das Polycarbonat |
| **Lüftungslöcher Ø 10 mm** (Vorgabe: höchstens 30) | Bei ca. 10 mm passt keine Pfote durch. Zwischen etwa 15 und 30 mm kann eine Jungtierpfote durchrutschen und beim Zurückziehen hängen bleiben. Lieber mehr kleine Löcher. | Parameter `lueft_d`, Abstand `lueft_raster`, `lueft_raster_quer` |
| Riegelstange **Ø 5 mm** (GFK), Sperrspalt **2,5 mm** | | Parameter `stift_d`, `sperr_spalt` |

## Tierschutz und Bau

- **Lüftung:** 151 Löcher Ø 10 mm, nur im Polycarbonat: je Seitenwand eine Reihe unten und eine knapp unter den Oberholmen, im Dach sieben Reihen zwischen den Holmen, ohne die drei unter Kamerahaube und Magnethalter. Zusammen ca. 119 cm² offen. Warme Luft zieht durchs Dach ab, frische kommt unten durch die Seiten nach. Das Heckbrett bleibt ohne Lüftungslöcher, Bohrungen in Spanplatte nehmen Nässe auf.
- **Sonne:** Mit durchsichtigem Dach heizt sich der Kasten in der Sonne schnell auf. Die Falle immer in den Schatten stellen und abdecken, das beruhigt die Katze auch. Die Abdeckung locker auflegen, sie darf die Dachlöcher nicht dicht verschließen.
- **UV-geschütztes Polycarbonat** bestellen (UV-Schutzschicht nach außen). Ohne Schutz vergilbt es im Freien und wird spröde.
- **Schwanz:** Ein ausgestreckter Schwanz kann bis unter die Tür reichen. Maßnahmen und Rechnung im Abschnitt [Schwanzschutz](#schwanzschutz-nachrechnung).
- **Kanten:** Alle Polycarbonatkanten entgraten, die Türunterkante runden.
- **Wände und Dach mit Spiel (Rev. 24, Rev. 26):** Seitenwände und Dach sitzen nicht fest, sie geben beim Anspringen nach und federn zurück. Der Spalt in der Nut ist mit weichem Dichtband gefüllt, damit sich keine Kralle darin verklemmt ([Seitenwände mit Spiel](#seitenwände-mit-spiel-rev-24), [Dach in der Nut](#dach-in-der-nut-rev-26)).
- **Schrauben:** nur von außen setzen, sie dürfen nirgends in den Innenraum oder in den Türschlitz ragen. Senkköpfe im Bereich der Tür bündig versenken.
- **Polycarbonat dehnt sich** bei Wärme (ca. 2 mm auf 765 mm bei 40 K). Dafür bleibt in allen Nuten Luft am Nutgrund, seit Rev. 26 auch beim Dach (vorher Löcher Ø 7 mit Karosseriescheiben).
- **Lichtschranken:** Die Abdeckungen stehen außen etwa 6 mm über das Holz (Rev. 23, vorher 24 mm).
- **Eingangsspule (Rev. 23):** Die Wicklung liegt ganz im Holz, unter bündigen Abdeckleisten in Silikon. Innen bleibt alles glatt, keine Kante, kein Kabel erreichbar, auch nicht für Marder und andere Tiere draußen. Die Bodenleiste in der Türöffnung liegt bündig, 25 mm unter der geschlossenen Tür; sie ist keine Schwelle und ändert am [Schwanzschutz](#schwanzschutz-nachrechnung) nichts.
- **Lüftungslöcher** kommen gebohrt vom Zuschnitt. Beide Seiten entgraten, damit sich keine Kralle an einem Grat verfängt. Selbst bohren nur mit einem scharfen Bohrer (Kunststoff- oder Stufenbohrer), langsam, Platte unterlegen.
- **Nässe und Urin:** Spanplatte quillt. Beschichtete (melaminharzbeschichtete) Platte verwenden oder alles lackieren, die Schnittkanten besonders gut versiegeln. Auf den Boden eine herausnehmbare Unterlage legen. Langfristig wäre Siebdruckplatte robuster.
- **Tür auf Maß bohren:** Die Riegelbohrung im Stirnbrett und das Riegelloch in der Tür erst nach dem Einbau bohren, von hinten **durch die Stangenführung der Riegelführung**. Die Tür dafür in der gespannten Stellung unterlegen (Unterkante 230 mm über dem Boden). So fluchten alle drei Bohrungen.

## Chip-Leser in dieser Falle

**02.12.2026, Entscheidung des Entwicklers: nur eine Spule direkt am Eingang.** Er hat eine gekaufte Rahmenantenne, innen frei 35,5 × 36 cm und 2 mm dick, der Reader liest damit. Nach seinen Tests ist sie am Eingang viel besser als alle anderen Antennen. Die Katze läuft beim Hereinkommen durch die Spule hindurch, deshalb ist die Reichweite zweitrangig: Ob der Chip 10 oder 15 cm vor der Falle gelesen wird, ist egal. Die Spule soll im Gerüst versteckt und vor Wasser und anderen äußeren Einflüssen geschützt sein, dafür wird die Falle breiter, die Länge bleibt.

### Eingangsspule im Stirnbrett (Rev. 23)

```
 Stirnbrett von innen (Fallenraum), Höhen ab Bodenoberseite

   ┌──────────────────────────────── 400 ────────────────────────────────┐ 486
   │                                                                      │
   │   ╔═══════════════ Spulennut oben ═══════╗ ╔══════════════════════╗   │ 356,5
   │   ║                      Lücke Zuleitung ▲ ▲  Riegelführung        ║   │ 350,5
   │   ║                                         liegt hier an          ║   │
   │   ║ ┌┐ ═════════════════ Dachnut ═════════════════════════════ ┌┐ ║   │ 250
   │   ║ ││                                                          ││ ║   │
   │   ║ ││ Seitenwandnut  ┌──────── Türöffnung ────────┐           ││ ║   │
   │   ║ ││                │         190 × 220          │           ││ ║   │
   │   ║ ││                │                            │           ││ ║   │
   └───╫─┴┴────────────────┘  Bodenleiste (bündig)      └───────────┴┴─╫───┘ 0
   ════╩═════════════ Quernut im Boden, unter dem Stirnbrett ═══════════╩════ −11
       176–182 neben der Mitte                                 Spulennut seitlich
```

- **Spule:** innen frei 355 mm quer und 360 mm hoch (angenommen: die 35,5-cm-Seite liegt quer, so wird die Falle am schmalsten), Wicklung 2 mm dick (gemessen) und 3 mm breit (Platzhalter `es_band`, messen). Die Spulenebene liegt 11 mm hinter der Vorderseite des Stirnbretts. Die Öffnung reicht von 8 mm unter der Bodenoberseite bis 352 mm Höhe und 177,5 mm nach jeder Seite: Sie umschließt die Türöffnung (190 × 220) seitlich mit je 82 mm und oben mit 132 mm. Die Katze kommt nur hindurch.
- **Spulennut im Stirnbrett** (Innenseite, Fräser 6 mm, 8 tief): zwei senkrechte Nuten 176 bis 182 mm neben der Mitte, von der Unterkante bis 356,5 mm Höhe, und oben eine quer von 350,5 bis 356,5 mm. Die Wicklung liegt am Nutgrund, je Seite 1,5 mm Luft. Stege: 6,5 mm zur Seitenwandnut, 6,5 mm zur Dachnut (deshalb ist das Dach jetzt 32 mm eingerückt), außen 18 mm Holz, vorn 11 mm. Alles in der Plattenfläche, nichts in einer Kante. Die oberen Ecken bleiben rund (Fräserradius), die Spule hat dort ohnehin einen Radius.
- **Quernut im Boden** für den unteren Schenkel: 6 breit, 11 tief (8 mm bleiben stehen), 27 bis 33 mm hinter der Vorderkante des Bodens, also unter dem Stirnbrett, 364 mm lang, beide Enden gestoppt. Das Stirnbrett steht davor auf 9 mm und dahinter auf 4 mm Holz. Sie kreuzt die Seitenwandnuten, dort taucht die Ecke der Seitenwand 1,5 mm über der Wicklung in die Quernut. Die unteren Ecken der Spule (Wicklung 180,5 mm neben der Mitte) liegen ganz in der Quernut, ihr Radius darf bis ca. 7 mm sein.
- **Abdeckleisten** (7 Stück, PETG oder ASA, dunkel, 0,6 mm schmaler als die Nut): im Stirnbrett je Seite zwei senkrechte (177,6 mm) und oben zwei quer (173,3 und 165,3 mm), im Boden eine in der Türöffnung (189,4 × 7,5 mm). In Silikon gesetzt und bündig, die Katze sieht und erreicht nichts. Oben bleibt 4 mm links der Mitte eine Lücke von 12 mm für die Zuleitung, seit Rev. 27 deckt sie die Wand der Riegelführung zu (bis Rev. 26 die Vorderwand des Gehäuses). Unter dem Stirnbrett braucht der Boden keine Leiste: Dort ist die Quernut ein geschlossener Kanal, nach dem Aufsetzen käme man auch nicht mehr hin. Wer keine Leisten drucken will, füllt die Nuten nur mit Silikon.
- **Zuleitung (Rev. 27):** aus der Lücke oben im Kanal der Riegelführung 76 mm nach unten, im GFK-Rohr über das Dach nach hinten, im Stutzen des Magnethalters nach oben und durch eine Kabelverschraubung M12 ins Elektronikgehäuse am Heck: ca. 85 cm bis zum Lesemodul ([Elektronik](#elektronik-auf-dem-dach-rev-12)). So weit reicht die Zuleitung der gekauften Spule kaum: am Ausgang der Spulennut auf verdrillte Litze 0,25–0,5 mm² löten wie für die Steuerplatine ([15](15-steuerplatine.md)), dann eingebaut abgleichen. Wo sie an der Spule abgeht, ist noch nicht bekannt: Sie läuft in der Nut neben der Wicklung bis zur Lücke.
- **Wasser und Tiere:** Die Wicklung liegt ringsum im Holz. Nuten vor dem Einlegen lackieren, Leisten in Silikon, die Fuge zwischen Stirnbrett und Boden vorn und hinten mit Silikon schließen. Die Bodenleiste in der Türöffnung ist die einzige Stelle, über die die Katze läuft: bündig, keine Schwelle, 25 mm unter der geschlossenen Tür. Am [Schwanzschutz](#schwanzschutz-nachrechnung) ändert sie nichts.
- **Einbau:** am liegenden Stirnbrett, das dann als erstes Brett auf den Boden kommt ([Montage](#montage)). Zum Plattentausch geht man von hinten, die Spule bleibt drin.
- **Metall in Spulennähe** (verstimmt und dämpft): vordere Bodenschrauben 8 mm neben der Wicklung, Schrauben der vorderen Führungsschienen 24 mm, die der Riegelführung 40 mm, alle besser in Edelstahl A2. Seit Rev. 27 stehen Hubmagnet, Gehäuse und Akku 667 bis 719 mm hinter der Spule (höchstens 2,3 % des Felds, [Am Heck](#am-heck-weit-weg-von-der-spule-rev-27)), Riegelstange und Rohre sind aus GFK. Bis Rev. 26 lag der Magnet 78 mm unter dem oberen Schenkel, der Akku 32 mm dahinter. Trotzdem **erst im fertigen Aufbau abgleichen und lesen** ([06](06-testplan.md), Schritt 23), die lange Zuleitung verstimmt mehr als das Gehäuse.
- **Nicht gleichzeitig mit dem Modem senden** ([10](10-schaltung.md)): Das Modem sitzt seit Rev. 27 ca. 67 cm hinter der Spule, Störungen kämen aber über die Zuleitung.
- **Erst messen, dann fräsen:** welche Seite 35,5 und welche 36 cm misst, Breite der Wicklung, Eckradius, Lage und Länge der Zuleitung. **Achtung (03.12.2026):** Für die Spulenhalterung (`cad/Spulenhalterung`, Rev. 5) wurde die Spule außen mit ca. 360 × 362 mm angesetzt (erst 360 × 350, in der Höhe ca. 12 mm zu knapp; Höhe geschätzt, nicht nachgemessen), Induktivität gemessen 570 µH. Dieses Modell rechnet mit innen 355 × 360, also außen ca. 361 × 366 mm. Stimmt 362 außen, sitzt die Wicklung oben ca. 4 mm tiefer als die obere Spulennut, dann `es_h` auf ca. 356 setzen. Vor dem Fräsen mit der echten Spule klären. Dann `es_b`, `es_h`, `es_band` (und bei Bedarf `es_nut_b`) im Skript eintragen und `pruefen.py` und `zuschnitt.py` laufen lassen. Alle Maße hängen an `es_*`, die Außenbreite folgt der Spule (`aussen_y = es_ny1 + es_rand`).

### Frühere Antennen (bis Rev. 22)

Bis Rev. 22 wählten `STUFE` und `BODENSPULE` im Skript zwischen Dachantenne 100 × 100 mm mit Antennenhaube, Bodenspule Ø 160 mm in der Unterseite des Bodens, Seitenantenne links mit Haube und Rahmenspule um den Kasten mit Spulenhaltern und Kufen. Ausgeblendet lag noch der Ring um den Napf darin. Vergleich und Simulation stehen in [08](08-erkennung-und-chippruefung.md). Seit der Entscheidung vom 02.12.2026 sind diese Varianten, ihre Hauben, Spulenhalter, Kufen und das Lesemodul-Gehäuse am linken Oberholm aus dem Modell entfernt. Der Stand bis Rev. 22 bleibt im Git-Verlauf.

## Offene Punkte

1. Annahmen oben bestätigen (Öffnung, Plattenstärke, Nutmaße, Lochgröße, Innenbreite 330 mm).
2. **Hubmagnet auswählen** (Spannung, Hub ≥ 7 mm, Kraftkennlinie), dann `mag_*` und `riegel_hub` im Skript anpassen und Magnethalter und Kupplung passend machen. Er liegt unter dem Gehäuse, eine eigene Haube braucht es wohl nicht.
3. **Wer löst aus?** Entschieden (05.11.2026, [10](10-schaltung.md)): Lichtschranke oder Funk, umschaltbar mit dem Kippschalter AUTO/FUNK, der ESP32 schaltet den Magneten. Ursprüngliche Frage: Funk, Lichtschranke oder der ESP32 des Chip-Lesers. Weil die Falle neu ist, kann der ESP32 den Magneten direkt schalten (MOSFET mit Freilaufdiode), ein Optokoppler wie bei der Vereinsfalle ist dann nicht nötig. Damit wäre auch „Lesen vor dem Auslösen“ möglich. Das entscheidet der Verein ([04](04-hardware-konzept.md)).
4. **Entnahme der Katze:** vorn oder hinten, siehe [Hintere Tür](#hintere-tür-und-herausholen-der-katze). Erledigt mit Rev. 10. Die Transportbox des Vereins an der Öffnung (190 × 220 mm) ausprobieren.
5. Griff zum Anheben der Tür. **Akku und Elektronik:** erledigt mit Rev. 12, Gehäuse auf dem Dach, seit Rev. 27 hinten, in die Oberholme geschraubt, kein Dachloch zugedeckt ([Elektronik auf dem Dach](#elektronik-auf-dem-dach-rev-12)). Offen sind noch die Maße der Kaufteile und die Abdeckungen der Lichtschranken.
6. **Funktionstest** nach dem Bau: Tür 20-mal auslösen, jedes Mal prüfen, ob der Stift über der Tür einrastet. Mit einem Gegenstand von innen gegen die Tür drücken und hebeln. Seitenwände von innen eindrücken: Sie sollen nachgeben und zurückfedern, nicht klappern, und am Nutrand darf kein offener Spalt entstehen.
7. **Schwanzschutz:** Spalt unter der Tür (25 mm) mit dem kleinsten Tier prüfen, das gefangen werden soll, und mit Schwanzattrappen nachstellen ([06](06-testplan.md), Schritt 12).
8. **Eingangsspule:** Spule nachmessen (Seiten, Wicklung, Eckradius, Zuleitung), Typ und Maße des Lesemoduls eintragen, dann fräsen. Im fertigen Aufbau abgleichen und lesen, mit und ohne Akku ([06](06-testplan.md), Schritt 23).
9. **Polycarbonat:** im Warenkorb nur das Dach auf 763 × 336 mm mit dem Lochbild von Rev. 27 ändern (95 Löcher, drei fehlen hinten), ohne Schraublöcher ([Bestellung](#bestellung-polycarbonat)).
10. **Spannen ohne Griff am Magneten (Rev. 27):** Die Kupplung sitzt hinten unter dem Gehäuse. Taster gedrückt halten zieht den Riegel (Firmware), oder ein Griff an der Kupplung ([Auslösemechanik](#auslösemechanik-riegel-am-hubmagneten)). Noch nicht entschieden.
11. **GFK-Teile:** Stange Ø 5 und Rohre 8 × 6 kaufen, Passung im Rohr und in den gedruckten Sockeln mit einer Probe prüfen, bevor die Halter gedruckt werden.
12. **Stört der ausgeschaltete Magnet vorn?** Der Entwickler misst das an der Spulenhalterung ([06](06-testplan.md), Schritt 24). Stört er nicht, könnte der Riegel wieder nach vorn (Elektronik bleibt hinten). Bis dahin bleibt Rev. 27 auf dem Zweig, nichts in `main`.
