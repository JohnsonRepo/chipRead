# 08 – Konzept: Katze erkennen und Chip prüfen, bevor die Falle auslöst

**Stand 12.11.2026: Konzept für die eigene Kastenfalle ([07](07-kastenfalle.md)), nichts davon ist gebaut oder gemessen. Neu: Statt der Seitenantenne ist eine Ringspule im Boden vor dem Napf eingeplant ([Antenne im Boden am Napf](#antenne-im-boden-am-napf)). 29.11.2026: Spule an der Türöffnung gerechnet, nicht entschieden ([Antenne an der Türöffnung](#antenne-an-der-türöffnung)).** Zahlen aus der Simulation sind Vergleichswerte (siehe [05](05-antenne.md)), Händlerangaben sind ungeprüft.

## Aufgabe

Eine Katze soll beim Hereinkommen erkannt werden, danach prüfen die Antennen, ob sie gechipt ist.

- **Falle:** eigene Kastenfalle, innen 75 × 25 × 25 cm. Dach und Seitenwände aus Polycarbonat (4 mm), Boden, Stirnbrett und Heckbrett aus Spanplatte (19 mm), vorn die Falltür, hinten eine zweite Tür zum Herausholen. Metall gibt es nur an den Enden: vorn Riegelstift und Hubmagnet auf dem Dach direkt hinter dem Stirnbrett, gut 40 cm vor den Antennen, hinten die zwei Steckbolzen der hinteren Tür, gut 20 cm hinter den Antennen.
- **Vorgabe: Die Antennen sitzen außerhalb des Kastens.** Im Innenraum steht nur der Napf.
- **Vorhanden:** 2 Lesemodule 134,2 kHz (ZOCORFID ZC-134, Bauart WL-134, laut Bestellseite 5–9 V, 9 V empfohlen, TTL, ungeprüft) mit je einer Antenne 97 × 97 mm (Induktivität ungemessen; im ersten Tischtest am 07.11.2026 nur 1–3 mm Reichweite, [Fehlersuche](06-testplan.md#fehlersuche-reichweite-viel-zu-gering)) und der ESP32 ideaspark vom Prüfstand.

Koordinaten wie im CAD-Modell: x ab Innenseite Stirnbrett (Tür) nach hinten, Heckbrett (hintere Tür) bei 75 cm, Höhe ab Bodenoberseite. „Links“ heißt von der Tür aus in die Falle gesehen, also die linke Körperseite der hereinlaufenden Katze.

## Ergebnis vorweg

1. **Erkennen mit zwei IR-Lichtschranken**, 940 nm, mit 38 kHz moduliert. Sender und Empfänger sitzen außen und **strahlen durch die Polycarbonat-Seitenwände**. **A** liegt hinter der Tür („Katze kommt rein“), **B** ist die im CAD-Modell schon vorgesehene Lichtschranke am Napf (65 cm, 10 cm hoch). Den Schwanz schützt keine Lichtschranke, sondern die Mechanik: Die Tür bleibt 25 mm über dem Boden stehen ([07](07-kastenfalle.md#schwanzschutz-nachrechnung)).
2. **Antennen: eine auf dem Dach, dazu eine Ringspule im Boden vor dem Napf** (eingeplant am 12.11.2026, Rev. 13 des CAD-Modells, ab Rev. 20 mit Ø 16 cm). Unter dem nur 25 cm hohen Dach läuft die Katze geduckt, ihr Nacken ist dann nur wenige Zentimeter von der Dachantenne (Mitte bei 50 cm) entfernt. **Die Dachantenne liest also schon beim Hereinlaufen.** Die Bodenspule (Ø 16 cm, bis Rev. 19 Ø 20 cm, von unten in den Boden gefräst, Mitte 4 cm vor der Napfmitte) liest beim Fressen. Laut Simulation erreichen alle Laufbahnen und alle Nackenpositionen beim Fressen Reserve ≥ 1, auch mit links sitzendem Chip.
3. **Bis 12.11.2026 geplant, jetzt Alternative: zweite Antenne an der linken Seitenwand** bei 50 cm. Mit ihr erreichen beim Fressen 86 % der Nackenpositionen Reserve ≥ 1 (siehe [Chip links](#chip-links-warum-eine-antenne-an-die-linke-seite-gehört)). **Rückwand und Boden** lesen mit der gekauften 100 × 100-Antenne von außen fast nichts.
4. **Stufe 2: eine Rahmenspule außen um den Kasten**, wie bei einer Chip-Katzenklappe. Die Katze läuft durch die Spule hindurch. Laut Simulation überall Reserve ≥ 2, beim Fressen etwa viermal so viel wie Dach plus Seite. Dafür reicht ein Modul.
5. **Auslösen:** Der ESP32 schaltet den Hubmagneten der Kastenfalle direkt. Betriebsart A fängt jede Katze und meldet die Nummer, Betriebsart B fängt nur Katzen ohne Chip. Was gilt, entscheidet der Verein (offene Entscheidung 3).

## Antennen außen: Simulation

Mit `python3 vergleich.py --kasten` in [`sim/`](../sim/). Feldreserve 1 = Lesegrenze des 2 × 12-mm-Chips laut Händler, Ziel ≥ 2. Kein Metall in der Nähe, also k = 0. Die Antennen sind wie die WL-134-Originalantenne auf 580 µH angenommen. Zwei Antennen arbeiten abwechselnd, gezählt wird pro Position die bessere.

| Variante | Fressen Median | ≥ 1 | ≥ 2 | Laufen ≥ 1 | ≥ 2 | Lesestrecke | tief schleichend ≥ 1 |
|---|---|---|---|---|---|---|---|
| Dach, 1 Antenne | 1,3 | 72 % | 21 % | 100 % | 74 % | 22 cm | 49 % |
| Dach, 2 hintereinander (38 und 52 cm) | 1,4 | 73 % | 25 % | 100 % | 74 % | 35 cm | 49 % |
| **Dach + Seite links (je 50 cm)** | **1,7** | **86 %** | **38 %** | **100 %** | **80 %** | 22 cm | **77 %** |
| Seiten beidseitig | 1,7 | 87 % | 36 % | 69 % | 17 % | 13 cm | 97 % |
| Rückwand | 0,6 | 8 % | 0 % | 9 % | 0 % | – | 66 % |
| Boden, unter der Platte | 0,7 | 23 % | 1 % | 0 % | 0 % | – | 20 % |
| **Rahmenspule um den Kasten** (Stufe 2) | **7,6** | **100 %** | **100 %** | **100 %** | **100 %** | 30 cm | **100 %** |
| Ring innen Ø 20 cm (nur zum Vergleich) | 12,7 | 100 % | 100 % | 100 % | 100 % | 21 cm | 100 % |

- **Fressen:** Nacken 53–60 cm hinter der Tür (15–22 cm vor der Rückwand), 9–16 cm hoch, Kopf gesenkt, wie in [05](05-antenne.md).
- **Laufen:** Nacken 15–21 cm hoch. **Annahme:** In einem 25 cm hohen Kasten duckt sich eine erwachsene Katze, ihre Schulterhöhe liegt bei etwa 25 cm. Ungeprüft.
- **Lesestrecke:** Wegstück der Laufbahn mit Reserve ≥ 1 (Median). Bei 0,3 m/s sind 22 cm etwa 0,7 s.
- **Tief schleichend:** Nacken 10–15 cm hoch, auf dem ganzen Weg.

**Warum:**

- **Dach:** Unter den quer laufenden Kanten der Spule zeigt das Feld längs zur Falle, also in Chiprichtung. Die Katze läuft 4–10 cm darunter durch. Beim Fressen ist der Nacken 9–16 cm tief, dort ist das Feld schwächer.
- **Seitenwand:** Der Kasten ist nur 25 cm breit und hat kein Gitter, der Nacken ist also nur rund 13 cm von der Wand entfernt. In der Vereinsfalle (37 cm, Stahlgitter) fiel die Seitenwand deshalb durch, hier nicht.
- **Rückwand:** 19 mm Spanplatte und der Napf liegen dazwischen, der Nacken ist 17–24 cm entfernt.
- **Boden:** Gerechnet ist hier die gekaufte Antenne unter der Platte bei 55 cm, also genau unter dem Nacken. Dort steht das Feld senkrecht, der Chip liegt waagerecht. Weiter hinten am Napf sieht es anders aus, siehe [unten](#antenne-im-boden-am-napf).
- **Rahmenspule:** Im ganzen Querschnitt läuft das Feld längs zur Falle. Kopfhaltung und Laufweg spielen kaum eine Rolle.

### Chip links: Warum eine Antenne an die linke Seite gehört

Der Chip sitzt links im Nacken und wandert oft Richtung linke Schulter ([03](03-chip-grundlagen.md)). Die Tabelle oben rechnet mit der Nackenmitte. Hier liegt der Chip 3–6 cm links der Körpermitte, sonst gelten dieselben Zonen. Neben der normalen Lage längs ist auch ein gewanderter Chip gerechnet, der quer oder senkrecht liegt. Angegeben ist der Anteil der Laufbahnen bzw. Fresspositionen mit Reserve ≥ 1 (`python3 vergleich.py --kasten`, zweite Tabelle).

| Variante | Laufen längs | quer | senkrecht | Fressen längs | quer | senkrecht |
|---|---|---|---|---|---|---|
| nur Dach | 100 % | 100 % | 100 % | 65 % | 16 % | 50 % |
| nur Seite links | 90 % | 100 % | 100 % | **100 %** | 83 % | 33 % |
| **Dach + Seite links (Plan)** | **100 %** | **100 %** | **100 %** | **100 %** | 83 % | 61 % |
| 2 × Seite links | 90 % | 100 % | 100 % | 92 % | 100 % | 47 % |
| 2 × Dach | 100 % | 100 % | 100 % | 65 % | 25 % | 74 % |

- **Beim Hereinlaufen** liest die Dachantenne fast alles, auch einen links sitzenden Chip.
- **Am Napf entscheidet die linke Seite:** Mit ihr steigt der Anteil für den längs liegenden Chip von 65 auf 100 %.
- **Beide Antennen links** bringen weniger. In der Mitte der Spule läuft das Feld quer durch die Katze, gelesen wird ein längs liegender Chip vor allem nahe den Spulenkanten. Außerdem fehlt dann das Dach für Katzen mit mittig gesetztem Chip: In vielen Ländern wird zwischen den Schulterblättern implantiert, und ein Chip kann wandern.
- **Dach plus linke Seitenwand** ist die einzige Variante, die längs überall 100 % erreicht. Die Rahmenspule (Stufe 2) liest unabhängig von der Seite.

### Bauvorschlag Stufe 1: Dach und linke Seitenwand

**Seit 12.11.2026 ist statt der Seitenantenne die [Bodenspule](#antenne-im-boden-am-napf) eingeplant.** Die Punkte zur Dachantenne, zu Modulen, Abstimmung und Wechselbetrieb gelten weiter, die zur Seitenantenne nur, falls sie doch gebaut wird. Im CAD-Modell ist sie ausgeblendet (ab Rev. 19 Schalter `BODENSPULE = True`, mit `False` wird sie samt Haube gebaut).

Im CAD-Modell der Kastenfalle ([`cad/Kastenfalle`](../cad/README.md#kastenfalle), ab Rev. 3) stehen beide Antennen und die Lichtschranken als Platzhalter (`REF_…`) an diesen Stellen. Lage und Maße sind Parameter (`ant_*`, `ls_*`, `rahmen_*`).

- **Dachantenne** mittig auf dem Dach, Mitte 50 cm hinter dem Stirnbrett. **Auf Abstandshaltern (≥ 5 mm)**, damit die Lüftungslöcher im Dach frei bleiben. Ist die Antenne innen offen (nur Wicklung), verdeckt sie kaum Löcher. Ist sie eine geschlossene Platte, die Löcher darunter nicht als Lüftung mitzählen.
- **Seitenantenne** an der linken Seitenwand, Mitte 50 cm hinter dem Stirnbrett, von 7 bis 17 cm Höhe. Sie liegt zwischen den beiden Lochreihen (3 cm und knapp 22 cm hoch) und verdeckt kein Loch.
- **Halter** aus PETG oder ASA, **Kunststoffschrauben**, kein Metall in Spulennähe. In die vorhandenen Schraubstellen des Polycarbonats oder mit Klemmen, damit sie sich rückstandslos abnehmen lassen.
  **Umgesetzt im CAD-Modell ab Rev. 14:** Antennenhauben für Dach und Seite, ohne Metall und ohne neue Löcher. Die Dachhaube hängt an einem Querträger auf den vorhandenen Dachschrauben, die Seitenhaube (nur ohne Bodenspule) ist zwischen Boden und Oberholm eingeklemmt. Beschreibung in [07](07-kastenfalle.md#antennenhauben-rev-14).
- **Undurchsichtig verkleiden:** Polycarbonat ist durchsichtig, die Katze soll keine Antenne und kein Kabel sehen. Wie geplant die Falle abdecken (siehe [07](07-kastenfalle.md)).
- **Module nah an den Antennen,** Zuleitungen kurz und verdrillt. **Akku** (Zellen mit Stahlbecher) und **Hubmagnet** mindestens 15 cm von den Antennen entfernt.
- **Nach dem Anbau abstimmen.** Die Stahlschrauben des Daches in den Oberholmen liegen mindestens 61 mm neben der Dachantenne. Die Seitenwände haben keine Schrauben mehr (Rev. 5, in Nuten), die Seitenantenne sitzt in der Vertiefung zwischen den Holzteilen.
- **Kopplung prüfen:** Die abgeschaltete Antenne bleibt ein Schwingkreis auf 134 kHz und kann der aktiven Feld entziehen. Reichweite jeder Antenne einmal mit und einmal ohne die zweite messen.
- **Wechselbetrieb:** Solange die Katze hereinläuft (A unterbrochen, B frei), nur die **Dachantenne** durchgehend betreiben, die Lesestrecke ist kurz. Erst am Napf (B unterbrochen) beide abwechselnd, je 300 ms.

### Stufe 2: Rahmenspule um den Kasten

- **Rechteckspule außen um Seitenwände, Dach und Boden**, Startwert **25 Windungen** für 580 µH, Kupferlackdraht 0,3 mm, ca. 30 m. Mit dem LCR-Meter abgleichen, eingebaut nachstimmen.
- **Lage 52,5 cm hinter dem Stirnbrett** (CAD, `rahmen_x`), zwischen zwei Lochspalten der Seitenwände (Raster 5 cm). 57,5 cm ginge auch.
- **Spulenhalter** (CAD ab Rev. 16, [07](07-kastenfalle.md#spulenhalter-der-rahmenspule-rev-16)): ein gedruckter Ring aus vier Trägern mit Nut und vier Deckeln, ohne Schrauben, in der Vertiefung zwischen Boden und Oberholm eingeklemmt. Die Wicklung liegt geschlossen darin. **Unter dem Boden** trägt sie nicht: Die Falle steht auf **zwei Kufen**, der Ring bleibt 2 mm über dem Untergrund.
- **Größe:** Im Modell misst die Wicklung an der Drahtmitte 290 × 280 mm, weil sie außen um das überstehende Holz läuft. Die Simulation rechnet mit 264 × 279 mm. An der Stelle des Modells sinkt die Reserve am Napf dadurch von 6,9 auf 6,5 (Median), beim Laufen und Fressen bleibt sie überall ≥ 2. Rechnerisch reichen 24 statt 25 Windungen, das gleicht der Abgleich aus.
- Ein Modul, kein Wechselbetrieb. Das zweite Modul bleibt Ersatz. Die Spulenenden laufen durch einen Kabelarm in das Lesemodul-Gehäuse, die Kabel von Lichtschranke B unter der Wicklung durch die Vertiefung.

### Antenne im Boden am Napf

**Stand 12.11.2026: eingeplant als Ringspule Ø 16 cm, von unten in den Boden gefräst (Rev. 20 des CAD-Modells, bis Rev. 19 Ø 20 cm, Maße und Einbau in [07](07-kastenfalle.md#bodenspule)). Nichts gebaut, nichts gemessen.** Die Antenne wird in die Bodenplatte eingefräst, der Innenraum bleibt leer. Gerechnet mit `python3 vergleich.py --boden`. Die Napfmitte liegt 68 cm hinter dem Stirnbrett (7 cm vor dem Heckbrett), alle Zonen wie oben.

| Variante | Fressen Median | ≥ 1 | ≥ 2 | Laufen ≥ 1 | Chip links, Fressen ≥ 1 |
|---|---|---|---|---|---|
| Dach, 1 Antenne (zum Vergleich) | 1,3 | 72 % | 21 % | 100 % | 65 % |
| Dach + Seite links (bisheriger Plan) | 1,7 | 86 % | 38 % | 100 % | 100 % |
| Gekaufte Antenne 100 × 100 genau unter der Napfmitte | 0,9 | 36–41 % | 2–4 % | 0 % | 29–33 % |
| Gekaufte Antenne, Mitte 5 cm vor der Napfmitte | 1,2–1,4 | 69–77 % | 17–24 % | 0 % | 62–69 % |
| Ringspule Ø 16 cm (39 Windungen), Mitte 4 cm vor der Napfmitte | 1,8 | 99 % | 42 % | 0 % | 95 % |
| Ringspule Ø 20 cm (34 Windungen), Mitte 4 cm vor der Napfmitte | 2,1–2,3 | 100 % | 55–64 % | 14–20 % | 100 % |
| Dach + gekaufte Antenne im Boden (5 cm vor der Napfmitte) | 1,8 | 100 % | 38 % | 100 % | 100 % |
| Dach + Ringspule Ø 20 cm im Boden (bis Rev. 19) | 2,4 | 100 % | 76 % | 100 % | 100 % |
| **Dach + Ringspule Ø 16 cm im Boden (CAD ab Rev. 20)** | **2,2** | **100 %** | **63 %** | **100 %** | **100 %** |

Bei Spannen gilt der kleinere Wert für die von unten eingefräste Spule (gerechnet mit der Spulenmitte 10 mm unter der Bodenoberseite, im Modell sind es 7–8 mm), der größere für die von oben eingefräste unter einem dünnen Deckel (4 mm). Einzelwerte gelten von unten. Die Windungszahlen gelten für 580 µH.

**Was das heißt:**

- **Genau unter dem Napf ist die gekaufte Antenne schlechter als auf dem Dach.** Über der Spulenmitte steht das Feld senkrecht. Erst über dem Spulenrand und davor kippen die Feldlinien nach vorn und passen dann zum schräg nach unten liegenden Chip. Der Nacken ist beim Fressen 8–15 cm vor der Napfmitte, dafür liegt die kleine Antenne zu weit hinten.
- **5 cm weiter vorn** (Mitte unter dem vorderen Napfrand) erreicht sie am Napf etwa die Dachantenne.
- **Eine größere, selbst gewickelte Spule im Boden ist am Napf klar besser** als Dach und als Dach plus Seite. Ø 20 cm passt in den 25 cm breiten Boden: Die Nut bleibt gut 2 cm von den Seitenwandnuten und 6 cm von den Bodenschrauben im Heckbrett entfernt. **Seit Rev. 20 ist Ø 16 cm eingeplant:** etwas weniger Reserve (zusammen mit dem Dach am Napf Median 2,2 statt 2,4, Reserve ≥ 2 bei 63 % statt 76 % der Fresspositionen, kleinster Wert 1,3 statt 1,4; die Spule allein erreicht nur noch 99 % ≥ 1 und mit links sitzendem Chip 95 %), dafür 4 cm Abstand zu den Seitenwandnuten und 7,5 cm zu den Bodenschrauben.
- **Beim Hereinlaufen liest der Boden nicht,** der Nacken ist dann 15–21 cm hoch. Dafür bleibt die Dachantenne nötig. Die Bodenspule ersetzt also die Seitenantenne, nicht das Dach.
- **Kopfhaltung:** Mit waagerechtem Chip (0°) sinkt der Anteil ≥ 1 bei der Ringspule auf 68 %, bei 30° und 60° sind es 100 %. Dach und gekaufte Antenne im Boden liegen bei 0° unter 40 %.

**Metall unter der Falle** (gerechnet für die Ringspule Ø 20 cm von unten, Ø 16 cm nicht gesondert; ungünstigster Fall, geschlossene Blechfläche):

| Untergrund | Fressen Median | ≥ 1 |
|---|---|---|
| Holz, Erde, Gras, Stein | 2,1 | 100 % |
| Blech 10 cm unter dem Boden | 1,9 | 100 % |
| Blech 5 cm unter dem Boden | 1,6 | 90 % |
| Blech 2 cm unter dem Boden | 1,1 | 60 % |
| Blech direkt unter dem Boden | 0,5 | 2 % |

Auf einem Blechtisch, einer Ladefläche aus Metall oder einem Gitterrost liest die Bodenspule kaum. Die Dachantenne betrifft das nicht. Bewehrter Beton liegt dazwischen und ist nicht gerechnet.

**Einbau, Boden bleibt glatt:**

- **Von unten fräsen (so eingeplant).** Die Oberseite des Bodens bleibt unberührt: keine Fuge, keine Stufe, nichts für Krallen und Nässe. Restdicke oben 6 mm. Das kostet gegenüber dem Einbau von oben etwa 10 % Reserve.
  - *Ringspule:* Kreisnut mit dem Fräszirkel, 5 mm breit (im Modell, 4–6 mm gehen), 13 mm tief. 39 Windungen (Ø 16 cm) Kupferlackdraht 0,3 mm sind nur ein Bündel von gut 2 mm. Dazu eine gerade Nut für die verdrillte Zuleitung bis zur Bodenkante. Erst abgleichen, dann mit Epoxidharz oder Heißkleber vergießen.
  - *Gekaufte Antenne:* Tasche in Antennengröße plus 2 mm, Antenne satt in Silikon oder Montagekleber betten, damit sie die dünne Stelle stützt. Von unten ein Deckel aus 3–4 mm Kunststoff in einem Falz, bündig oder leicht vertieft, eingeklebt oder mit Kunststoffschrauben.
  - Die Falle auf zwei Holzleisten als Kufen stellen, damit der Boden nicht auf der Spule aufliegt und Abstand zum Untergrund hat.
- **Von oben, Draht in einer Nut:** Nut 4 mm breit und 4 mm tief, Draht einlegen, mit Epoxidharz leicht überfüllt vergießen, nach dem Aushärten plan abziehen und den Boden lackieren. Kein Deckel, also keine Kante. Die Beschichtung der Platte ist an der Nut aber durchbrochen und muss dicht versiegelt werden.
- **Von oben mit Deckel** (gekaufte Antenne): Tasche plus umlaufender Falz 10 mm breit, genau so tief wie der Deckel dick ist, Deckel aus dem 4-mm-Polycarbonat einkleben und die Fuge bündig abziehen. Die Fuge liegt dann genau dort, wo Futter und Wasser hinkommen. Quillt die Spanplatte, entsteht doch eine Stufe. Deshalb nur zweite Wahl.
- **Zusätzlich:** Die herausnehmbare Unterlage aus [07](07-kastenfalle.md) deckt alles ab. Sie muss flach durch beide Türebenen laufen, und die 25 mm unter der Tür gelten dann ab ihrer Oberseite.

**Zu beachten:**

- Eine selbst gewickelte Spule muss dieselbe Induktivität haben wie die Originalantenne des Moduls. Die ist bei den vorhandenen Modulen noch nicht gemessen (LCR-Meter).
- Kein Metall in Spulennähe: Napf aus Kunststoff oder Keramik, Deckel mit Kunststoffschrauben. Die Stahlschrauben im Heckbrett und die M8-Fassungen der Lichtschranke B liegen 6 bzw. 11 cm entfernt, deshalb eingebaut nachstimmen.
- Der Napf muss an seinem Platz bleiben (rutschfeste Unterseite, Platz markieren). Die Spule liest vor dem Napf, nicht darüber.
- **Erst messen, dann fräsen:** Antenne oder eine probeweise gewickelte Spule lose unter den Boden legen (Falle auf zwei Leisten) und mit dem Transponder in Fresshaltung testen, siehe [06](06-testplan.md), Schritt 11.
- **Frästest ohne Falle (geplant 13.11.2026, nicht mehr aktuell seit 29.11.2026, nie gebaut):** zwei Spanplatten mit eingefräster Antenne, von denen die eigenen Katzen fressen, eine mit der gekauften Antenne, eine mit einer Ringspule Ø 16 cm. Sie liefern die Reichweite des Moduls und prüfen, ob die selbst gewickelte Spule so viel Feld trägt wie hier angenommen. Beschreibung in [13](13-fraestest.md), Rechnung mit `python3 fraestest.py`.

### Antenne an der Türöffnung

**Test an Katzen (Plan 30.11.2026):** Die gewickelte Spule liest laut Entwickler sehr gut. Sie kommt in das Tor einer gedruckten [Gangstation](14-gangstation.md) (Öffnung 190 × 220 wie hier, Gang mit Napf dahinter).

**Frage des Entwicklers 29.11.2026, nicht entschieden, nichts gebaut, nicht im CAD-Modell.** Gerechnet mit `python3 vergleich.py --tuer`. Die Spule umschließt die Türöffnung, die Katze läuft hindurch wie bei einer Chip-Katzenklappe.

**Größe:** Die Spule muss die Öffnung (190 × 220 mm) umschließen, größer muss sie nicht sein. Bei gleicher Induktivität hat eine kleinere Spule mehr Windungen und in der Öffnung mehr Feld (Stirnbrett-Spule kleinster Wert 9,6, Rahmen um den Kasten 7,5). Unten darf nichts über den Boden stehen (keine Schwelle), der untere Schenkel liegt deshalb im Boden.

| | **Stirnbrett-Spule** | **Rahmen kurz hinter dem Stirnbrett** |
|---|---|---|
| Drahtmitte | **222 × 244 mm** | 290 × 280 mm (wie Stufe 2) |
| Windungen für 580 µH (Startwert) | **27** | 25 |
| Kupferlackdraht mit 1 m Zuleitung | 26 m (0,3 mm: 6,5 Ω, 0,4 mm: 3,7 Ω) | 29 m (0,3 mm: 7,3 Ω) |
| Lage | senkrecht: Nut 3 mm breit in der Vorderseite des Stirnbretts unter den Führungsschienen, Mitte 111,5 mm neben der Mitte. Oben: Nut 12 mm über der Öffnung, darüber hängt die gespannte Tür (Unterkante 230 mm). Unten: im Boden, siehe unten | Spulenhalter der Stufe 2 bei 125 mm (`rahmen_x`), zwischen den Lochspalten bei 100 und 150 mm |
| Metall in der Nähe (rechnet das Modell nicht) | Hubmagnet und Riegelstift ca. 4–6 cm über dem oberen Schenkel, Akku, Pi und HAT ca. 8–15 cm, Führungs- und Bodenschrauben 2 mm neben der Nut | Gehäuse 35 mm davor und 55 mm höher, Akku ca. 7–12 cm, Magnet ca. 9 cm |
| CAD | eng: Die Nut passt nur zwischen Bodenschraube (106 mm) und unterste Führungsschraube (116,75 mm), je knapp 2 mm Holz | `pruefen.py` mit `rahmen_x = 125 mm`: Ring frei, nur der Kabelarm reicht nicht bis zum Lesemodul-Gehäuse (388–500 mm), das Gehäuse muss nach vorn neben den Ring. Bei 75 mm stößt der Ring an Gehäusefüße und Kamerahaube |

**Ergebnis** (Lauf: Nacken 10–20 cm hoch, ±4 cm, von 25 cm vor der Tür bis zum Napf, Chip längs; links quer = Chip 3–6 cm links, quer liegend; ab T = Lesestrecke in cm, nachdem die Nase die Türschranke T erreicht hat, Chip 12 cm hinter der Nase angenommen; Sitz = Nacken irgendwo in der geschlossenen Falle):

| Variante | Lauf Min | Lauf ≥ 2 | links quer ≥ 1 | ab T | Fressen ≥ 1 | Sitz ≥ 1 |
|---|---|---|---|---|---|---|
| *WL-134 laut Händler (18 cm)* | | | | | | |
| Stirnbrett-Spule | 9,6 | 100 % | 96 % | 31 cm | 0 % | 28 % |
| Rahmen bei 125 mm | 7,5 | 100 % | 62 % | 47 cm | 0 % | 55 % |
| Plan: Dach + Bodenspule | 1,2 | 53 % | 88 % | 21 cm | 100 % | 26 % |
| Stufe 2: Rahmen bei 525 mm | 7,5 | 100 % | 62 % | 38 cm | 100 % | 58 % |
| *97er bei 15 cm (Angabe 20.11.2026)* | | | | | | |
| Stirnbrett-Spule | 5,9 | 100 % | 58 % | 26 cm | 0 % | 20 % |
| Plan: Dach + Bodenspule | 0,7 | 27 % (≥ 1: 67 %) | 54 % | 10 cm | 89 % | 12 % |
| *FK-134H mit Ø 130 bei 11 cm (27.11.2026)* | | | | | | |
| Stirnbrett-Spule | 2,3 | 100 % | 0 % | 18 cm | 0 % | 7 % |
| Plan: Dach + Bodenspule | 0,3 | 0 % (≥ 1: 17 %) | 17 % | 0 cm | 0 % | 1 % |
| Stufe 2: Rahmen bei 525 mm | 1,8 | 40 % (≥ 1: 100 %) | 0 % | 20 cm | 100 % | 32 % |

**Was das heißt:**

- **Beim Hereinlaufen liest die Türspule viel sicherer als das Dach**, auch mit schwachem Modul: Lauf überall ≥ 2 schon ab ca. 10 cm Freifeld-Reichweite der 97er (Rahmen bei 125 mm ab 11 cm). Jede Katze muss durch die Öffnung, auch eine, die vor dem Napf umkehrt.
- **Am Napf liest sie nicht** (0 %), nach dem Fang nur, wenn die Katze nah an der Tür sitzt. Für das Lesen am Napf bleibt die Bodenspule (zweites Modul, abwechselnd; Stirnbrett-Spule + Bodenspule am Napf bei 15 cm 58 %, mit Dach 89 %). Wer sowieso einen Rahmen bauen will, liest mit Stufe 2 bei 525 mm beides mit einem Modul. Die Türspule lohnt sich vor allem, wenn früh gelesen werden soll, also für „Lesen vor dem Auslösen“ (Betriebsart B).
- **Der Leser muss schon laufen, wenn die Katze durch die Tür geht.** Heute liest er erst nach dem Auslösen ([10](10-schaltung.md)). Für die Türspule weckt die Türschranke T den ESP32 und schaltet den Leser ein, bis gelesen ist oder einige Sekunden vergangen sind, danach erst Pi und Video (nie gleichzeitig). Es bleiben 18–31 cm Lesestrecke, bei 0,3 m/s 0,6–1 s. Die Einschaltzeit des Moduls muss deutlich darunter liegen ([06](06-testplan.md), Schritt 10). Mit 0,3 s Entprellung wie bei A sind es nur noch 9–22 cm, T sollte zum Wecken schneller reagieren.
- **Chip quer** liest die Stirnbrett-Spule mit dem WL-134 fast überall, mit schwachem Modul nicht. Chip längs ist der Normalfall.

**Unterer Schenkel im Boden, zwei Wege:**

- **Nut von oben vor der Tür** (empfohlen, wenn die Stirnbrett-Spule kommt): 3 mm breit, 4 mm tief, in der Bodenoberseite vor dem Stirnbrett unter der Türebene, von Ecke zu Ecke. Die Spule liegt dann ganz auf Flächen, die von vorn zugänglich sind: fertig gewickelt einlegen, mit Epoxidharz bündig vergießen und abziehen. Der Boden bleibt flach, keine Kante. Die Fuge liegt draußen im Regen und muss dicht versiegelt sein. An der Ecke knickt der Draht unter dem Fuß der Führungsschiene nach vorn, dort braucht die Schiene unten hinten eine Kerbe.
- **Nut in der Unterseite** wie bei der Bodenspule: Oberseite unberührt, aber an den unteren Ecken muss der Draht durch den Boden. Eine fertig gewickelte Spule geht nicht durch zwei Löcher, man müsste jede Windung einzeln durchfädeln. Das Loch hat neben dem Kopf der Bodenschraube nur Platz für Ø 4.

**Ziel für den Abgleich:** 97er des ZC-134 gemessen 30.11.2026: **590 µH bei 1 kHz, ca. 6,5 Ω** ([06](06-testplan.md#antennen-induktivität-und-widerstand-lcr-meter)). Die Türspule mit 0,3-mm-Draht kommt auf ca. 7 Ω. **Gebaut: 28 Windungen, 578,9 µH** (01.12.2026, außen 225 × 245 mm); der Startwert 27 aus dem Modell lag eine Windung zu niedrig.

**Bauen und abgleichen:** Wie bei jeder selbst gewickelten Antenne ([05](05-antenne.md#bauhinweise), [07](07-kastenfalle.md#bodenspule)): erst Induktivität und Widerstand der Originalantenne messen, Draht so wählen, dass der Widerstand ähnlich ist (0,3 mm passt meist), auf einer Schablone 2–3 Windungen mehr wickeln, Bündel abbinden, Zuleitung verdrillen, Windungen bis zur Induktivität der Originalantenne abnehmen, den Rest mit den Kondensatoren des Moduls abgleichen, **eingebaut** nachstimmen. Eine Windung ändert die Induktivität um ca. 7 %, fein abgleichen geht nur über die Kondensatoren. Lesemodul nah an die Spule, Zuleitung kurz und verdrillt. **Wickelschablone** zum Drucken: [`cad/Wickelschablone`](../cad/README.md#wickelschablone) (Nabe auf M8-Achse, vier Arme mit Eckpfosten, Kappen, eine Umdrehung = eine Windung).

**Vorher messen** ([06](06-testplan.md), Schritt 11): Probespule lose vor die Öffnung halten bzw. mit Klebeband an Stirnbrett und Boden, einmal mit und einmal ohne Hubmagnet und Akku daneben, Transponder am Stab durch die Öffnung führen.

## Ablauf

```
                A unterbrochen
  BEREIT ─────────────────────────► KATZE KOMMT
  Lichtschranken an,                Dachantenne liest durchgehend
  Lesemodule aus                       │
     ▲                                 │ B unterbrochen
     │                                 ▼
     │                             AM NAPF ── beide Antennen abwechselnd
     │                                 │
     │                                 ├── Chip gelesen ─────────► GECHIPT
     │                                 │                           Nummer speichern und anzeigen.
     │                                 │                           Betriebsart B: nicht auslösen
     │                                 │                           (außer Nummer auf der Fangliste)
     │                                 │
     │                                 └── Auslösebedingungen erfüllt (siehe unten)
     │                                          │
     │                                          ▼
     │                                     AUSLÖSEN: Hubmagnet ≥ 0,5 s
     │   A und B 60 s frei,                     │
     └── oder nach 5 min ◄──────────────── GEFANGEN: weiter lesen und melden
```

Ein Chip, der schon beim Hereinlaufen gelesen wurde, zählt auch am Napf. Alle Zeiten sind Startwerte für den Probebetrieb.

## Betriebsarten

| | **A: Fangen und melden** | **B: Nur ohne Chip fangen** |
|---|---|---|
| Kein Chip gelesen | auslösen | auslösen |
| Chip gelesen | auslösen, Nummer anzeigen bzw. melden | **nicht auslösen**, Nummer protokollieren. Ausnahme: Nummer steht auf einer Fangliste (z. B. vermisst gemeldet) |
| Mindestzeit am Napf vor dem Auslösen | 1 s | 10 s ohne Lesung |
| Entscheidung nötig | nein | **ja, Verein** (offene Entscheidung 3) |

**Empfehlung:** Mit Betriebsart A anfangen und protokollieren: Wird beim Hereinlaufen gelesen? Wie lange bleibt die Katze am Napf? Mit diesen Zahlen kann der Verein über B entscheiden.

**Kein Chip gelesen heißt nicht kein Chip.** Jede gefangene Katze weiter mit dem Handlesegerät nachscannen. In Betriebsart B frisst eine gechipte Katze den Köder und geht wieder. Den Köder deshalb so anbieten, dass nicht alles auf einmal weg ist.

## Auslösen

Bei der Kastenfalle schaltet der ESP32 den Hubmagneten direkt ([07](07-kastenfalle.md), offener Punkt 3). Ein Optokoppler oder Funk ist nicht nötig.

- **Logic-Level-N-MOSFET** in der Masseleitung des Magneten, **Freilaufdiode** über dem Magneten. Das Gate bekommt **10 kΩ nach GND**, damit der Magnet beim Einschalten und beim Neustart des ESP32 nicht zuckt.
- Puls **mindestens 0,5 s**, damit der Riegelstift erst zurückkommt, wenn die Tür unten ist.
- Lesemodule während des Pulses aus, großer Elko an der Versorgung. Der Magnet zieht kurz viel Strom, der ESP32 darf dabei nicht neu starten.
- Fällt der Akku aus, bleibt die Tür offen.

**Ausgelöst wird nur, wenn alles erfüllt ist:**

1. B ist unterbrochen, die Katze ist am Napf.
2. Die Mindestzeit am Napf ist erreicht (Tabelle oben).
3. **A ist seit mindestens 2 s frei**, die Katze ist also ganz im Kasten. Ein flach liegender Schwanz kann trotzdem bis unter die Tür reichen. Bei 75 cm Innenlänge reicht er bei einer mittelgroßen Katze dorthin, auch wenn die Nase schon am Napf ist ([07](07-kastenfalle.md#schwanzschutz-nachrechnung)). Dagegen hilft die Mechanik: Die Tür bleibt auf einem Anschlag 25 mm über dem Boden stehen, der Schwanz wird nicht eingeklemmt.
4. Betriebsart B: kein Chip gelesen, oder die Nummer steht auf der Fangliste.
5. Höchstens ein Auslösepuls pro Ereignis.
6. **Gilt für jede Auslösung**, auch per Funk oder Taster: Der Magnet hängt immer am ESP32, und der prüft A, bevor er schaltet.

**Ergänzung 05.11.2026 (Schaltung [10](10-schaltung.md), CAD Rev. 12):** Direkt hinter der Tür sitzt zusätzlich die **Türschranke T** (25 mm hinter dem Stirnbrett, 80 mm hoch). Solange sie belegt ist, fällt die Tür nicht, auch bei Funk. **A bleibt** (Entscheidung 05.11.2026) und startet eine Videoaufnahme, damit man sieht, welches Tier hereinkommt oder die Falle auslöst. Eingang GPIO 3, Ablauf in [10](10-schaltung.md#kamera-und-ir-strahler).

**Nach dem Auslösen (Empfehlung):** Ein Türkontakt (Reed-Schalter an der Führung, Magnet in der Tür) meldet, ob die Tür auf dem Anschlag steht. Steht sie nach 1 s noch höher, klemmt sie in der Führung, und der Riegel ist nicht eingerastet. Dann sofort melden („Tür nicht zu, nachsehen“). Noch nicht im Modell.

**Im Zweifel nicht auslösen.** Schlimmstenfalls wird eine Katze dann nicht gefangen, verletzt wird sie nie.

## Lichtschranken

**Prinzip:** Die IR-LED sendet kurze Pakete mit 38 kHz. Der Empfänger ist ein IR-Empfängermodul für Lichtschranken und meldet nur dieses Muster. Gleichlicht von Sonne und Lampen filtert er weitgehend heraus. Das ist wichtig, weil durch das Polycarbonat viel Licht in den Kasten fällt.

| | **A: Eingang** | **B: Napf** |
|---|---|---|
| Position | 15–20 cm hinter dem Stirnbrett | 65 cm hinter dem Stirnbrett, wie im CAD-Modell (`ls_abst`, `ls_z`) |
| Höhe | ca. 10 cm, trifft auch eine flach hereinschleichende Katze | 10 cm |
| Montage | außen an beiden Seitenwänden, quer durch den Kasten (25 cm) | ebenso |
| Aufgabe | Lesemodule einschalten, prüfen, ob die Katze ganz drin ist | Katze am Napf, löst aus |

Beide liegen zwischen den Lochreihen der Seitenwände. Es gibt zwei Wege:

- **Durch das Polycarbonat**, ohne Bohrung. Dann ist im Kasten nichts. **Prüfen:** Klares Polycarbonat sollte 940 nm durchlassen, auch mit UV-Schutzschicht. Das ist nicht gemessen. Kamera-Test wie in [02](02-lichtschranke-reparatur.md): Die Handykamera muss die LED durch beide Platten leuchten sehen.
- **Durch eine Bohrung Ø 9 mm** mit M8-Fassung wie bei der Vereinsfalle. So ist es im CAD-Modell (ab Rev. 3) vorgesehen, das funktioniert auch ohne Kamera-Test. Innen ist dann nur die Front der Fassung.

**Bauteile** (je Schranke):

| Bauteil | Vorschlag | Hinweis |
|---|---|---|
| IR-LED 940 nm, 5 mm, schmal abstrahlend | z. B. Vishay TSAL6100 (±10°) oder TSAL6200 (±17°) | 940 nm, nicht 850 nm: 850-nm-LEDs glimmen sichtbar rot |
| Empfänger 38 kHz für Lichtschranken | z. B. Vishay TSSP4038, 2,5–5,5 V, laut Händler ca. 0,35 mA | Versorgung über Siebglied 100 Ω / 4,7 µF, Ausgang mit 10 kΩ an 3,3 V |
| LED-Treiber | NPN-Transistor (z. B. BC337), 1 kΩ an der Basis, LED-Vorwiderstand für ca. 20 mA Spitzenstrom als Startwert | 38 kHz kommen von der LEDC-Einheit des ESP32 |

**Auswertung:** Startwert alle 10 ms ein Paket von 0,6 ms (ca. 23 Schwingungen). **Burstlänge und Pausen gegen das Datenblatt des Empfängers prüfen**, das ist noch nicht geschehen. Fehlen 3 Pakete in Folge, gilt die Schranke als unterbrochen (30 ms, ein Katzenbein braucht länger). Kommen 5 in Folge an, gilt sie als frei.

**Montage:** LED und Empfänger in kurzen schwarzen Röhrchen, außen an die Seitenwand geklemmt oder geschraubt. Das Röhrchen schirmt Streulicht und Spiegelungen an der Platte ab. Der breite Empfangswinkel des Empfängers macht die Ausrichtung unkritisch.

**Umgesetzt im CAD-Modell ab Rev. 15:** Abdeckungen für Sender und Empfänger, die zugleich das Röhrchen sind (Lichtkanal Ø 5 mm, Bauteil am Ende). Sie sind zwischen Boden und Oberholm eingeklemmt, eine M8-Fassung in der Bohrung entfällt. Beschreibung in [07](07-kastenfalle.md#abdeckungen-der-lichtschranken-rev-15).

**LED-Strom nur so hoch wie nötig.** Zu viel Licht kommt über Reflexionen an den Platten und am Fell um die Katze herum, die Schranke meldet dann nie „unterbrochen“.

## Hardware

```
 Akku 2S Li-Ion mit Schutzschaltung
   │
   ├──► ESP32 ideaspark (VIN, Regler auf dem Board)
   │      │ 3,3 V ──► Empfänger A, B
   │      ├─ LEDC 38 kHz ──► Treiber ──► IR-LED A, B
   │      ├─ UART1 ◄── Teiler ◄── TXD Modul 1
   │      ├─ UART2 ◄── Teiler ◄── TXD Modul 2
   │      └─ GPIO 33 ──► MOSFET ──► Hubmagnet (direkt am Akku, Freilaufdiode)
   │
   └──► 5-V-Linearregler (falls 5-V-Module) ──┬─► Schalter 1 ──► Modul 1 ── Dachantenne
                                              └─► Schalter 2 ──► Modul 2 ── Bodenspule
```

**Pins (Vorschlag)**, frei bei OLED- und TFT-Variante, passend zur Tischtest-Firmware:

| GPIO | Funktion |
|---|---|
| 26 | RX Modul 1 (Dach), über Spannungsteiler (wie Tischtest) |
| 16 | RX Modul 2 (Boden), über Spannungsteiler |
| 17 | Modul 1 ein (Highside-Schalter) |
| 19 | Modul 2 ein (Highside-Schalter) |
| 13 | IR-LED A (38 kHz) |
| 14 | IR-LED B (38 kHz) |
| 34 | Empfänger A (nur Eingang, RTC-fähig, später zum Wecken) |
| 35 | Empfänger B (nur Eingang) |
| 33 | Hubmagnet über MOSFET, Gate mit 10 kΩ nach GND |
| 27 | Taster (wie Tischtest) |

**Versorgung:**

- **Achtung:** Am Prüfstand hängt das Modul an VIN (5 V vom USB). Im Akkubetrieb liegen an VIN bis 8,4 V. Ein 5-V-Modul wie das Testmodul dann **nicht mehr an VIN** anschließen, sondern an einen eigenen 5-V-Linearregler mit kleinem Spannungsabfall (z. B. LM2940-5.0). Kein Schaltregler, er kostet Reichweite.
- Regler auf dem ESP32-Board ablesen und dessen maximale Eingangsspannung prüfen.
- Je Modul ein Highside-Schalter (P-MOSFET), damit nie beide gleichzeitig senden.
- TXD-Pegel der neuen Module messen wie beim Testmodul ([Firmware-README](../firmware/tischtest/README.md)), Teiler entsprechend wählen.
- Elektronik und Akku in ein eigenes Gehäuse auf dem Dach, hinten ist jetzt eine Tür ([07](07-kastenfalle.md), offener Punkt 5). Abstand zu den Antennen siehe oben.

**Strombedarf (Schätzung, messen):** In Stufe 1 schläft der ESP32 nicht. Mit OLED und Lichtschranken sind ca. 40–60 mA zu erwarten. Ein 2S-Akku mit 3000 mAh reicht damit 2 bis 3 Tage, also bequem von einer Kontrolle zur nächsten. Die Lesemodule ziehen nur während eines Ereignisses Strom (WL-134 laut Händler ca. 120 mA). Später: Light Sleep, die LEDC-Einheit sendet weiter, die Empfänger wecken per GPIO. Ziel wenige mA, dann reicht der Akku Wochen.

## Unauffällig für die Katze

- **Im Kasten ist nichts außer dem Napf.** Antennen, Lichtschranken und Kabel sitzen außen, die Katze kann nichts erreichen.
- **940 nm** ist für Menschen unsichtbar. Katzen sehen Rot schlechter als Menschen, das IR-Licht bemerken sie also erst recht nicht.
- **Keine sichtbaren Lichter:** Lese-LED der Module, Power-LED des ESP32 und OLED abdecken oder im Fallenbetrieb abschalten. Durch das Polycarbonat wäre jedes Blinken zu sehen.
- **Geräusche:** Katzen hören bis ca. 85 kHz (Heffner & Heffner 1985, siehe [Quellen](quellen.md)). 134,2 kHz liegt darüber, die 38 kHz der Lichtschranke sind Licht, kein Schall. Das Ein- und Ausschalten der Module kann aber über die Spule leise ticken. **Hörtest** im ruhigen Raum, Ohr an die Antenne. Tickt es hörbar, längere Wechselzeiten oder nur ein Modul.
- Die Falle ein paar Tage vorher offen und ungespannt mit Futter aufstellen, damit sich die Katzen daran gewöhnen.

## Tests

In [06](06-testplan.md) als Schritte 8–13 eingetragen: Lichtschranken auf dem Tisch und durch das Polycarbonat, Einschaltzeit und Hörtest der Module, Antennen außen mit Transponder, Auslösen ohne Katze, Probebetrieb A.

## Offene Punkte

- Händlerangaben der zwei Module nachmessen (Spannung, Strom, Ausgabeformat), dazu die Antenneninduktivität
- Nackenhöhe einer laufenden Katze im 25 cm hohen Kasten (Annahme 15–21 cm)
- Durchlässigkeit des gekauften Polycarbonats bei 940 nm
- **Verein:** Betriebsart B ja oder nein, Inhalt der Fangliste
- Ausgabe der Nummer (offene Entscheidung 2). Für den Probebetrieb reichen OLED und Protokoll im Flash des ESP32.
