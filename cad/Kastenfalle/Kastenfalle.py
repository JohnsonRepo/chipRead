# Kastenfalle.py – erstes Mechanik-Modell der eigenen Kastenfalle
#
# Erzeugt ein neues Dokument. Jedes Teil ist eine eigene Komponente mit genau
# einem Körper und lässt sich einzeln als STEP exportieren (STEP_EXPORT unten
# oder in Fusion). Die Teile liegen in Gruppen (Komponenten im Browser):
#   - Geruest_Spanplatte: Boden, Stirnbrett, Heckbrett, zwei Oberholme an
#     den oberen Längskanten und darauf die Dachleisten (Rev. 26). Stirn- und
#     Heckbrett haben unten je eine Türöffnung und reichen nach oben weiter.
#     Dort führen sie die angehobene Tür.
#   - Polycarbonat, ins Gerüst eingenutet: Die Seitenwände stecken ringsum in
#     Nuten (Boden, Stirnbrett, Heckbrett, Oberholm) und brauchen keine
#     Schrauben. Das Dach steckt ebenso ringsum in Nuten (Rev. 26): vorn und
#     hinten im Stirn- und Heckbrett, an den Seiten zwischen Oberholm und
#     Dachleiste, ohne Schrauben, mit Spiel und Dichtband. Das
#     Holz steht überall über das Polycarbonat, Stöße beim Tragen treffen
#     zuerst das Holz. Dach und Seitenwände haben kleine Lüftungslöcher. Dazu
#     zwei Türen, je eine einzelne Polycarbonatplatte: vorn die Falltür, hinten
#     eine gleiche Tür zum Herausholen der Katze, per Hand mit zwei
#     Steckbolzen verriegelt.
#   - Druckteile (PETG): je Tür zwei Führungsschienen mit Schlitz, je Seite in
#     Abschnitte geteilt, die auf den A1 passen, vorn die Riegelführung und
#     hinten der Magnethalter auf dem Dach, das Elektronikgehäuse mit Deckel
#     und Klappe auf zwei Füßen, die Kamerahaube darunter, die Abdeckleisten
#     über der Eingangsspule (Spulenleiste_), die Abdeckungen der
#     Lichtschranken und die Bohrlehren (PLA, ausgeblendet).
#   - Kaufteile: Riegelstange (GFK) mit zwei Schutzrohren (GFK), zwei
#     Steckbolzen (Stahl), Scharnierstift.
#   - Elektronik: REF_-Platzhalter der Schaltung aus docs/10 (Akku, Akkuplatte,
#     HAT, Pi, Lochrasterplatine mit ESP32, Wandler, Funkempfänger,
#     LTE-Antenne, Taster, Kippschalter, Kamera, IR-Strahler, Lesemodul,
#     Kabelkanäle).
#   - Referenz: Hubmagnet als Platzhalter und die REF_-Teile für den
#     Chip-Leser: Futternapf, die Eingangsspule im Stirnbrett (Rev. 23),
#     Sender und Empfänger der Lichtschranken T (Tür), A (Eingang) und B
#     (Napf) in ihren Abdeckungen außen an beiden Seitenwänden.
# Alle Komponenten liegen unverschoben im Ursprung der Falle und sind fixiert.
# Bewegt wird über Parameter, nicht durch Ziehen.
#
# Mechanik: Fallschieber mit Riegel am Hubmagneten.
#   Der Hubmagnet liegt seit Rev. 27 am Heck auf dem Dach, weit weg von der
#   Eingangsspule. Eine Riegelstange aus GFK (kein Metall) läuft in einem Rohr
#   über das Dach nach vorn, durch die Riegelführung und eine Bohrung im
#   Stirnbrett. Gespannt steckt ihre Spitze im Loch der Tür und trägt sie. Der
#   Magnet (Zugmagnet, stromlos von seiner Feder ausgefahren) zieht die Stange
#   kurz nach hinten, die Tür fällt. Danach schiebt die Feder sie wieder vor,
#   die Spitze liegt knapp über der Oberkante der geschlossenen Tür. Das ist
#   die Aushebelsicherung, ohne weiteres Teil. Strom fließt nur beim Auslösen.
#   Nach vorn ragt nichts über die Falle.
#
# Elektronik (Rev. 12, Schaltung in docs/10; seit Rev. 27 am Heck): Das
#   Gehäuse steht hinten auf dem Dach direkt vor dem Heckbrett und ist von
#   hinten nicht zu sehen, so weit wie möglich von der Eingangsspule (Rev. 27,
#   Vorgabe: genug Abstand zwischen Spule und elektrischen oder magnetischen
#   Bauteilen). Gebaut wird es wie vorn, um die Mitte der Falle gedreht
#   (Gedreht): Von der Tür aus gesehen rechts das Akkufach mit Klappe
#   (NP-F-Akku), links das Elektronikfach mit verschraubtem Deckel, darauf
#   Taster mit Leuchtring und Kippschalter AUTO/FUNK. Es steht auf zwei Füßen
#   auf den Dachleisten, geh_luft über dem Dach, kein Teil deckt ein
#   Lüftungsloch zu. Die Füße sind durch die Dachleisten in die Oberholme
#   geschraubt (Rev. 26), das Gehäuse zusätzlich ins Heckbrett. Darunter sitzen
#   der Magnethalter und die Kamerahaube direkt vor dem Heckbrett: Die Kamera
#   (Arducam B0423, Rev. 18) blickt schräg nach vorn durch das Dach in die
#   Falle, die Dachlöcher unter Haube und Magnethalter entfallen. Das
#   Lesemodul sitzt im Elektronikfach (Rev. 23), die Zuleitung der
#   Eingangsspule läuft im zweiten Rohr über das Dach dorthin (Rev. 27).
#
# Antenne (Rev. 23, Entscheidung des Entwicklers 02.12.2026): nur die
#   gekaufte Rahmenantenne 35,5 x 36 cm (innen frei, 2 mm dick) als
#   Eingangsspule im Stirnbrett. Die Katze läuft beim Hereinkommen durch sie
#   hindurch. Die Spule liegt in einer U-Nut in der Rückseite des Stirnbretts
#   (beide Seiten und oben) und mit dem unteren Schenkel in einer Quernut im
#   Boden unter dem Stirnbrett. Abdeckleisten mit Silikon schließen die Nuten,
#   im Boden auch in der Türöffnung, wo die Katze darüber läuft. Dafür ist die
#   Falle breiter (innen_b 330). Dach-, Seiten-, Boden- und Rahmenspule sowie
#   der Ring innen sind entfallen (bis Rev. 22 im Skript, Vergleich docs/08).
#
# Koordinaten: x = Länge (Innenseite Stirnbrett bei 0, Heckbrett bei +x),
# y = Breite (Mitte 0, +y = links, von der Tür aus gesehen), z = Höhe
# (Bodenoberseite = 0). Gehäuse, Kamerahaube und Magnethalter sind in
# gedrehten Koordinaten geschrieben (x ab dem Heckbrett nach vorn, +y =
# rechts), siehe Gedreht.
#
# Mechanik bewegen, unter Ändern -> Parameter:
#   tuer_unten  Türunterkante über Boden: anschlag_z = zu, tuer_offen_unten = gespannt
#   riegel_zug  0 mm = Riegelstange vorgeschoben, riegel_hub = vom Magneten gezogen
#   tuer_hinten_unten, steck_z  hintere Tür und Steckbolzen (zu / offen halten)
# Alle Maße sind User-Parameter und bauen das Modell live um. Ausnahmen: Die
# Lüftungslöcher, die geneigte Kamera und die Schrauben unter den Füßen und in
# den Führungsschienen werden beim Skriptlauf gesetzt, nach Änderungen neu
# ausführen. Die Lage am Heck folgt innen_l live.
#
# Daneben gehört die gleichnamige .manifest-Datei.

import adsk.core, adsk.fusion, traceback, math, os

SKRIPT_NAME = 'Kastenfalle'   # = Dateiname des Skripts
REVISION = 27                 # bei jeder Änderung hochzählen
# r2: Dach aus Polycarbonat statt Spanplatte, getragen von zwei Dachleisten
#     (Spanplatte) oben innen. Lüftungslöcher nur noch in Polycarbonat
#     (Seitenwände und Dach), Ø 10 statt 8, höchstens 30 mm. Rückwand ohne Löcher.
# r3: Chip-Leser außen (docs/08): Dach- und Seitenantenne, Lichtschranke A am
#     Eingang (Bohrung wie B), Röhrchen der Lichtschranken, Rahmenspule (Stufe 2)
#     ausgeblendet. Ring-Antenne innen ausgeblendet.
# r4: Schraublöcher für Spax 4 mm: Seitenwände, Dach, Deckleisten, Schwelle
#     (Ø 7 wegen der Wärmedehnung) und Distanzleisten (Ø 4,5).
# r5: Polycarbonat in Nuten statt außen aufgeschraubt. Boden, Stirnbrett und
#     Rückwand so breit, dass außen neben der Nut nut_wand Holz bleibt. Die
#     Dachleisten werden zu Oberholmen (außen bündig, Nut unten für die
#     Seitenwand). Dach eingerückt um dach_einzug, vorn in einer Nut. Keine
#     Schrauben mehr durch die Seitenwände, Dachschrauben neben der Holmnut.
#     Seitenantenne und Lichtschranken-Röhrchen sitzen auf dem Polycarbonat.
# r6: Tür läuft in zwei gedruckten Führungsschienen (Schlitz, Abschnitte für
#     den A1) statt zwischen Distanz- und Deckleisten. Hubmagnet auf dem Dach
#     hinter dem Stirnbrett, Stift durch das Stirnbrett. Riegelachse über dem
#     Dach, Tür dafür höher. Schwelle gedruckt, Boden vorn bis vor die Führung.
# r7: Schwanzschutz. Schwelle entfällt: Sie bildete mit der fallenden Tür
#     eine Scherstelle (0,5 mm Spalt). Boden flach durch die Türebene. Weiche
#     Schließkante aus TPU mit Hohlkammer unter der Tür, Tür um ihre Höhe
#     kürzer. Wand hinten in der Führung 3 mm (Platz für die Schließkante).
#     Lichtschranke S direkt hinter der Tür, 8 mm über dem Boden: Ausgelöst
#     wird nur, wenn sie frei ist (docs/08). Rechnung in sim/schwanz.py.
# r8: Schwanzschutz mechanisch: Der Schlitz der Führung endet spalt_unten +
#     kante_unter über dem Boden, die Tür bleibt dort auf dem Anschlag stehen.
#     Unter der geschlossenen Tür bleiben 25 mm frei, nichts wird eingeklemmt,
#     und der Riegel rastet immer ein. Lichtschranke S entfällt wieder.
# r9: Schließkante entfällt: Mit dem Spalt setzt die Tür auf nichts mehr auf.
#     Der Anschlag liegt bei spalt_unten, die Tür ist dafür 236 mm hoch.
# r10: Hintere Tür statt Rückwand, um die Katze von beiden Seiten
#     herauszuholen. Heckbrett mit Öffnung wie das Stirnbrett, gleiche Tür und
#     Führungen wie vorn, ohne Magnet. Riegel per Hand: je Seite ein
#     Steckbolzen durch Führung ins Heckbrett, oben = verriegelt, unten = hält
#     die offene Tür. Dach hinten in einer Nut, Boden hinten verlängert.
# r11: Jedes Teil ist eine eigene Komponente mit einem Körper, gruppiert in
#     Geruest_Spanplatte, Polycarbonat, Druckteile, Kaufteile und Referenz.
#     Schnitte über mehrere Teile werden je Teil angelegt. STEP-Export je Teil
#     optional (STEP_EXPORT). Geometrie dabei unverändert.
#     Außerdem Bohrung der Lichtschranken Ø 9 statt 8,5 mm: Der Zuschnitt-Shop
#     nimmt nur ganze Millimeter an, Ø 9 ist die übliche Durchgangsbohrung für
#     M8. Die übrigen Bestellmaße runden die x,5-mm-Lagen des Modells, siehe
#     docs/07.
# r12: Verschraubung Boden mit Stirn- und Heckbrett: je Wange neben der
#     Türöffnung eine Spax 4 x 50 von unten (Loch im Boden, Vorbohrung in der
#     Kante). Mehr passt nicht: außen liegt die Seitenwandnut, darüber die
#     unterste Schraube der Führungsschiene.
# r13: Bodenspule des Chip-Lesers (docs/08, sim/vergleich.py --boden): Kreisnut
#     für eine selbst gewickelte Ringspule in der Unterseite des Bodens, Mitte
#     vor der Napfmitte. Die Oberseite des Bodens bleibt unberührt. Dazu eine
#     flache Zuleitungsnut vom hinteren Scheitel der Kreisnut zur linken
#     Bodenkante. Die Spule ersetzt die Seitenantenne (jetzt ausgeblendet).
# --- Parallel zu r12/r13 entstanden im Zweig der Elektronik (PR #13) r12 bis
#     r18, ohne Bodenschrauben und Bodenspule:
# r12: Elektronik und Elektronikfächer (Schaltung docs/10): Gehäuse vorn auf
#     dem Dach mit Akkufach (NP-F-Akku, Klappe mit Scharnier und Magnet) und
#     Elektronikfach (Deckel mit Taster und Kippschalter AUTO/FUNK), auf zwei
#     Füßen in die Oberholme und ins Stirnbrett geschraubt. Kamerahaube mit
#     geneigter Kamera und zwei IR-Strahlern, Lesemodul-Gehäuse am linken
#     Oberholm, Türschranke T hinter der Tür, Kabelkanäle, Bohrlehre_Gehaeuse.
#     Neue Gruppe Elektronik für die Platzhalter. Neue Methode Bauer.prisma
#     für geneigte Teile.
# r13: Lichtschranke A startet die Videoaufnahme (Entscheidung 05.11.2026,
#     docs/10). Der Bericht prüft, dass die Kamera die Stelle von A sieht.
#     Geometrie unverändert.
# r14: Antennenhauben für Dach- und Seitenantenne (Stufe 1). Dach: Rahmen mit
#     Nut über der Wicklung, innen offen und schwebend, Querträger auf den
#     vorhandenen Dachschrauben, Stützen, Kabelarm zum Lesemodul-Gehäuse.
#     Seite: Haube in der Vertiefung, außen bündig, zwischen Boden und
#     Oberholm eingeklemmt, Kabelnut. Kein Metall, keine neuen Löcher im
#     Polycarbonat, kein Lüftungsloch zugedeckt.
# r15: Abdeckungen der Lichtschranken T, A und B auf beiden Seiten. Jede ist
#     zugleich das Röhrchen (Lichtkanal, Fassung für das 5-mm-Bauteil),
#     eine Strebe zwischen den Lochspalten klemmt sie zwischen Boden und
#     Oberholm, das Kabel läuft in ihrer Nut zum Kabelkanal. REF_LS_* sind
#     jetzt die Bauteile statt der Röhrchen, ls_rohr_d ist der Lichtkanal.
# r16: Schalter STUFE für die Antenne: 1 = Dach- und Seitenantenne mit Hauben
#     (wie bisher), 2 = Rahmenspule. Für Stufe 2 Spulenhalter: ein Ring um
#     den Kasten aus vier Trägern mit Nut für die Wicklung (nach hinten offen,
#     Zunge in der Vertiefung, mit Moosgummi eingeklemmt) und vier Deckeln
#     mit Feder, deren Stöße gegen die der Träger versetzt sind. Ohne
#     Schrauben und Metall. Kabelarm für die Spulenenden zum
#     Lesemodul-Gehäuse (dort ein Loch hinten), zwei Kufen unter dem Boden,
#     damit die Wicklung unten nicht trägt. Kabelkanäle an der Spule
#     unterbrochen, die Kabel von B laufen durch die Zunge. Wickelraum
#     rahmen_t x rahmen_w jetzt 3 x 3 mm statt 6 x 4.
# r17: Stoß der Führungsabschnitte nicht mehr an einem Loch: Bis Rev. 16 lag
#     er bei 243 mm, 0,25 mm über dem Loch der langen Schraube in den
#     Oberholm. Jetzt sucht das Skript die Stelle mit dem größten Abstand zu
#     dieser Schraube und den Stecklöchern (mind. fuehr_stoss_rand), mit den
#     Standardmaßen 250 mm. Abschnitte 250 und 236 mm statt 2 x 243.
# r18: Kamerahaube für die Arducam B0423 (IMX462, Platine 38 x 38 mm,
#     motorisierter IR-Sperrfilter, Objektiv M12) statt Camera Module 3. Die
#     Kamera sitzt hochkant (lange Bildseite längs der Falle), mit Filterblock
#     im Platzhalter. Haube bis x = 72 mm statt 43, die zwei Dachlöcher unter
#     ihr entfallen (dachloecher, auch im Zuschnitt). Kamerafach 42 mm mit Spalt
#     für das Flachbandkabel an der linken Wand, IR-Fächer 10 mm, IR-Strahler
#     als Platine mit zwei 5-mm-LEDs (ir_b, ir_d). Gehäuse 10 mm höher
#     (geh_luft 55 mm), damit die größere Kamera unter die Kopfplatte passt.
# r19: Beide Zweige zusammengeführt. Neu ist nur der Schalter BODENSPULE für
#     Stufe 1: True = Dachantenne und Bodenspule (Stand 12.11.2026), die
#     Seitenantenne bleibt ausgeblendet im Modell und ihre Haube entfällt;
#     False = Dach- und Seitenantenne mit Hauben wie in r14. Bohrung der
#     Lichtschranken Ø 9 wie in r11, die Abdeckungen aus r15 sitzen darüber.
# r20: Bodenspule Ø 160 statt 200 mm (Nutmitte, Fräszirkel 80 mm bis zur
#     Fräsermitte), Mitte unverändert 40 mm vor der Napfmitte. Startwert
#     39 statt 34 Windungen. Die Zuleitungsnut wandert mit dem hinteren
#     Scheitel 20 mm nach vorn.
# r21: Neuer Materialblock (27.11.2026, gleich in allen Skripten, cad/standardbloecke.py).
#     In Fusion fand der alte Block kein Material, alle Körper blieben Stahl (Napfstation
#     Rev. 20). Jetzt Suche mit englischen und deutschen Namen, Dichte auf den Tabellenwert
#     gestellt und am Körper nachgemessen, Probleme mit "!" oben im Validierungsbericht,
#     Material und Dichte je Körper. Geometrie unverändert, nichts neu drucken.
#     Rev. 20 (Bodenspule Ø 160 mm) entstand parallel in einem anderen Zweig und
#     ist hier noch nicht enthalten, deshalb folgt r21 auf r19.
# r22: Zweige zusammengeführt (29.11.2026): r20 (Bodenspule Ø 160) und r21 (Materialblock).
#     Geometrie wie r20.
# r23: Eingangsspule (02.12.2026, Entscheidung des Entwicklers nach eigenen Tests): nur
#     noch die gekaufte Rahmenantenne 35,5 x 36 cm (innen frei, 2 mm dick) direkt am
#     Eingang, im Stirnbrett versteckt. U-Nut es_nut_b x es_nut_t in der Rückseite des
#     Stirnbretts für die Seiten und den oberen Schenkel, Quernut im Boden unter dem
#     Stirnbrett für den unteren Schenkel (die Katze läuft durch die Spule). Die Nuten
#     schließen Abdeckleisten (Spulenleiste_) mit Silikon. Dafür innen_b 330 statt 250,
#     außen es_rand Holz neben der Spulennut (aussen_y folgt der Spule), Oberholm 62
#     statt 44 breit, Dach 32 statt 10 mm eingerückt (seine Nut bleibt vor der
#     Spulennut). Bodenschrauben außen neben der Spulennut, Führungsschrauben auf
#     Holmmitte und nicht in der Spulennut, Führungsschienen enden fuehr_rand hinter
#     ihren Schrauben statt an der Außenkante. Gehäusefüße L-förmig (die Oberholme liegen
#     jetzt neben dem Gehäuse). Lesemodul im Elektronikfach, Zuleitung aus der Nut
#     direkt hinein; Lesemodul-Gehäuse entfällt. Entfallen sind auch STUFE und
#     BODENSPULE mit Dach-, Seiten- und Bodenspule, Antennenhauben, Rahmenspule,
#     Spulenhaltern, Kufen und dem Ring innen.
# r24: Seitenwände mit Spiel (Vorgabe 02.12.2026: nicht ganz fest, damit sich eine Katze
#     in der Falle nicht verletzt). Nut 6 statt 5 mm breit (nut_spiel 2 mm, gleicher
#     Fräser 6 mm wie die Spulennut): je Seite 1 mm Luft, die Kante kann kippen, die Wand
#     liegt frei auf und gibt bei einem Stoß nach. Ein weiches Dichtband (sw_band) je
#     Seite am Plattenrand füllt die Luft, damit kein offener Spalt für Krallen bleibt;
#     kein Silikon, kein Kleber in diesen Nuten. Abdeckungen der Lichtschranken 1,5 statt
#     0,5 mm vor der Wand (sh_spalt), damit die Wand frei bleibt. Polycarbonat unverändert.
# r25: Dämpfer auf dem Anschlag (03.12.2026, Wunsch des Entwicklers): je Führung ein Stück
#     Moosgummi daempf_d am Schlitzende (Daempfer_*). Der Schlitz endet um daempf_min unter
#     spalt_unten, so bleibt unter der Tür auch beim Aufprall mit ganz zusammengedrücktem
#     Dämpfer spalt_unten frei; geschlossen steht sie auf anschlag_z = spalt_unten +
#     daempf_hub. Riegelstift und Magnethalter liegen um daempf_hub höher, die Tür bleibt
#     gleich hoch (kein neuer Zuschnitt). Schont Tür und Führung, macht das Zufallen leiser.
# r26: Dach in einer Nut mit Spiel (Vorgabe 03.12.2026: wie die Seitenwände). Keine
#     Schrauben mehr durchs Dach. An den Längsseiten bilden Oberholm (unten) und eine
#     aufgeschraubte Dachleiste aus Spanplatte (oben, Falz in der Unterseite) die Nut, vorn
#     und hinten die Nut im Stirn- und Heckbrett. Das Dach schwebt mittig, je Seite
#     nut_spiel / 2 Luft, oben und unten Dichtband (sw_band), dadurch liegt es 1 mm höher
#     (dach_z0). Die Dachleisten sind je Seite zweigeteilt, vorn, in der Mitte und hinten
#     bleibt eine Lücke dl_luecke für Regenwasser (sonst stünde das Dach als Wanne
#     zwischen Leisten, Stirn- und Heckbrett). Gehäusefüße stehen auf den Dachleisten
#     (fuss_x0 hinter der vorderen Lücke, Spax 4 x 45 durch Fuß und Leiste in den
#     Oberholm). Magnethalter und Riegel bleiben, wo sie waren: Die Tür bleibt 236 mm hoch,
#     das Dach behält seine Größe, verliert nur die Schraublöcher.
# r27: Abstand zur Eingangsspule (Vorgabe 04.12.2026: genug Abstand zwischen der Spule und
#     elektrischen oder magnetischen Bauteilen). Elektronikgehäuse mit Füßen, Klappe,
#     Kamerahaube und Lesemodul ans Heck, um die Mitte der Falle gedreht (Gedreht): ab 660 mm
#     hinter der Spule statt 20 mm. Hubmagnet ebenfalls ans Heck (Magnethalter am Heckbrett,
#     Entscheidung des Entwicklers: Schubstange aus GFK). Die Riegelstange aus GFK Ø 5 ersetzt
#     den Riegelstift aus Stahl und läuft in einem GFK-Rohr 8 x 6 über das Dach nach vorn.
#     Vorn hält die Riegelführung (PETG) die Stange und nimmt die Zuleitung der Eingangsspule
#     auf, die im zweiten Rohr nach hinten ins Gehäuse läuft (Kabelverschraubung im Boden statt
#     Loch in der Vorderwand). Vorn bleibt kein Metall. Dachlöcher unter Kamerahaube und
#     Magnethalter entfallen (3, alle hinten). Gehäuse ins Heckbrett geschraubt, Kabelkanäle
#     von der Türschranke T bis zu den Füßen hinten. Feld der Spule am Gehäuse im Bericht.
#     Magnethalter: seitlich offene Aussparungen im Stutzen, damit Kopf und Bit der
#     Schrauben ins Heckbrett von vorn durchgehen.

BAURAUM_MM = 256.0            # Bambu Lab A1
EPS = 1e-6                    # cm
G = 9.81                      # m/s²
ALPHA_PC = 65e-6              # Wärmedehnung Polycarbonat, 1/K
DACHLEISTE_TEILE = 2          # Dachleisten je Seite (Rev. 26), dazwischen und an den Enden Ablauflücken

# STEP-Export: True schreibt je Teil eine Datei (Dateiname = Teilname) und die
# ganze Falle nach EXPORT_ORDNER. Die REF_-Platzhalter bekommen keine eigene Datei.
STEP_EXPORT = False
EXPORT_ORDNER = os.path.expanduser('~/Desktop/FusionExport/' + SKRIPT_NAME)

# Gliederung im Browser: Gruppe -> Teile. Jedes Teil ist eine Komponente mit
# genau einem Körper. Einträge mit '_' am Ende sind Präfixe.
ELEKTRONIK_REF = ['REF_Akku_NPF', 'REF_Akkuplatte', 'REF_HAT_SIM7600', 'REF_Pi_Zero',
                  'REF_Lochraster', 'REF_ESP32_Board', 'REF_Wandler_5V', 'REF_Funkempfaenger',
                  'REF_LTE_Antenne', 'REF_Taster', 'REF_Kippschalter', 'REF_Kamera',
                  'REF_IR_LED_links', 'REF_IR_LED_rechts', 'REF_Lesemodul',
                  'REF_Kabelkanal_']
GRUPPEN = [
    ('Geruest_Spanplatte', ['Boden', 'Stirnbrett', 'Heckbrett', 'Oberholm_', 'Dachleiste_']),
    ('Polycarbonat',       ['Dach', 'Seitenwand_', 'Tuer', 'Tuer_hinten']),
    ('Druckteile',         ['Fuehrung_', 'Riegelfuehrung', 'Magnethalter', 'Gehaeuse_', 'Deckel_', 'Klappe_',
                            'Fuss_', 'Kamerahaube', 'Spulenleiste_', 'Abdeckung_LS_', 'Bohrlehre_']),
    ('Kaufteile',          ['Riegelstange', 'Rohr_', 'Steckbolzen_', 'Scharnierstift', 'Daempfer_']),
    ('Elektronik',         ELEKTRONIK_REF),
    ('Referenz',           ['REF_']),
]

# (Name, Ausdruck, Einheit, Kommentar). Kaufteilmaße sind Annahmen, bis das
# Teil gewählt und gemessen ist.
PARAMETER = [
    ('spiel_gleit', '0.2 mm', 'mm', 'Gleitpassung, diametral (Riegelstange in der Riegelführung)'),
    # Innenraum (Vorgabe)
    ('innen_l', '750 mm', 'mm', 'Innenlänge, Stirnbrett bis Heckbrett'),
    ('innen_b', '330 mm', 'mm', 'Innenbreite zwischen den Seitenwänden (Rev. 23: Platz für die Eingangsspule daneben)'),
    ('innen_h', '250 mm', 'mm', 'Innenhöhe, Boden bis Dach'),
    # Plattenmaterial
    ('span_d', '19 mm', 'mm', 'Spanplatte (16 oder 19 mm; für Schrauben in die Kante besser 19)'),
    ('pg_d',   '4 mm',  'mm', 'Polymerglas Seitenwände (Polycarbonat)'),
    ('dach_d', 'pg_d',  'mm', 'Dach (Polycarbonat)'),
    # Nuten für das Polycarbonat (in Plattenflächen, nie in Spanplattenkanten)
    ('nut_t',       '8 mm',   'mm', 'Nuttiefe'),
    ('nut_spiel',   '2 mm',   'mm', 'Nut breiter als die Platte (Nutbreite = Plattendicke + nut_spiel): je Seite 1 mm Spiel, die Seitenwand sitzt nicht fest (Rev. 24)'),
    ('nut_luft',    '1.5 mm', 'mm', 'Luft am Nutgrund je Seite, Wärmedehnung des Polycarbonats'),
    ('sw_band',     '1.5 mm', 'mm', 'Seitenwand: weiches Dichtband (Zellkautschuk) je Seite am Plattenrand, füllt das Spiel in der Nut, nur für den Bericht'),
    ('holm_b',      '62 mm',  'mm', 'Oberholm quer (Spanplattenstreifen, außen bündig), reicht 27 mm über die Seitenwandnut nach innen'),
    ('holm_h',      'span_d', 'mm', 'Oberholm hoch'),
    ('dach_einzug', '32 mm',  'mm', 'Dach endet so weit vor den Außenkanten; seine Nut im Stirnbrett bleibt vor der Spulennut'),
    # Dachleisten (Rev. 26): bilden mit dem Oberholm die Nut für die Längsseiten des Daches
    ('dl_ueber',    '15 mm',  'mm', 'Dachleiste: Lippe greift so weit über die Dachkante'),
    ('dl_h',        'span_d', 'mm', 'Dachleiste hoch (Spanplatte)'),
    ('dl_luecke',   '15 mm',  'mm', 'Lücke vor, zwischen und hinter den Dachleisten: dort läuft Regenwasser vom Dach ab'),
    # Öffnung, Tür und Führung
    ('oeffnung_b',      '190 mm', 'mm', 'Türöffnung breit'),
    ('oeffnung_h',      '220 mm', 'mm', 'Türöffnung hoch'),
    ('tuer_d',          '4 mm',   'mm', 'Tür (Polymerglas)'),
    ('tuer_spiel',      '1 mm',   'mm', 'Luft der Tür im Führungsschlitz (in Dickenrichtung)'),
    ('tuer_ueberlapp',  '12 mm',  'mm', 'Tür überdeckt die Öffnung seitlich je'),
    ('tuer_seitenluft', '2 mm',   'mm', 'Luft Türkante bis Schlitzgrund je Seite'),
    ('tuer_freiraum',   '10 mm',  'mm', 'gespannt: Türunterkante über der Öffnung'),
    # Führungsschienen (PETG, gedruckt) mit Schlitz für die Tür
    ('fuehr_wand_h',     '3 mm',  'mm', 'Führungsschiene: Wand zwischen Tür und Stirnbrett'),
    ('fuehr_wand_v',     '4 mm',  'mm', 'Führungsschiene: Wand vor der Tür, hält sie, wenn die Katze drückt'),
    ('fuehr_ueberlapp',  '12 mm', 'mm', 'Führungsschiene greift über die Türkante'),
    ('fuehr_rand',       '15 mm', 'mm', 'Führungsschiene reicht so weit über ihre Schrauben nach außen (Rev. 23: nicht mehr bis zur Außenkante)'),
    ('fuehr_schraub_rand', '20 mm', 'mm', 'erste Schraube vom Ende eines Abschnitts'),
    ('fuehr_stoss_rand', '5 mm',  'mm', 'Stoß zweier Abschnitte mindestens so weit vom Rand eines Lochs'),
    ('boden_vor',       '6 mm',   'mm', 'Boden ragt so weit vor die Führung. Keine Schwelle: Scherstelle für den Schwanz'),
    ('spalt_unten', '25 mm',  'mm', 'Tür zu: so viel bleibt mindestens unter ihr frei, auch wenn der Dämpfer beim Aufprall ganz zusammengedrückt ist. Nichts wird eingeklemmt, ISO 13854 Finger: 25 mm'),
    ('daempf_d',    '2 mm',   'mm', 'Dämpfer auf dem Anschlag in jeder Führung: Moosgummi (Zellkautschuk), unbelastet dick (Rev. 25)'),
    ('daempf_min',  '0.5 mm', 'mm', 'Dämpfer ganz zusammengedrückt beim Aufprall (Platzhalter, am gekauften Gummi messen)'),
    ('portal_reserve',  '20 mm',  'mm', 'Führung reicht so weit über die gespannte Tür'),
    # Riegel und Hubmagnet (Rev. 27: Riegelstange aus GFK, Hubmagnet am Heck)
    ('stift_d',          '5 mm',   'mm', 'Riegelstange Ø (GFK-Vollstab, Rev. 27; bis Rev. 26 Riegelstift aus Stahl)'),
    ('sperr_spalt',      '2.5 mm', 'mm', 'Tür zu: Luft Türoberkante bis Riegelstange (Aushebelsicherung)'),
    ('stift_vor',        '2 mm',   'mm', 'Spitze der Riegelstange steht gespannt so weit vor der Tür'),
    ('riegel_hub',       '10 mm',  'mm', 'Hub des Magneten (Annahme, Kaufteil noch offen)'),
    ('riegel_zug',       '0 mm',   'mm', 'STELLUNG Riegel: 0 = ausgefahren (stromlos), riegel_hub = gezogen'),
    # Magnethalter (PETG) auf dem Dach, an die Innenseite des Heckbretts geschraubt (Rev. 27),
    # in gedrehten Koordinaten (x ab dem Heckbrett nach vorn, siehe Gedreht)
    ('halter_d',         '6 mm',   'mm', 'Magnethalter: Wand am Heckbrett, Riegelführung: Wand am Stirnbrett'),
    ('halter_boden',     '3 mm',   'mm', 'Magnethalter: Boden unter dem Magneten'),
    ('halter_luft',      '0.5 mm', 'mm', 'Magnethalter und Riegelführung schweben so weit über dem ganz angehobenen Dach (Oberkante der Dachnut, Rev. 26)'),
    ('halter_rand',      '12 mm',  'mm', 'Magnethalter seitlich neben dem Magneten (dort die Schrauben)'),
    ('halter_oben',      '4 mm',   'mm', 'Wand am Heckbrett reicht so weit über den Magneten'),
    ('halter_hinten',    '4 mm',   'mm', 'Boden reicht so weit vor den Magneten (zur Tür hin)'),
    ('mag_luft',         '2 mm',   'mm', 'Luft Magnet bis Halterwand'),
    ('kupplung_l',       '20 mm',  'mm', 'Magnethalter: Raum vor dem Magneten für Ankerende, Kupplung (Gewindehülse, stellt die Länge ein) und Hub (Rev. 27)'),
    ('halter_stutzen',   '25 mm',  'mm', 'Magnethalter: Stutzen mit den Rohrsockeln, lang (x)'),
    ('spax_l_halter',    '20 mm',  'mm', 'Spax-Länge Riegelführung und Magnethalter in Stirn- bzw. Heckbrett: Die Spitze bleibt vor der Außenseite, dort läuft die Tür'),
    # Riegelführung vorn (PETG, Rev. 27): hält die Riegelstange und führt die Zuleitung der Eingangsspule ins Rohr
    ('rf_y',             '26 mm',  'mm', 'Riegelführung: halbe Breite (y)'),
    ('rf_rand',          '6 mm',   'mm', 'Riegelführung: Wand reicht so weit über die Spulennut oben (deckt den Austritt der Zuleitung)'),
    ('rf_kanal',         '4 mm',   'mm', 'Riegelführung: Kanal für die Zuleitung auf der Seite zum Stirnbrett, tief (x)'),
    ('rf_senk',          '10 mm',  'mm', 'Riegelführung: Senkung für Kopf und Bit der unteren Schrauben, von hinten durch den Block'),
    ('rf_schraube_dz',   '40 mm',  'mm', 'Riegelführung: obere Schrauben so weit unter der Spulennut oben (Edelstahl A2, Abstand zur Wicklung)'),
    # Schutzrohre über das Dach (Kaufteil, Rev. 27): eins für die Riegelstange, eins für die Zuleitung der Eingangsspule
    ('rohr_d',           '8 mm',   'mm', 'Schutzrohr GFK 8 x 6 (Drachenbau), außen'),
    ('rohr_wand',        '1 mm',   'mm', 'Schutzrohr Wandstärke'),
    ('rohr_abst',        '10 mm',  'mm', 'Rohr der Zuleitung über dem Rohr der Riegelstange (Mitte, senkrecht)'),
    ('rohr_sockel',      '12 mm',  'mm', 'Rohre stecken so tief in Riegelführung und Magnethalter'),
    ('rohr_luft',        '1 mm',   'mm', 'Rohr endet so weit vor dem Grund jedes Sockels: Es klemmt nicht, wenn sich Rohr und Holz verschieden dehnen'),
    ('rohr_spiel',       '0.4 mm', 'mm', 'Sockel weiter als das Rohr (diametral)'),
    # Hintere Tür: gleiche Tür und Führung wie vorn, Riegel per Hand
    ('steck_d',      '5 mm',  'mm', 'Steckbolzen Ø (Riegel der hinteren Tür, Stahl)'),
    ('steck_tief',   '8 mm',  'mm', 'Steckbolzen greift so tief ins Heckbrett (Sackloch)'),
    ('steck_kopf_d', '12 mm', 'mm', 'Kopf bzw. Ring des Steckbolzens'),
    ('steck_kopf_l', '4 mm',  'mm', 'Kopf außen vor der Führung'),
    ('schraube_loch',    '4.5 mm', 'mm', 'Durchgang Holzschraube 4 mm'),
    # Verschraubung (Spax; Seitenwände stecken in Nuten)
    ('spax_d',       '4 mm',   'mm', 'Spax Ø (Halbrund- oder Linsenkopf mit Unterlegscheibe)'),
    ('spax_l',       '25 mm',  'mm', 'Spax-Länge Führungsschienen'),
    ('spax_l_leiste', '35 mm', 'mm', 'Spax-Länge Dachleisten in die Oberholme (Senkkopf, Rev. 26)'),
    ('spax_l_boden', '50 mm',  'mm', 'Spax-Länge Boden von unten in Stirn- und Heckbrett (Senkkopf)'),
    ('vorbohr_kante', '2.5 mm', 'mm', 'Vorbohrung in der Spanplattenkante'),
    ('schraub_abst', '150 mm', 'mm', 'größter Schraubenabstand'),
    ('schraub_rand', '30 mm',  'mm', 'erste Schraube vom Ende des Trägers'),
    ('mag_l',            '30 mm',  'mm', 'Hubmagnet Länge in Stiftrichtung (Platzhalter)'),
    ('mag_b',            '20 mm',  'mm', 'Hubmagnet Breite (Platzhalter)'),
    ('mag_h',            '16 mm',  'mm', 'Hubmagnet Höhe (Platzhalter)'),
    # Chip-Leser: Napf nur als Referenz
    ('napf_d',        '120 mm', 'mm', 'Futternapf Ø (Kunststoff oder Keramik, kein Metall)'),
    ('napf_h',        '45 mm',  'mm', 'Futternapf Höhe'),
    ('napf_abst',     '70 mm',  'mm', 'Napfmitte vor dem Heckbrett (Annahme der Simulation)'),
    # Eingangsspule (Rev. 23): gekaufte Rahmenantenne im Stirnbrett, die Katze läuft hindurch
    ('es_b',          '355 mm', 'mm', 'Eingangsspule innen frei, quer (y). Gemessen 35,5 x 36 cm: welche Seite quer liegt, vor dem Fräsen prüfen'),
    ('es_h',          '360 mm', 'mm', 'Eingangsspule innen frei, hoch (z)'),
    ('es_dicke',      '2 mm',   'mm', 'Wicklung dick, quer zur Spulenebene (gemessen 2 mm)'),
    ('es_band',       '3 mm',   'mm', 'Wicklung breit in der Spulenebene (Platzhalter, messen)'),
    ('es_nut_b',      '6 mm',   'mm', 'Spulennut breit (Fräser 6 mm), Wicklung mittig darin'),
    ('es_nut_t',      '8 mm',   'mm', 'Spulennut im Stirnbrett tief (Rückseite), die Wicklung liegt am Nutgrund'),
    ('es_boden_t',    '11 mm',  'mm', 'Quernut im Boden tief: die Wicklung kreuzt dort unter dem Polycarbonat der Seitenwände'),
    ('es_rand',       '18 mm',  'mm', 'Holz außen neben der Spulennut, dort sitzen die Bodenschrauben'),
    ('es_leiste_luft', '0.5 mm', 'mm', 'Abdeckleiste: Luft über der Wicklung'),
    ('es_leiste_spiel', '0.3 mm', 'mm', 'Abdeckleiste schmaler als die Nut, je Seite (in Silikon gesetzt)'),
    ('es_leiste_stoss', '1 mm', 'mm', 'Fuge zwischen zwei Abdeckleisten'),
    ('es_zul_y',      '4 mm',   'mm', 'Zuleitung: verlässt die Nut oben bei diesem y, Kanal in der Riegelführung, Rohr über das Dach (Rev. 27)'),
    ('es_zul_d',      '8 mm',   'mm', 'Zuleitung: Kanal in der Riegelführung breit'),
    ('es_zul_luecke', '12 mm',  'mm', 'Zuleitung: Lücke zwischen den oberen Abdeckleisten'),
    # Lichtschranken A (Eingang) und B (Napf), Sender und Empfänger außen
    ('ls_abst',   '100 mm', 'mm', 'Lichtschranke B vor dem Heckbrett'),
    ('ls_a_x',    '175 mm', 'mm', 'Lichtschranke A hinter dem Stirnbrett, startet die Videoaufnahme (docs/10)'),
    ('ls_z',      '100 mm', 'mm', 'Lichtschranken A und B über Boden'),
    ('ls_loch',   '9 mm',   'mm', 'Bohrung für die M8-Fassung (Zuschnitt-Shop bohrt nur ganze mm)'),
    ('ls_rohr_d', '5 mm',   'mm', 'Lichtkanal Ø im Röhrchen (Abdeckung der Lichtschranke, ab Rev. 15)'),
    ('ls_rohr_l', '30 mm',  'mm', 'Röhrchen Länge: Lichtkanal und Bauteil, das Bauteil sitzt am äußeren Ende'),
    ('ls_bauteil_d', '5.8 mm', 'mm', 'IR-LED bzw. Fototransistor 5 mm, Ø mit Kragen'),
    ('ls_bauteil_l', '8.7 mm', 'mm', 'IR-LED bzw. Fototransistor, Länge ohne Beinchen'),
    # Lüftung in Seitenwänden und Dach (beim Skriptlauf verteilt)
    ('lueft_d',           '10 mm', 'mm', 'Lüftungsloch Ø, höchstens 30 mm; bei ca. 10 mm passt keine Pfote durch'),
    ('lueft_raster',      '50 mm', 'mm', 'Lochabstand längs (Seitenwände und Dach)'),
    ('lueft_raster_quer', '40 mm', 'mm', 'Lochabstand quer im Dach'),
    ('lueft_rand',        '8 mm',  'mm', 'Lochrand mindestens so weit von den Oberholmen'),
    ('lueft_z1',          '30 mm', 'mm', 'untere Lochreihe in den Seitenwänden über Boden'),
    # Elektronik auf dem Dach (Rev. 12, Schaltung docs/10). Kaufteilmaße sind
    # Platzhalter, bis die Teile da sind und gemessen wurden.
    ('geh_l',           '90 mm',   'mm', 'Elektronikgehäuse längs (x): liegt am Heckbrett an (Rev. 27), endet vor der zweiten Lochspalte im Dach'),
    ('geh_b',           '250 mm',  'mm', 'Elektronikgehäuse quer (y), passt auf den A1'),
    ('geh_h',           '130 mm',  'mm', 'Elektronikgehäuse hoch, ohne Deckel'),
    ('geh_luft',        '55 mm',   'mm', 'Gehäuseboden über dem Dach: Luft über den Lüftungslöchern, darunter Magnethalter, Rohre und Kamerahaube'),
    ('geh_wand',        '3 mm',    'mm', 'Wand- und Bodenstärke Elektronikgehäuse'),
    ('trenn_y',         '40 mm',   'mm', 'Mitte der Trennwand (y): links das Akkufach, rechts das Elektronikfach'),
    ('trenn_d',         '6 mm',    'mm', 'Trennwand, trägt Deckel und Klappe je zur Hälfte'),
    ('deckel_d',        '4 mm',    'mm', 'Deckel Elektronikfach und Klappe Akkufach'),
    ('deckel_spalt',    '1 mm',    'mm', 'Fuge zwischen Deckel und Klappe über der Trennwand'),
    ('dom_a',           '9 mm',    'mm', 'Schraubdom in den Ecken des Elektronikfachs, Kantenlänge'),
    ('m3_einsatz',      '4 mm',    'mm', 'Bohrung für Gewindeeinsatz M3 (ruthex, Datenblatt prüfen)'),
    ('m3_tief',         '7 mm',    'mm', 'Sackloch für Gewindeeinsatz M3'),
    ('m3_loch',         '3.4 mm',  'mm', 'Durchgang M3'),
    ('m4_einsatz',      '5.6 mm',  'mm', 'Bohrung für Gewindeeinsatz M4'),
    ('m4_tief',         '10 mm',   'mm', 'Sackloch für Gewindeeinsatz M4'),
    ('m4_loch',         '4.5 mm',  'mm', 'Durchgang M4'),
    ('verschr_loch',    '12.5 mm', 'mm', 'Kabelverschraubung M12 (Kabel 3–6,5 mm) und Druckausgleich M12'),
    ('fuss_x0',         '20 mm',   'mm', 'Füße (x ab dem Heckbrett), vor der hinteren Lücke der Dachleisten (Rev. 26)'),
    ('fuss_steg',       '10 mm',   'mm', 'Fuß: Boden unter dem Schraubenkopf (Spax durch Fuß und Dachleiste in den Oberholm)'),
    ('fuss_senk',       '10 mm',   'mm', 'Fuß: Senkung für Schraubenkopf und Bit'),
    ('fuss_unter',      '25 mm',   'mm', 'Fuß: Arm reicht so weit unter das Gehäuse (Rev. 23: die Oberholme liegen neben dem Gehäuse)'),
    ('fuss_arm',        '15 mm',   'mm', 'Fuß: Arm unter dem Gehäuse hoch, schwebt über den Dachlöchern'),
    ('spax_l_fuss',     '45 mm',   'mm', 'Spax-Länge Fuß durch die Dachleiste in den Oberholm (ersetzt dort deren Schraube)'),
    ('stirn_schraube_z', '25 mm',  'mm', 'Schrauben Gehäuse ins Heckbrett (Rev. 27): so weit unter der Gehäuseoberkante'),
    ('spax_l_stirn',    '16 mm',   'mm', 'Spax-Länge Gehäuse ins Heckbrett: Die Spitze bleibt vor der Außenseite, dort läuft die hintere Tür'),
    # Klappe des Akkufachs: Scharnier am Heckbrett, geöffnet lehnt sie daran. Griff zur Tür hin
    ('sch_d',           '8 mm',    'mm', 'Scharnier: Außen-Ø der Gelenkaugen'),
    ('sch_stift',       '3 mm',    'mm', 'Scharnierstift Ø (Edelstahl oder Messing)'),
    ('sch_spiel',       '1 mm',    'mm', 'Luft zwischen den Gelenkaugen und zur Gehäusewand'),
    ('sch_auge',        '12 mm',   'mm', 'Länge der Gelenkaugen am Gehäuse, je Seite'),
    ('klappe_griff',    '6 mm',    'mm', 'Klappe steht hinten so weit über (Griff)'),
    ('klappe_schuerze', '10 mm',   'mm', 'Regenschürze der Klappe an der linken Stirnseite'),
    ('magnet_d',        '6.2 mm',  'mm', 'Tasche für Neodym-Magnet 6 x 3, hält die Klappe zu'),
    ('magnet_t',        '3.2 mm',  'mm', 'Tiefe der Magnettasche'),
    # Akku: Kamera-Akku NP-F auf einer Akkuplatte, senkrecht im Akkufach
    ('akku_b',          '38.2 mm', 'mm', 'NP-F-Akku breit (Sony-Format)'),
    ('akku_l',          '70.6 mm', 'mm', 'NP-F-Akku lang, Schieberichtung (senkrecht eingesetzt)'),
    ('akku_h',          '51 mm',   'mm', 'NP-F-Akku dick: NP-F550 20,5, NP-F750 38,5, NP-F970 51 (größter)'),
    ('platte_b',        '58 mm',   'mm', 'Akkuplatte breit (Platzhalter, messen)'),
    ('platte_l',        '75 mm',   'mm', 'Akkuplatte lang (Platzhalter, messen)'),
    ('platte_d',        '18 mm',   'mm', 'Akkuplatte dick (Platzhalter, messen)'),
    ('platte_z',        '10 mm',   'mm', 'Akkuplatte über dem Boden des Akkufachs'),
    ('akku_griff',      '30 mm',   'mm', 'mindestens frei über dem Akku zum Greifen'),
    # Platinen im Elektronikfach (Platzhalter, nur zur Kontrolle der Lage)
    ('hat_l',           '65 mm',   'mm', 'SIM7600G-H-HAT lang (Waveshare 65 x 56,5)'),
    ('hat_b',           '56.5 mm', 'mm', 'SIM7600G-H-HAT breit'),
    ('hat_h',           '15 mm',   'mm', 'SIM7600G-H-HAT hoch mit Buchsenleiste (Platzhalter)'),
    ('pi_l',            '65 mm',   'mm', 'Pi Zero 2 W lang (65 x 30)'),
    ('pi_b',            '30 mm',   'mm', 'Pi Zero 2 W breit'),
    ('pi_h',            '6 mm',    'mm', 'Pi Zero 2 W hoch ohne Stiftleiste'),
    ('bolzen_h',        '8 mm',    'mm', 'Abstandsbolzen unter Pi und HAT'),
    ('raster_l',        '70 mm',   'mm', 'Lochrasterplatine längs (x)'),
    ('raster_b',        '90 mm',   'mm', 'Lochrasterplatine quer (y)'),
    ('raster_z',        '38 mm',   'mm', 'Lochrasterplatine über dem Gehäuseboden, zweite Ebene über Pi und HAT'),
    ('esp_l',           '58 mm',   'mm', 'ESP32-S3-Board (NULA DeepSleep) lang (Platzhalter, messen)'),
    ('esp_b',           '28 mm',   'mm', 'ESP32-S3-Board breit (Platzhalter, messen)'),
    ('esp_h',           '12 mm',   'mm', 'ESP32-S3-Board mit Buchsenleisten hoch (Platzhalter)'),
    ('wandler_l',       '23 mm',   'mm', 'Step-down 5 V (Pololu D36V28F5) lang (Platzhalter)'),
    ('wandler_b',       '20.3 mm', 'mm', 'Step-down 5 V breit (Platzhalter)'),
    ('funk_l',          '32 mm',   'mm', 'Funkempfänger 433 MHz (RX480E-4) lang (Platzhalter)'),
    ('funk_b',          '13 mm',   'mm', 'Funkempfänger breit (Platzhalter)'),
    ('lte_l',           '100 mm',  'mm', 'LTE-Flachantenne lang, innen an der Rückwand (Platzhalter)'),
    ('lte_b',           '20 mm',   'mm', 'LTE-Flachantenne breit'),
    # Bedienung auf dem Deckel: Taster mit Leuchtring und Kippschalter AUTO/FUNK
    ('bedien_x',        '45 mm',   'mm', 'Taster und Kippschalter: Mitte (x)'),
    ('taster_y',        '15 mm',   'mm', 'Taster mit Leuchtring: Mitte (y), neben der Klappe'),
    ('taster_loch',     '16 mm',   'mm', 'Taster mit Leuchtring, Einbau-Ø (Platzhalter)'),
    ('taster_tief',     '32 mm',   'mm', 'Taster: Einbautiefe unter dem Deckel (Platzhalter)'),
    ('kipp_y',          '-12 mm',  'mm', 'Kippschalter AUTO/FUNK: Mitte (y)'),
    ('kipp_loch',       '6.5 mm',  'mm', 'Kippschalter mit Schutzkappe, Gewinde M6 (Platzhalter)'),
    # Kamerahaube unter dem Gehäuse (Rev. 18: Arducam B0423 mit IMX462, hochkant;
    # IR-LEDs 940 nm). Kameramaße sind Platzhalter, bis die Kamera da ist.
    ('kam_x0',          '1 mm',    'mm', 'Kamerahaube am Heckbrett (x ab dem Heckbrett)'),
    ('kam_x1',          '72 mm',   'mm', 'Kamerahaube zur Tür hin (x ab dem Heckbrett); die Dachlöcher unter ihr entfallen'),
    ('kam_y1',          '-26 mm',  'mm', 'Kamerahaube zur Mitte hin (y), neben dem Magnethalter'),
    ('kam_fach',        '42 mm',   'mm', 'Kamerafach quer: Platine und Spalt für das Flachbandkabel'),
    ('ir_fach',         '10 mm',   'mm', 'IR-Fach quer, je eins links und rechts der Kamera'),
    ('kam_wand',        '2 mm',    'mm', 'Wände der Kamerahaube, bis aufs Dach: keine Spiegelung der IR-LEDs'),
    ('kam_deckel',      '8 mm',    'mm', 'Kopfplatte der Kamerahaube (Gewindeeinsätze M3)'),
    ('kam_dicht',       '2 mm',    'mm', 'Spalt Kamerahaube–Dach für Moosgummi gegen Streulicht'),
    ('kam_neigung',     '45 deg',  'deg', 'Kamera und IR-Strahler zur Tür hin geneigt (0 = senkrecht nach unten); Lage beim Skriptlauf fest'),
    ('kam_ox',          '41 mm',   'mm', 'Mitte der Objektivfront (x ab dem Heckbrett): näher am Heckbrett sieht die Kamera weiter nach vorn'),
    ('kam_luft',        '1 mm',    'mm', 'tiefste Stelle von Kamera und IR-Strahlern über dem Dach'),
    ('kam_pl',          '38 mm',   'mm', 'Kamera: Platine in der Neigungsebene (B0423: 38 x 38)'),
    ('kam_pb',          '38 mm',   'mm', 'Kamera: Platine quer'),
    ('kam_pd',          '3 mm',    'mm', 'Kamera: Platine mit Bauteilen (Platzhalter)'),
    ('kam_fb',          '30 mm',   'mm', 'Kamera: Block des IR-Sperrfilters mit Motor, Kantenlänge (Platzhalter)'),
    ('kam_fh',          '11 mm',   'mm', 'Kamera: Gesamthöhe Platine und Filterblock (Platzhalter)'),
    ('kam_ob',          '15 mm',   'mm', 'Kamera: Objektivhalter M12 mit Objektiv, Kantenlänge (Platzhalter)'),
    ('kam_oh',          '27 mm',   'mm', 'Kamera: Gesamthöhe Platine, Filterblock und Objektiv (Platzhalter)'),
    ('kam_halter_abst', '3 mm',    'mm', 'Halteplatte hinter der Platine (M2-Abstandshülsen)'),
    ('kam_halter_d',    '3 mm',    'mm', 'Halteplatte dick'),
    ('kam_kabel',       '2 mm',    'mm', 'Spalt zwischen Halteplatte und linker Fachwand für das Flachbandkabel'),
    ('ir_l',            '14 mm',   'mm', 'IR-Strahler: Platine mit zwei 5-mm-LEDs in der Neigungsebene (Platzhalter)'),
    ('ir_b',            '8 mm',    'mm', 'IR-Strahler: Platine quer (Platzhalter)'),
    ('ir_d',            '10.5 mm', 'mm', 'IR-Strahler: Platine mit LEDs hoch, TSAL6400 8,7 mm (Platzhalter)'),
    # Lesemodul im Elektronikfach (Rev. 23), Typ und Maße noch offen
    ('mod_l',           '36 mm',   'mm', 'Lesemodul lang (Platzhalter, Typ unbekannt; WL-134 35 x 36)'),
    ('mod_b',           '36 mm',   'mm', 'Lesemodul breit (Platzhalter)'),
    ('mod_h',           '12 mm',   'mm', 'Lesemodul hoch (Platzhalter)'),
    ('mod_bolzen',      '18 mm',   'mm', 'Lesemodul liegt auf Abstandsbolzen so weit über dem Gehäuseboden, über den Muttern der Kabelverschraubungen'),
    # Türschranke T und Kabelkanäle
    ('ls_t_x',          '25 mm',   'mm', 'Türschranke T hinter dem Stirnbrett (docs/10: 3–5 cm hinter der geschlossenen Tür)'),
    ('ls_t_z',          '80 mm',   'mm', 'Türschranke T über Boden (docs/10: 5–10 cm)'),
    ('kanal_b',         '15 mm',   'mm', 'Kabelkanal hoch (selbstklebend, außen an den Oberholmen, von der Türschranke T bis zum Gehäuse hinten)'),
    ('kanal_t',         '12 mm',   'mm', 'Kabelkanal tief'),
    # Abdeckungen der Lichtschranken: Luft zur Seitenwand und Klemmung mit Moosgummi
    ('sh_spalt',        '1.5 mm',  'mm', 'Abdeckung Lichtschranke: Luft zur Seitenwand, mehr als ihr Spiel in der Nut (Rev. 24)'),
    ('sh_klemm',        '1 mm',    'mm', 'Abdeckung Lichtschranke: Luft an den Strebenenden für Moosgummi'),
    ('lsh_b',           '24 mm',   'mm', 'Abdeckung Lichtschranke: Gehäuse um das Röhrchen, breit und hoch'),
    ('lsh_hinten',      '4 mm',    'mm', 'Abdeckung Lichtschranke: Raum hinter dem Bauteil für Beinchen und Kabel'),
    ('lsh_wand',        '3 mm',    'mm', 'Abdeckung Lichtschranke: Rückwand'),
    ('lsh_spiel',       '0.4 mm',  'mm', 'Abdeckung Lichtschranke: Bauteil in der Fassung (Montagespiel)'),
    ('lsh_strebe_b',    '10 mm',   'mm', 'Abdeckung Lichtschranke: Strebe breit'),
    ('lsh_kabel',       '4 mm',    'mm', 'Abdeckung Lichtschranke: Kabelnut breit und tief'),
]

# Abgeleitete Größen – nicht direkt ändern, sie folgen den Parametern oben.
ABGELEITET = [
    # Eingangsspule (Rev. 23): Wicklung am Grund der Nut im Stirnbrett, unten auf dem Grund der Quernut im Boden
    ('es_x0',            '-es_nut_t',                       'Eingangsspule vorn (x) = Grund der Spulennut im Stirnbrett'),
    ('es_x1',            'es_x0 + es_dicke',                'Eingangsspule hinten (x)'),
    ('es_xm',            '(es_x0 + es_x1) / 2',             'Spulenebene (x)'),
    ('es_yi',            'es_b / 2',                        'Eingangsspule innen (|y|)'),
    ('es_ya',            'es_yi + es_band',                 'Eingangsspule außen (|y|)'),
    ('es_z0',            '-es_boden_t',                     'Eingangsspule Unterkante (z), auf dem Grund der Quernut'),
    ('es_zi0',           'es_z0 + es_band',                 'Öffnung der Spule unten (z)'),
    ('es_zi1',           'es_zi0 + es_h',                   'Öffnung der Spule oben (z)'),
    ('es_z1',            'es_zi1 + es_band',                'Eingangsspule Oberkante (z)'),
    ('es_spiel',         '(es_nut_b - es_band) / 2',        'Luft der Wicklung in der Nut je Seite (in der Spulenebene)'),
    ('es_ny0',           'es_yi - es_spiel',                'Spulennut seitlich, innen (|y|)'),
    ('es_ny1',           'es_ya + es_spiel',                'Spulennut seitlich, außen (|y|)'),
    ('es_nz0',           'es_zi1 - es_spiel',               'Spulennut oben, Unterkante (z)'),
    ('es_nz1',           'es_z1 + es_spiel',                'Spulennut oben, Oberkante (z)'),
    ('es_bx0',           'es_xm - es_nut_b / 2',            'Quernut im Boden vorn (x), unter dem Stirnbrett'),
    ('es_bx1',           'es_xm + es_nut_b / 2',            'Quernut im Boden hinten (x)'),
    ('es_lx0',           'es_x1 + es_leiste_luft',          'Abdeckleisten im Stirnbrett vorn (x)'),
    ('es_lz0',           'es_zi0 + es_leiste_luft',         'Abdeckleisten im Boden unten (z)'),
    ('boden_schraube_y', 'es_ny1 + es_rand / 2',            'Bodenschrauben (y): mitten im Holz außen neben der Spulennut'),
    ('spalt_d',          'tuer_d + tuer_spiel',             'Breite des Schlitzes in den Führungsschienen'),
    ('x_schlitz_h',      '-span_d - fuehr_wand_h',          'Schlitz hinten (x)'),
    ('tuer_x1',          'x_schlitz_h - tuer_spiel / 2',    'Tür hinten (x)'),
    ('tuer_x0',          'tuer_x1 - tuer_d',                'Tür vorne (x)'),
    ('x_schlitz_v',      'tuer_x0 - tuer_spiel / 2',        'Schlitz vorn (x)'),
    ('x_fuehr',          'x_schlitz_v - fuehr_wand_v',      'Vorderseite Führungsschienen (x)'),
    ('x_vorn',           'x_fuehr - boden_vor',             'Vorderkante Boden = vorderste Stelle (x)'),
    ('x_hinten',         'innen_l - x_vorn',                'Hinterkante Boden = hinterste Stelle (x), gespiegelt'),
    ('tuer_b',           'oeffnung_b + 2 * tuer_ueberlapp', 'Türbreite'),
    ('tuer_offen_unten', 'oeffnung_h + tuer_freiraum',      'gespannt: Türunterkante (z)'),
    ('dach_z0',          'innen_h + nut_spiel / 2',         'Unterseite Dach (z): schwebt mittig in der Nut, unten und oben Dichtband (Rev. 26)'),
    ('dach_oben',        'dach_z0 + dach_d',                'Oberseite Dach (z)'),
    ('dach_nut_z1',      'dach_oben + nut_spiel / 2',       'Oberkante der Dachnut (z): so hoch kommt das Dach, wenn es ganz angehoben wird'),
    ('daempf_hub',       'daempf_d - daempf_min',           'so weit federt der Dämpfer ein; um so viel stehen Tür (zu), Riegel und Magnethalter höher'),
    ('schlitz_unten',    'spalt_unten - daempf_min',        'Ende des Schlitzes in der Führung (z), darauf klebt der Dämpfer'),
    ('halter_z0',        'dach_nut_z1 + halter_luft',       'Unterseite Magnethalter und Riegelführung (z), über dem ganz angehobenen Dach; gleiche Lage wie Rev. 25, die Tür bleibt gleich hoch'),
    ('stift_z',          'halter_z0 + halter_boden + mag_h / 2', 'Riegelachse (z), über dem Dach'),
    ('loch_h',           'stift_z - tuer_offen_unten',      'Riegelloch über der Türunterkante'),
    ('anschlag_z',       'schlitz_unten + daempf_d',        'Türunterkante bei geschlossener Tür, auf dem unbelasteten Dämpfer (z)'),
    ('tuer_h',           'stift_z - stift_d / 2 - sperr_spalt - anschlag_z',
                         'Türhöhe: zu (auf dem Anschlag) liegt die Oberkante sperr_spalt unter der Riegelstange'),
    ('portal_h',         'tuer_offen_unten + tuer_h + portal_reserve', 'Oberkante Stirnbrett und Führung (z)'),
    ('pg_aussen',        'innen_b / 2 + pg_d',              'Außenseite Seitenwand (y)'),
    ('nut_y0',           'innen_b / 2 - nut_spiel / 2',     'Nut für die Seitenwand, innen (y)'),
    ('nut_y1',           'pg_aussen + nut_spiel / 2',       'Nut für die Seitenwand, außen (y)'),
    ('aussen_y',         'es_ny1 + es_rand',                'Außenseite Boden, Stirnbrett, Heckbrett, Oberholme (y): es_rand Holz neben der Spulennut'),
    ('holm_y0',          'aussen_y - holm_b',               'Innenkante Oberholm (y)'),
    ('holm_z0',          'innen_h - holm_h',                'Unterseite Oberholm (z)'),
    ('sw_rand',          'nut_t - nut_luft',                'so tief steckt das Polycarbonat in der Nut'),
    ('sw_z1',            'holm_z0 + sw_rand',               'Oberkante Seitenwand (z), in der Nut des Oberholms'),
    ('dach_y',           'aussen_y - dach_einzug',          'halbe Dachbreite (y)'),
    ('dach_x1',          'innen_l + sw_rand',               'Hinterkante Dach (x), in der Nut des Heckbretts'),
    ('dl_y0',            'dach_y - dl_ueber',               'Dachleiste innen (|y|), ihre Lippe liegt über dem Dach'),
    ('dl_z1',            'innen_h + dl_h',                  'Oberseite Dachleisten (z)'),
    ('dl_falz_y',        'dach_y + nut_luft',               'Falz in der Dachleiste bis hier (|y|): Luft am Grund wie in den Nuten'),
    ('dl_schraube_y',    '(dl_falz_y + aussen_y) / 2',      'Schrauben der Dachleisten (|y|): mitten im Holz neben dem Falz'),
    ('dl_l',             '(innen_l - {} * dl_luecke) / {}'.format(DACHLEISTE_TEILE + 1, DACHLEISTE_TEILE),
                         'Länge einer Dachleiste (x)'),
    ('schlitz_y',        'tuer_b / 2 + tuer_seitenluft',    'Schlitzgrund in der Führungsschiene (y)'),
    ('fuehr_y0',         'tuer_b / 2 - fuehr_ueberlapp',    'Innenkante Führungsschiene (y)'),
    ('schraube_y',       '(holm_y0 + nut_y0) / 2',          'Schrauben der Führungsschienen (y), auf Holmmitte innen: die lange trifft den Oberholm'),
    ('fuehr_y1',         'schraube_y + fuehr_rand',         'Außenkante Führungsschiene (y)'),
    ('mag_x0',           'halter_d + mag_luft',             'Magnet am Heckbrett (x ab dem Heckbrett, Rev. 27)'),
    ('halter_x1',        'mag_x0 + mag_l + halter_hinten',  'Magnethalter: Ende des Bodens unter dem Magneten (x ab dem Heckbrett); Riegelführung vorn gleich lang'),
    ('halter_x2',        'halter_x1 + kupplung_l + halter_stutzen', 'Magnethalter mit Stutzen, Länge (x ab dem Heckbrett)'),
    ('halter_y',         'mag_b / 2 + halter_rand',         'halbe Breite Magnethalter (y)'),
    ('halter_schraube_y', 'mag_b / 2 + halter_rand / 2',    'Schrauben Magnethalter und Riegelführung in Heck- bzw. Stirnbrett (y)'),
    ('rf_x1',            'halter_x1',                       'Riegelführung hinten (x): endet vor der ersten Lochspalte im Dach'),
    ('rf_z1',            'es_nz1 + rf_rand',                'Oberkante der Wand der Riegelführung (z), über der Spulennut oben'),
    ('rf_schraube_z',    'es_nz0 - rf_schraube_dz',         'obere Schrauben der Riegelführung (z)'),
    ('kabel_z',          'stift_z + rohr_abst',             'Rohr der Zuleitung (z), über dem Rohr der Riegelstange'),
    ('rohr_z1',          'kabel_z + rohr_d / 2 + 3 mm',     'Oberkante Block der Riegelführung und Stutzen des Magnethalters (z)'),
    ('rohr_x0',          'rf_x1 - rohr_sockel + rohr_luft', 'Rohre vorn (x), in der Riegelführung'),
    ('rohr_x1',          'innen_l - halter_x2 + rohr_sockel - rohr_luft', 'Rohre hinten (x), im Stutzen des Magnethalters'),
    ('stift_spitze',     'tuer_x0 - stift_vor + riegel_zug', 'Spitze der Riegelstange (x), folgt riegel_zug'),
    ('stift_hinten',     'innen_l - mag_x0 - mag_l / 2 + riegel_zug', 'Ende der Riegelstange im Hubmagneten am Heck (x), folgt riegel_zug'),
    ('riegel_hub_min',   'stift_vor + tuer_d + 1 mm',       'nötiger Magnethub: Spitze hinter die Tür (1 mm Reserve)'),
    ('steck_y',          '(fuehr_y0 + tuer_b / 2) / 2',     'Steckbolzen (y), mitten über der Türecke im Schlitz'),
    ('steck_offen_z',    'tuer_offen_unten - steck_d / 2',  'Steckbolzen unter der angehobenen hinteren Tür (z)'),
    ('napf_x',           'innen_l - napf_abst',             'Napfmitte (x)'),
    ('ls_x',             'innen_l - ls_abst',               'Lichtschranke B (x)'),
    ('lueft_z2',         'holm_z0 - lueft_rand - lueft_d / 2',
                         'obere Lochreihe der Seitenwände (z), unter den Oberholmen'),
    ('lueft_y',          'holm_y0 - lueft_rand - lueft_d / 2',
                         'Dachlöcher höchstens bis ±lueft_y (zwischen den Oberholmen)'),
    # Elektronik (Rev. 12)
    ('geh_x1',      'geh_l',                        'Elektronikgehäuse zur Tür hin (x ab dem Heckbrett), es liegt am Heckbrett an'),
    ('geh_y',       'geh_b / 2',                    'halbe Breite Elektronikgehäuse (y)'),
    ('geh_z0',      'dach_oben + geh_luft',         'Unterseite Elektronikgehäuse (z)'),
    ('geh_z1',      'geh_z0 + geh_h',               'Oberkante Elektronikgehäuse ohne Deckel (z)'),
    ('geh_boden_z', 'geh_z0 + geh_wand',            'Boden innen im Elektronikgehäuse (z)'),
    ('elek_y1',     'trenn_y - trenn_d / 2',        'Elektronikfach innen links (y), an der Trennwand'),
    ('akku_y0',     'trenn_y + trenn_d / 2',        'Akkufach innen rechts (y), an der Trennwand'),
    ('fuss_x1',     'geh_x1 - fuss_x0',             'Füße zur Tür hin (x ab dem Heckbrett)'),
    ('fuss_y0',     'dl_y0 + 1 mm',                 'Fuß innen (|y|): steht auf der Dachleiste (Rev. 26)'),
    ('fuss_y1',     'aussen_y - 1 mm',              'Fuß außen (|y|), vor der Außenkante'),
    ('fuss_ya',     'geh_y - fuss_unter',           'Arm des Fußes innen (|y|), unter dem Gehäuse'),
    ('fuss_ey',     'geh_y - fuss_unter / 2',       'Gewindeeinsätze M4 in den Armen der Füße (|y|), unter dem Gehäuseboden'),
    ('sch_x',       'sch_d / 2',                    'Scharnierachse der Klappe (x ab dem Heckbrett), über der Wand am Heckbrett'),
    ('sch_z',       'geh_z1 + deckel_d / 2',        'Scharnierachse der Klappe (z)'),
    ('magnet_y',    '(akku_y0 + geh_y) / 2',        'Magnet der Klappe (y)'),
    ('kam_y0',      'kam_y1 - 4 * kam_wand - 2 * ir_fach - kam_fach', 'Kamerahaube außen (y)'),
    ('kam_fy0',     'kam_y0 + 2 * kam_wand + ir_fach', 'Kamerafach rechts (y)'),
    ('kam_fy1',     'kam_fy0 + kam_fach',           'Kamerafach links (y)'),
    ('kam_cy',      '(kam_fy0 + kam_fy1) / 2',      'Kamera Mitte (y)'),
    ('ir_y_r',      'kam_y0 + kam_wand + ir_fach / 2', 'IR-Strahler rechts (y)'),
    ('ir_y_l',      'kam_y1 - kam_wand - ir_fach / 2', 'IR-Strahler links (y)'),
    ('kam_z0',      'dach_oben + kam_dicht',        'Unterkante Kamerahaube (z), darunter Moosgummi'),
    ('sh_y0',       'pg_aussen + sh_spalt',         'Abdeckung Lichtschranke: Seite zur Wand (y)'),
    # Abdeckungen der Lichtschranken (Rev. 15)
    ('lsh_y_b',     'pg_aussen + ls_rohr_l - ls_bauteil_l', 'Abdeckung Lichtschranke: Anfang der Fassung (|y|)'),
    ('lsh_y_e',     'pg_aussen + ls_rohr_l',        'Abdeckung Lichtschranke: Ende des Bauteils (|y|)'),
    ('lsh_y1',      'lsh_y_e + lsh_hinten + lsh_wand', 'Abdeckung Lichtschranke: Außenseite (|y|)'),
]

# Stellungen, die von abgeleiteten Größen abhängen (werden zuletzt angelegt).
STELLUNG = [
    ('tuer_hinten_unten', 'anschlag_z',
     'STELLUNG hintere Tür: Unterkante über Boden. anschlag_z = zu (auf dem Dämpfer), tuer_offen_unten = offen'),
    ('steck_z', 'stift_z',
     'STELLUNG Steckbolzen: stift_z = hintere Tür verriegelt, steck_offen_z = hält die offene Tür'),
    ('tuer_unten', 'tuer_offen_unten',
     'STELLUNG Tür: Unterkante über Boden. anschlag_z = zu (auf dem Dämpfer), tuer_offen_unten = gespannt'),
]

# Lichtschranken (Name, x, z): T Türschranke direkt hinter der Tür (docs/10),
# A Eingang (startet die Videoaufnahme), B Napf (löst aus)
LICHTSCHRANKEN = [('T', 'ls_t_x', 'ls_t_z'), ('A', 'ls_a_x', 'ls_z'), ('B', 'ls_x', 'ls_z')]

def dachleisten():
    """(Name mit {} für die Seite, x0, x1) der Dachleisten einer Seite, mit
    Lücken dl_luecke vorn, dazwischen und hinten."""
    namen = ['vorn', 'hinten'] if DACHLEISTE_TEILE == 2 else [str(k + 1) for k in range(DACHLEISTE_TEILE)]
    return [('Dachleiste_{}_' + n, 'dl_luecke + {} * (dl_l + dl_luecke)'.format(k),
             'dl_luecke + {} * (dl_l + dl_luecke) + dl_l'.format(k)) for k, n in enumerate(namen)]


def alle_dachleisten():
    return [n.format(seite) for seite in ('links', 'rechts') for n, _, _ in dachleisten()]


# Elektronikgehäuse: feste Lagen als Ausdrücke, eine Quelle für Modell und Bericht.
# Seit Rev. 27 in gedrehten Koordinaten (x ab dem Heckbrett, +y = rechts von der
# Tür aus gesehen), siehe Gedreht.
# Schraubdome des Deckels (Mitten), je 0,5 mm in die Wände eingebunden
DOM_X = ('geh_wand + dom_a / 2 - 0.5 mm', 'geh_x1 - geh_wand - dom_a / 2 + 0.5 mm')
DOM_Y = ('-geh_y + geh_wand + dom_a / 2 - 0.5 mm', 'elek_y1 - dom_a / 2 + 0.5 mm')
# Kabelverschraubungen M12 im Boden des Elektronikfachs (Name, x, y). Die
# Zuleitung der Eingangsspule kommt aus dem Stutzen des Magnethalters (Rev. 27),
# ihre Verschraubung liegt direkt darüber; der Druckausgleich ist dafür zur
# Trennwand gerückt. Kanal_rechts: Kabelkanal am rechten Oberholm (von der Tür
# aus gesehen)
# Austritt der Zuleitung oben aus dem Stutzen des Magnethalters (x ab dem Heckbrett)
SPULE_AUSTRITT_X = 'halter_x2 - halter_stutzen + 3 mm + (rohr_d - 1 mm) / 2'
GEH_BODEN_LOECHER = [('Verschraubung_Magnet', '25 mm', '0 mm'),
                     ('Verschraubung_Spule', SPULE_AUSTRITT_X, '-es_zul_y'),
                     ('Verschraubung_Kanal_rechts', '60 mm', 'elek_y1 - 9 mm'),
                     ('Druckausgleich', '40 mm', 'elek_y1 - 12 mm')]
# Kabelverschraubung M12 in der Stirnseite zum linken Kabelkanal (x, z)
GEH_SEITE_LOCH = ('55 mm', 'geh_boden_z + 16 mm')
# Schrauben von innen ins Heckbrett (y), Höhe geh_z1 - stirn_schraube_z
STIRN_SCHRAUBEN_Y = ('-100 mm', '20 mm')
# Gewindeeinsätze M4 in den Füßen (x), quer bei ±fuss_ey
FUSS_EINSATZ_X = ('fuss_x0 + 10 mm', 'fuss_x1 - 13 mm')
# Gewindeeinsätze M3 in der Kopfplatte der Kamerahaube (x, y)
KAM_EINSATZ = (('kam_x0 + 6 mm', 'ir_y_r'), ('kam_x1 - 6 mm', 'ir_y_l'))
# Bildfeld der Arducam B0423 (Objektiv M12, 4,3 mm), hochkant eingebaut: die
# lange Bildseite längs der Falle. Laut Arducam-Doku 80° x 45°, die
# Produktseite nennt 90° x 74°. Ungeprüft, mit der kleineren Angabe gerechnet.
KAMERA_BILDFELD = 80          # Grad in der Neigungsebene (längs der Falle)
KAMERA_QUER = 45              # Grad quer zur Falle

NEU = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
DAZU = adsk.fusion.FeatureOperations.JoinFeatureOperation
WEG = adsk.fusion.FeatureOperations.CutFeatureOperation

# Material je Körper. Dichten und Suchnamen stehen in MATERIALIEN (Standardblock).
# Spanplatte und Polycarbonat entstehen wie PLA/PETG als Kopie von ABS mit eigener Dichte.
MATERIAL_GRUPPEN = [
    ('Spanplatte',   ['Boden', 'Stirnbrett', 'Heckbrett',
                      'Oberholm_links', 'Oberholm_rechts'] + alle_dachleisten()),
    ('Polycarbonat', ['Dach', 'Seitenwand_links', 'Seitenwand_rechts', 'Tuer', 'Tuer_hinten']),
    ('PETG',         ['Riegelfuehrung', 'Magnethalter', 'REF_LS_A_links', 'REF_LS_A_rechts',
                      'REF_LS_B_links', 'REF_LS_B_rechts', 'REF_LS_T_links', 'REF_LS_T_rechts']),
    ('GFK',          ['Riegelstange', 'Rohr_Riegelstange', 'Rohr_Spulenleitung']),
    ('Steel',        ['REF_Hubmagnet', 'Steckbolzen_links', 'Steckbolzen_rechts',
                      'Scharnierstift']),
    ('ABS Plastic',  ['REF_Napf']),
    ('Copper',       ['REF_Eingangsspule']),
]
# Durchsicht für das Polymerglas (0 = unsichtbar, 1 = deckend)
DURCHSICHT = {
    'Dach': 0.25, 'Seitenwand_links': 0.25, 'Seitenwand_rechts': 0.25,
    'Tuer': 0.5, 'Tuer_hinten': 0.5,
}
# Körper, deren Name so beginnt, bekommen dieses Material (Druckteile; die
# Platzhalter der Elektronik nur, damit sie überhaupt eins haben)
MATERIAL_PRAEFIX = [('Fuehrung_', 'PETG'), ('Gehaeuse_', 'PETG'), ('Deckel_', 'PETG'),
                    ('Klappe_', 'PETG'), ('Fuss_', 'PETG'), ('Kamerahaube', 'PETG'),
                    ('Spulenleiste_', 'PETG'), ('Abdeckung_LS_', 'PETG'), ('REF_', 'ABS Plastic'),
                    ('Daempfer_', 'ABS Plastic')]     # Moosgummi, nur als Platzhalter-Material
# Holzoptik für die Spanplatte: erste Bibliotheks-Appearance, deren Name
# einen dieser Begriffe enthält. Nichts gefunden = Optik bleibt, kein Fehler.
HOLZ_OPTIK = ['Particle', 'Chipboard', 'OSB', 'Pine', 'Oak', 'Wood',
              'Eiche', 'Kiefer', 'Holz']


def P(x_cm, y_cm):
    return adsk.core.Point3D.create(x_cm, y_cm, 0)


def VI(ausdruck):
    return adsk.core.ValueInput.createByString(ausdruck)


def raster(von, bis, schritt):
    """Gleichmäßig verteilte Positionen mit Abstand `schritt`, mittig in [von, bis]."""
    n = int(math.floor((bis - von) / schritt + 1e-9)) + 1
    mitte = (von + bis) / 2.0
    return [mitte + (i - (n - 1) / 2.0) * schritt for i in range(n)]


def verteilt(von, bis, abst):
    """Positionen von `von` bis `bis` gleichmäßig verteilt, Abstand höchstens `abst`."""
    if bis <= von:
        return [von]
    n = int(math.ceil((bis - von) / abst - 1e-9))
    return [von + i * (bis - von) / n for i in range(n + 1)]


def gruppe_von(name):
    """Gruppe (Komponente im Browser), in die das Teil `name` gehört."""
    for gruppe, eintraege in GRUPPEN:
        for e in eintraege:
            if name == e or (e.endswith('_') and name.startswith(e)):
                return gruppe
    return 'Sonstiges'


def seiten(y_innen, y_aussen):
    """(Seite, y0, y1) für links (+y) und rechts (-y)."""
    return (('links', y_innen, y_aussen),
            ('rechts', '-({})'.format(y_aussen), '-({})'.format(y_innen)))


# --- Materialien (Standardblock, in jedem Skript identisch) ------------------
# Material im Design -> (Dichte in g/cm³, Suchnamen in den Fusion-Bibliotheken).
# Fusion zeigt Material- und Eigenschaftsnamen in der Sprache der Oberfläche,
# deshalb englische und deutsche Suchnamen (Reihenfolge = Vorrang). Leere Liste:
# eigenes Material als Kopie von MATERIAL_BASIS (PLA, PETG, ...). Wird ein
# Bibliotheksmaterial nicht gefunden, entsteht es ebenso als Kopie. Die Dichte
# wird immer auf den Tabellenwert gestellt und am ersten Körper nachgemessen
# (Masse / Volumen, beides in der API in kg und cm³ dokumentiert). Damit stimmt
# die Masse auch dann, wenn die Optik nicht passt. Alles, was nicht wie geplant
# lief, steht im Validierungsbericht mit "!" ganz oben.
# Ändern nur über `python3 cad/standardbloecke.py --von <Skript>` (übernimmt den
# Block in alle Skripte und testet ihn ohne Fusion).
MATERIALIEN = {
    'PLA':           (1.24, []),
    'PETG':          (1.27, []),
    'Polycarbonat':  (1.20, []),
    'Spanplatte':    (0.65, []),
    'GFK':           (1.90, []),
    'ABS Plastic':   (1.06, ['ABS Plastic', 'ABS-Kunststoff', 'Kunststoff ABS', 'Plastic ABS', 'ABS']),
    'Copper':        (8.96, ['Copper', 'Kupfer']),
    'Ceramic':       (2.40, ['Ceramic', 'Keramik', 'Porcelain', 'Porzellan']),
    'Glass':         (2.50, ['Glass', 'Glas']),
    'Aluminum 6061': (2.70, ['Aluminum 6061', 'Aluminium 6061', 'Aluminum', 'Aluminium']),
    'Steel':         (7.85, ['Steel', 'Stahl']),
}
MATERIAL_BASIS = 'ABS Plastic'        # Vorlage für Kopien
DICHTE_ID = 'structural_Density'      # ID der Dichte (ihr Name ist übersetzt)
_MAT = {'index': None, 'bibliotheken': '', 'status': {}, 'warnungen': []}


def material_zuweisen(app, design, ziel, name):
    """Setzt das Material `name` (Schlüssel aus MATERIALIEN oder ein Name aus der
    Bibliothek) auf `ziel` (BRepBody oder Component). Gibt das Material zurück,
    None nur, wenn gar keins zugewiesen werden konnte. Bricht nie ab, Probleme
    stehen im Validierungsbericht."""
    try:
        mat = _mat_im_design(design, name)
        neu = mat is None
        if neu:
            mat = _material_anlegen(app, design, ziel, name)
            if mat is None:
                return None
        elif name not in _MAT['status']:
            _MAT['status'][name] = 'war schon im Design'
        ziel.material = mat
        if neu:
            _dichte_einstellen(mat, ziel, name)
        return mat
    except Exception as e:
        _mat_warnung('! {}: Zuweisung gescheitert ({}), Fusion-Standard bleibt'.format(name, e))
        return None


def _material_anlegen(app, design, ziel, name):
    """Kopiert das Material aus der Bibliothek ins Design, sonst eine Kopie der Vorlage."""
    dichte, suchnamen = MATERIALIEN.get(name, (None, [name]))
    if suchnamen:
        treffer = _bibliotheksmaterial(app, suchnamen)
        if treffer:
            _MAT['status'][name] = "'{}' aus {}".format(treffer[0].name, treffer[1])
            return design.materials.addByCopy(treffer[0], name)
        if dichte is None:
            _mat_warnung('! {}: weder in MATERIALIEN noch in der Bibliothek, Fusion-Standard bleibt. '
                         'Bibliotheken: {}'.format(name, _MAT['bibliotheken']))
            return None
    vorlage = _bibliotheksmaterial(app, MATERIALIEN[MATERIAL_BASIS][1])
    if vorlage:
        herkunft = "Kopie von '{}' aus {}".format(vorlage[0].name, vorlage[1])
        vorlage = vorlage[0]
    else:
        vorlage = ziel.material         # Bibliothek unbrauchbar: bisheriges Material kopieren
        herkunft = "Kopie von '{}' (Material des Körpers)".format(vorlage.name)
        _mat_warnung('! {} nicht in der Bibliothek gefunden, Kopien entstehen aus dem Fusion-Standard '
                     '(Masse stimmt, Optik nicht). Bibliotheken: {}'.format(MATERIAL_BASIS, _MAT['bibliotheken']))
    if suchnamen:
        _mat_warnung('{} nicht in der Bibliothek (gesucht: {}), stattdessen {}. Masse stimmt, Optik nicht.'.format(
            name, ', '.join(suchnamen), herkunft))
        if _MAT['index']:
            _mat_warnung('   Bibliotheken: {}. Materialnamen z. B.: {}'.format(_MAT['bibliotheken'], _mat_beispiele()))
    _MAT['status'][name] = herkunft
    return design.materials.addByCopy(vorlage, name)


def _dichte_einstellen(mat, ziel, name):
    """Stellt die Dichte auf den Tabellenwert: am Körper messen, dann im Verhältnis
    skalieren. So ist die Einheit der Eigenschaft egal."""
    soll = MATERIALIEN.get(name, (None,))[0]
    if soll is None:
        return
    try:
        prop, ist = _dichte_eigenschaft(mat), _dichte(ziel.physicalProperties)
        if prop is None or not ist:
            raise ValueError('keine Dichte-Eigenschaft' if prop is None else 'Körper ohne Masse oder Volumen')
        if abs(ist / soll - 1) > 0.005:
            prop.value = prop.value * soll / ist
            _MAT['status'][name] += ', Dichte {:.2f} -> {:.2f} g/cm³'.format(ist, soll)
    except Exception as e:
        _mat_warnung('! {}: Dichte nicht einstellbar ({}), Masse prüfen'.format(name, e))


def _dichte_eigenschaft(mat):
    props = mat.materialProperties
    try:
        p = props.itemById(DICHTE_ID)
    except Exception:
        p = None
    for i in range(0 if p else props.count):
        q = props.item(i)
        if 'density' in (q.id or '').lower() or (q.name or '').lower() in ('density', 'dichte'):
            p = q
            break
    return adsk.core.FloatProperty.cast(p) if p else None


def _dichte(pp):
    """Dichte in g/cm³ aus den physikalischen Eigenschaften (Masse kg, Volumen cm³)."""
    return pp.mass * 1000.0 / pp.volume if pp.volume > 1e-9 else None


def _mat_im_design(design, name):
    try:
        return design.materials.itemByName(name)
    except Exception:
        return None


def _mat_norm(text):
    """Kleinbuchstaben, Satzzeichen als Leerzeichen: 'ABS-Kunststoff' -> 'abs kunststoff'."""
    return ' '.join(''.join(c if c.isalnum() else ' ' for c in str(text).lower()).split())


def _bibliotheksindex(app):
    """Alle Materialien aller geladenen Bibliotheken, einmal je Lauf gelesen."""
    if _MAT['index'] is None:
        _MAT['index'], info = [], []
        try:
            libs = app.materialLibraries
            for k in range(libs.count):
                lib = libs.item(k)
                try:
                    mats, nativ = lib.materials, bool(lib.isNative)
                    for i in range(mats.count):
                        m = mats.item(i)
                        _MAT['index'].append((_mat_norm(m.name), m, "'{}'".format(lib.name), nativ))
                    info.append("'{}' ({} Materialien{})".format(lib.name, mats.count,
                                                                ', mitgeliefert' if nativ else ''))
                except Exception as e:
                    info.append("'{}' (nicht lesbar: {})".format(lib.name, e))
        except Exception as e:
            info.append('materialLibraries nicht lesbar: {}'.format(e))
        _MAT['bibliotheken'] = ', '.join(info) or 'keine geladen'
    return _MAT['index']


def _bibliotheksmaterial(app, suchnamen):
    """(Material, Bibliothek) zum ersten passenden Suchnamen oder None. Je Suchname:
    gleicher Name (ohne Groß-/Kleinschreibung und Satzzeichen), dann alle Wörter
    enthalten, dann (ab 5 Zeichen) als Teilwort. Mitgelieferte Bibliotheken und
    kürzere Namen gehen vor ('Copper' vor 'Copper Alloy')."""
    index = _bibliotheksindex(app)
    for s in suchnamen:
        n = _mat_norm(s)
        w = set(n.split())
        for passt in (lambda m: m == n, lambda m: w <= set(m.split()), lambda m: len(n) >= 5 and n in m):
            treffer = [e for e in index if passt(e[0])]
            if treffer:
                e = min(treffer, key=lambda e: (not e[3], len(e[0]), e[0]))
                return e[1], e[2]
    return None


def _mat_beispiele(anzahl=15):
    """Einige Materialnamen der Bibliotheken, damit man Sprache und Schreibweise sieht."""
    namen = sorted(set(e[1].name for e in _MAT['index']))
    return ', '.join(namen[:anzahl]) + (', ...' if len(namen) > anzahl else '')


def _mat_warnung(text):
    if text not in _MAT['warnungen']:
        _MAT['warnungen'].append(text)


def material_pruefen(koerper, pp):
    """Für den Validierungsbericht: ('Material Dichte', Problem oder None)."""
    try:
        name, dichte = koerper.material.name, _dichte(pp)
        text = '{} {}'.format(name, '(ohne Volumen)' if dichte is None else '{:.2f} g/cm³'.format(dichte))
        soll = MATERIALIEN.get(name, (None,))[0]
        if name not in _MAT['status']:
            return text, 'kein Material zugewiesen, Fusion-Standard'
        if soll and dichte is not None and abs(dichte / soll - 1) > 0.03:
            return text, 'Dichte {:.2f} statt {:.2f} g/cm³'.format(dichte, soll)
        return text, None
    except Exception as e:
        return 'Material ?', 'Material nicht lesbar ({})'.format(e)


def material_zusammenfassung(probleme):
    """(Warnzeilen für den Kopf, Herkunft für den Schluss) des Berichts. Setzt den
    Stand danach zurück, damit ein neuer Lauf frisch beginnt."""
    warnungen = list(_MAT['warnungen'])
    if probleme:
        warnungen.append('! {} Körper mit falscher Dichte oder ohne Material:'.format(len(probleme)))
        warnungen += ['   ' + p for p in probleme[:12]] + (['   ...'] if len(probleme) > 12 else [])
    herkunft = ['Materialien: ' + '; '.join('{} = {}'.format(n, t) for n, t in sorted(_MAT['status'].items()))
                ] if _MAT['status'] else []
    _MAT.update(index=None, bibliotheken='', status={}, warnungen=[])
    return warnungen, herkunft
# -----------------------------------------------------------------------------

# --- Validierung (Standardblock, in jedem Skript identisch) -------------------
def validierungs_bericht(app, design, ui, hinweise=None):
    """Meldet am Skriptende alle Körper mit Masse, Material, Dichte und Abmessungen
    per messageBox. Materialprobleme (Zeilen mit "!") stehen ganz oben, woher die
    Materialien kommen, ganz unten. Scheitert nie – Validierung darf das Skript
    nicht abbrechen."""
    try:
        zeilen, probleme = [], []
        comps = design.allComponents
        for k in range(comps.count):
            comp = comps.item(k)
            for i in range(comp.bRepBodies.count):
                b = comp.bRepBodies.item(i)
                bb = b.boundingBox
                gr = ((bb.maxPoint.x - bb.minPoint.x) * 10,
                      (bb.maxPoint.y - bb.minPoint.y) * 10,
                      (bb.maxPoint.z - bb.minPoint.z) * 10)
                praefix = '' if comps.count == 1 else comp.name + ' > '
                status = '' if b.isLightBulbOn else '  [ausgeblendet]'
                pp = b.physicalProperties
                mat, problem = material_pruefen(b, pp)
                if problem:
                    probleme.append('{}{}: {} ({})'.format(praefix, b.name, problem, mat))
                zeilen.append('{}{}: {:.1f} g, {}, {:.0f} x {:.0f} x {:.0f} mm{}'.format(
                    praefix, b.name, pp.mass * 1000, mat, gr[0], gr[1], gr[2], status))
        warnungen, herkunft = material_zusammenfassung(probleme)
        kopf = ['{} (Rev. {})'.format(SKRIPT_NAME, REVISION), '']
        if warnungen:
            kopf += warnungen + ['']
        zeilen = kopf + zeilen
        if hinweise:
            zeilen += [''] + list(hinweise)
        if herkunft:
            zeilen += [''] + herkunft
        ui.messageBox('\n'.join(zeilen), 'Validierung')
    except:
        pass
# -----------------------------------------------------------------------------


def holzoptik_suchen(app, design):
    """Appearance mit Holzoptik aus der Bibliothek ins Design kopieren."""
    kandidaten = []
    libs = app.materialLibraries
    for k in range(libs.count):
        aps = libs.item(k).appearances
        for i in range(aps.count):
            a = aps.item(i)
            kandidaten.append((a.name.lower(), a))
    for begriff in HOLZ_OPTIK:
        for name, a in kandidaten:
            if begriff.lower() in name:
                vorhanden = design.appearances.itemByName(a.name)
                return vorhanden if vorhanden else design.appearances.addByCopy(a, a.name)
    return None


class Bauer:
    """Baut achsparallele Quader und Zylinder aus Parameter-Ausdrücken.
    Jedes Teil ist eine eigene Komponente mit genau einem Körper, einsortiert
    in seine Gruppe (GRUPPEN). Alle Komponenten liegen unverschoben im
    Ursprung der Falle, die Ausdrücke gelten also in Fallenkoordinaten.
    Skizzen und Features entstehen in der Komponente des Teils. Ein Schnitt,
    der mehrere Teile trifft, wird je Teil angelegt.
    Quader und senkrechte Zylinder: Skizze auf XY, Lage und Größe über
    Bemaßungen an den Ausdrücken, Höhe über Startversatz und Tiefe.
    Waagerechte Zylinder: Skizze auf YZ (Achse x) oder XZ (Achse y), die
    Zuordnung Skizze <-> Modell wird beim Lauf ermittelt."""

    def __init__(self, design, root):
        self.root = root
        self.um = design.unitsManager
        self.ungebunden = []        # Skizzen, deren Bemaßung nicht gesetzt werden konnte
        self.ausgelassen = []       # Schnitte, die kein Ziel getroffen haben
        self.gruppen = {}           # Gruppenname -> Komponente
        self.teile = {}             # Teilname -> Komponente, in Bauordnung
        for gruppe, _ in GRUPPEN:   # Reihenfolge im Browser wie in GRUPPEN
            self.gruppen[gruppe] = self._komponente(root, gruppe)

    def wert(self, ausdruck):
        """Ausdruck -> interner Wert in cm."""
        return self.um.evaluateExpression(ausdruck, 'mm')

    def mm(self, ausdruck):
        return self.wert(ausdruck) * 10.0

    # --- Komponenten ----------------------------------------------------------

    def _komponente(self, eltern, name):
        occ = eltern.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        occ.component.name = name
        try:
            occ.isGrounded = True       # nicht versehentlich verschieben
        except:
            pass
        return occ.component

    def teil(self, name):
        """Komponente des Teils, beim ersten Aufruf in seiner Gruppe angelegt."""
        if name not in self.teile:
            gruppe = gruppe_von(name)
            if gruppe not in self.gruppen:
                self.gruppen[gruppe] = self._komponente(self.root, gruppe)
            self.teile[name] = self._komponente(self.gruppen[gruppe], name)
        return self.teile[name]

    def koerper(self, name):
        return self.teile[name].bRepBodies.item(0)

    def alle_koerper(self):
        """(Teilname, Körper) aller Teile in Bauordnung."""
        return [(n, k.bRepBodies.item(0)) for n, k in self.teile.items()
                if k.bRepBodies.count > 0]

    @staticmethod
    def _beruehrt(koerper, bereich):
        """Berührt der Körper den Bereich (Achse -> (von, bis) in cm)?"""
        bb = koerper.boundingBox
        lo = {'x': bb.minPoint.x, 'y': bb.minPoint.y, 'z': bb.minPoint.z}
        hi = {'x': bb.maxPoint.x, 'y': bb.maxPoint.y, 'z': bb.maxPoint.z}
        return all(von < hi[a] - EPS and bis > lo[a] + EPS
                   for a, (von, bis) in bereich.items())

    def _ziele(self, name, op, koerper, bereich):
        """Komponenten, in denen das Feature entsteht. NEU legt das Teil an.
        Bei mehreren Zielen nur die, deren Körper den Bereich berührt (fehlende
        Achse = unbegrenzt): Ein Schnitt ohne Treffer bricht in Fusion ab."""
        if op == NEU:
            return [self.teil(koerper)]
        namen = [koerper] if isinstance(koerper, str) else list(koerper)
        if len(namen) == 1:
            return [self.teile[namen[0]]]
        ziele = [self.teile[n] for n in namen if self._beruehrt(self.koerper(n), bereich)]
        if not ziele:
            self.ausgelassen.append(name)
        return ziele

    # --- Quader und senkrechte Zylinder (Skizze auf XY) ----------------------

    def quader(self, name, x0, x1, y0, y1, z0, z1, op, koerper):
        """op NEU: neues Teil namens `koerper`; DAZU/WEG: wirkt nur auf
        `koerper` (Name oder Liste von Namen)."""
        x = [(x0, self.wert(x0)), (x1, self.wert(x1))]
        y = [(y0, self.wert(y0)), (y1, self.wert(y1))]
        bereich = {'x': (x[0][1], x[1][1]), 'y': (y[0][1], y[1][1]),
                   'z': (self.wert(z0), self.wert(z1))}
        for komp in self._ziele(name, op, koerper, bereich):
            sk = komp.sketches.add(komp.xYConstructionPlane)
            sk.name = name
            linien = sk.sketchCurves.sketchLines.addTwoPointRectangle(
                P(x[0][1], y[0][1]), P(x[1][1], y[1][1]))
            try:
                self._rechteck_binden(sk, linien, x, y)
            except:
                self.ungebunden.append(name)
            self.extrudieren(komp, sk.profiles.item(0), name, z0, z1, op, koerper)

    def zylinder(self, name, cx, cy, d, z0, z1, op, koerper):
        wx, wy, wd = self.wert(cx), self.wert(cy), self.wert(d)
        bereich = {'x': (wx - wd / 2, wx + wd / 2), 'y': (wy - wd / 2, wy + wd / 2),
                   'z': (self.wert(z0), self.wert(z1))}
        for komp in self._ziele(name, op, koerper, bereich):
            sk = komp.sketches.add(komp.xYConstructionPlane)
            sk.name = name
            kreis = sk.sketchCurves.sketchCircles.addByCenterRadius(P(wx, wy), wd / 2)
            try:
                dd = sk.sketchDimensions.addDiameterDimension(
                    kreis, P(wx + wd, wy + wd))
                dd.parameter.expression = d
                self._lage_binden(sk, kreis.centerSketchPoint, (cx, wx), (cy, wy))
            except:
                self.ungebunden.append(name)
            self.extrudieren(komp, sk.profiles.item(0), name, z0, z1, op, koerper)

    def extrudieren(self, komp, profil, name, z0, z1, op, koerper):
        """profil: Profile oder ObjectCollection von Profilen, Skizze in `komp`."""
        ext = komp.features.extrudeFeatures
        ei = ext.createInput(profil, op)
        if abs(self.wert(z0)) > EPS:
            ei.startExtent = adsk.fusion.OffsetStartDefinition.create(VI(z0))
        ei.setDistanceExtent(False, VI('({}) - ({})'.format(z1, z0)))
        return self._feature(komp, ext, ei, name, op, koerper)

    def _feature(self, komp, ext, ei, name, op, koerper):
        if op != NEU:
            ei.participantBodies = [komp.bRepBodies.item(0)]   # nur das eigene Teil
        feature = ext.add(ei)
        try:
            feature.name = name
        except:
            pass
        if op == NEU:
            feature.bodies.item(0).name = koerper
        return feature

    # --- Waagerechte Zylinder und Lochfelder ---------------------------------

    @staticmethod
    def _ebene(komp, achse):
        return {'x': komp.yZConstructionPlane,
                'y': komp.xZConstructionPlane,
                'z': komp.xYConstructionPlane}[achse]

    def _abbildung(self, sk, achse):
        """Welche Modellachse liegt auf Skizzen-u bzw. -v (mit Vorzeichen), und
        zeigt die Skizzennormale in +achse (1) oder -achse (-1)?"""
        einheit = {'x': (1, 0, 0), 'y': (0, 1, 0), 'z': (0, 0, 1)}
        o = sk.modelToSketchSpace(adsk.core.Point3D.create(0, 0, 0))
        abb, n_vz = {}, 1
        for m in 'xyz':
            p = sk.modelToSketchSpace(adsk.core.Point3D.create(*einheit[m]))
            du, dv, dn = p.x - o.x, p.y - o.y, p.z - o.z
            if m == achse:
                n_vz = 1 if dn > 0 else -1
            elif abs(du) > 0.5:
                abb['u'] = (m, 1 if du > 0 else -1)
            else:
                abb['v'] = (m, 1 if dv > 0 else -1)
        return abb, n_vz

    def zylinder_achse(self, name, achse, mitte, d, a0, a1, op, koerper,
                       d_innen=None, durch=False):
        """Zylinder (oder Ring, wenn d_innen) entlang `achse` ('x' oder 'y').
        mitte: Modellachse -> Ausdruck für die beiden anderen Achsen.
        a0/a1: Ausdehnung entlang der Achse. durch=True: symmetrisch durch
        alles (nur sinnvoll mit WEG), a0/a1 werden dann nicht gebraucht."""
        wd = self.wert(d)
        bereich = {m: (self.wert(a) - wd / 2, self.wert(a) + wd / 2) for m, a in mitte.items()}
        if not durch:
            bereich[achse] = (self.wert(a0), self.wert(a1))
        for komp in self._ziele(name, op, koerper, bereich):
            sk = komp.sketches.add(self._ebene(komp, achse))
            sk.name = name
            abb, n_vz = self._abbildung(sk, achse)
            lage = []
            for k in ('u', 'v'):
                m, vz = abb[k]
                ausdruck = mitte[m] if vz > 0 else '-({})'.format(mitte[m])
                lage.append((ausdruck, self.wert(ausdruck)))
            (_, wu), (_, wv) = lage
            kreise = sk.sketchCurves.sketchCircles
            aussen = kreise.addByCenterRadius(P(wu, wv), wd / 2)
            innen = None
            if d_innen:
                innen = kreise.addByCenterRadius(P(wu, wv), self.wert(d_innen) / 2)
            try:
                dims = sk.sketchDimensions
                dd = dims.addDiameterDimension(aussen, P(wu + wd, wv + wd))
                dd.parameter.expression = d
                if innen:
                    sk.geometricConstraints.addConcentric(aussen, innen)
                    di = dims.addDiameterDimension(innen, P(wu + wd / 3, wv - wd / 3))
                    di.parameter.expression = d_innen
                self._lage_binden(sk, aussen.centerSketchPoint, lage[0], lage[1])
            except:
                self.ungebunden.append(name)
            if innen:
                profil = None
                for i in range(sk.profiles.count):
                    if sk.profiles.item(i).profileLoops.count == 2:
                        profil = sk.profiles.item(i)
            else:
                profil = sk.profiles.item(0)
            self._achs_extrusion(komp, profil, name, n_vz, a0, a1, op, koerper, durch)

    def loecher(self, name, achse, punkte, d, koerper):
        """Viele Durchgangslöcher entlang `achse`, Lage fest beim Skriptlauf.
        punkte: Liste von Dicts Modellachse -> Wert in cm. Jedes Ziel bekommt
        eine eigene Skizze mit den Löchern, die es trifft."""
        r = self.wert(d) / 2
        quer = [m for m in 'xyz' if m != achse]
        for ziel in ([koerper] if isinstance(koerper, str) else koerper):
            komp, k = self.teile[ziel], self.koerper(ziel)
            treffer = [p for p in punkte
                       if self._beruehrt(k, {m: (p[m] - r, p[m] + r) for m in quer})]
            if not treffer:
                self.ausgelassen.append('{} ({})'.format(name, ziel))
                continue
            sk = komp.sketches.add(self._ebene(komp, achse))
            sk.name = name
            abb, n_vz = self._abbildung(sk, achse)
            kreise = sk.sketchCurves.sketchCircles
            (mu, vu), (mv, vv) = abb['u'], abb['v']
            for pkt in treffer:
                kreise.addByCenterRadius(P(vu * pkt[mu], vv * pkt[mv]), r)
            profile = adsk.core.ObjectCollection.create()
            for i in range(sk.profiles.count):
                profile.add(sk.profiles.item(i))
            self._achs_extrusion(komp, profile, name, n_vz, None, None, WEG, ziel, True)

    def winkel(self, ausdruck):
        """Ausdruck -> Winkel in rad."""
        return self.um.evaluateExpression(ausdruck, 'deg')

    def prisma(self, name, achse, punkte, a0, a1, op, koerper):
        """Prisma entlang `achse`: Vieleck aus `punkte` (Liste von Dicts
        Modellachse -> cm für die beiden anderen Achsen), von a0 bis a1
        (Ausdrücke). Für geneigte Teile: Das Vieleck liegt beim Skriptlauf
        fest, nur a0 und a1 hängen an Parametern."""
        quer = [m for m in 'xyz' if m != achse]
        bereich = {m: (min(p[m] for p in punkte), max(p[m] for p in punkte)) for m in quer}
        bereich[achse] = (self.wert(a0), self.wert(a1))
        for komp in self._ziele(name, op, koerper, bereich):
            sk = komp.sketches.add(self._ebene(komp, achse))
            sk.name = name
            abb, n_vz = self._abbildung(sk, achse)
            (mu, vu), (mv, vv) = abb['u'], abb['v']
            ecken = [P(vu * p[mu], vv * p[mv]) for p in punkte]
            linien = sk.sketchCurves.sketchLines
            erste = letzte = linien.addByTwoPoints(ecken[0], ecken[1])
            for q in ecken[2:]:
                letzte = linien.addByTwoPoints(letzte.endSketchPoint, q)
            linien.addByTwoPoints(letzte.endSketchPoint, erste.startSketchPoint)
            self._achs_extrusion(komp, sk.profiles.item(0), name, n_vz, a0, a1, op, koerper, False)

    def _achs_extrusion(self, komp, profil, name, n_vz, a0, a1, op, koerper, durch):
        ext = komp.features.extrudeFeatures
        ei = ext.createInput(profil, op)
        if durch:
            ei.setSymmetricExtent(VI('3000 mm'), True)
        else:
            # Normale in +achse: Start bei a0; in -achse: Start bei a1
            start = a0 if n_vz > 0 else '-({})'.format(a1)
            if abs(self.wert(start)) > EPS:
                ei.startExtent = adsk.fusion.OffsetStartDefinition.create(VI(start))
            ei.setDistanceExtent(False, VI('({}) - ({})'.format(a1, a0)))
        return self._feature(komp, ext, ei, name, op, koerper)

    # --- Bemaßungen -----------------------------------------------------------

    def _rechteck_binden(self, sk, linien, x, y):
        H = adsk.fusion.DimensionOrientations.HorizontalDimensionOrientation
        V = adsk.fusion.DimensionOrientations.VerticalDimensionOrientation
        dims = sk.sketchDimensions
        waag = senk = None
        for i in range(linien.count):
            l = linien.item(i)
            a, b = l.startSketchPoint.geometry, l.endSketchPoint.geometry
            if waag is None and abs(a.y - b.y) < EPS:
                waag = l
            elif senk is None and abs(a.x - b.x) < EPS:
                senk = l
        (x0, wx0), (x1, wx1) = x
        (y0, wy0), (y1, wy1) = y
        d = dims.addDistanceDimension(waag.startSketchPoint, waag.endSketchPoint,
                                      H, P((wx0 + wx1) / 2, wy0 - 0.5))
        d.parameter.expression = '({}) - ({})'.format(x1, x0)
        d = dims.addDistanceDimension(senk.startSketchPoint, senk.endSketchPoint,
                                      V, P(wx1 + 0.5, (wy0 + wy1) / 2))
        d.parameter.expression = '({}) - ({})'.format(y1, y0)
        # Eine Ecke, die auf keiner Achse liegt, gegen den Ursprung bemaßen
        ex = x[0] if abs(wx0) > EPS else x[1]
        ey = y[0] if abs(wy0) > EPS else y[1]
        ecke = None
        for i in range(linien.count):
            p = linien.item(i).startSketchPoint
            if abs(p.geometry.x - ex[1]) < EPS and abs(p.geometry.y - ey[1]) < EPS:
                ecke = p
        self._lage_binden(sk, ecke, ex, ey)

    def _lage_binden(self, sk, punkt, x, y):
        """Abstand Ursprung -> Punkt waagerecht und senkrecht an Ausdrücke binden.
        Bemaßungen sind immer positiv, negative Lagen bekommen ein Minus davor."""
        H = adsk.fusion.DimensionOrientations.HorizontalDimensionOrientation
        V = adsk.fusion.DimensionOrientations.VerticalDimensionOrientation
        dims = sk.sketchDimensions
        for (ausdruck, w), richtung, text in (
                (x, H, P(x[1] / 2, y[1] + 0.3)),
                (y, V, P(x[1] + 0.3, y[1] / 2))):
            if abs(w) < EPS:
                continue
            d = dims.addDistanceDimension(sk.originPoint, punkt, richtung, text)
            d.parameter.expression = ausdruck if w > 0 else '-({})'.format(ausdruck)


class Gedreht:
    """Baut am Heck, was vorn geschrieben ist (Rev. 27): Alle Lagen werden um die
    senkrechte Achse durch die Mitte der Falle gedreht (x -> innen_l - x,
    y -> -y, z bleibt). Die Ausdrücke von Elektronikgehäuse, Kamerahaube und
    Magnethalter bleiben so, wie sie vorn am Stirnbrett galten: x ist der
    Abstand von der Innenseite des Heckbretts, +y liegt rechts von der Tür aus
    gesehen. Die gedrehten Ausdrücke gehen an den Bauer (in Fusion bleiben sie
    an die Parameter gebunden) oder an den Aufzeichner der Prüfskripte. Alles
    andere (wert, mm, teil, ...) reicht es unverändert durch."""

    def __init__(self, b):
        self.b = b

    def __getattr__(self, name):
        return getattr(self.b, name)

    @staticmethod
    def _x(a):
        return 'innen_l - ({})'.format(a)

    @staticmethod
    def _y(a):
        return '-({})'.format(a)

    def _ausdruck(self, achse, a):
        return self._x(a) if achse == 'x' else self._y(a) if achse == 'y' else a

    def _bereich(self, achse, a0, a1):
        """Ausdehnung entlang `achse` gedreht, wieder klein vor groß."""
        if achse in ('x', 'y'):
            return self._ausdruck(achse, a1), self._ausdruck(achse, a0)
        return a0, a1

    def _punkt(self, p):
        """Punkt in cm (Modellachse -> Wert) gedreht."""
        lang = self.b.wert('innen_l')
        return {m: lang - v if m == 'x' else -v if m == 'y' else v for m, v in p.items()}

    def quader(self, name, x0, x1, y0, y1, z0, z1, op, koerper):
        x0, x1 = self._bereich('x', x0, x1)
        y0, y1 = self._bereich('y', y0, y1)
        self.b.quader(name, x0, x1, y0, y1, z0, z1, op, koerper)

    def zylinder(self, name, cx, cy, d, z0, z1, op, koerper):
        self.b.zylinder(name, self._x(cx), self._y(cy), d, z0, z1, op, koerper)

    def zylinder_achse(self, name, achse, mitte, d, a0, a1, op, koerper, d_innen=None, durch=False):
        mitte = {m: self._ausdruck(m, a) for m, a in mitte.items()}
        if not durch:
            a0, a1 = self._bereich(achse, a0, a1)
        self.b.zylinder_achse(name, achse, mitte, d, a0, a1, op, koerper, d_innen=d_innen, durch=durch)

    def loecher(self, name, achse, punkte, d, koerper):
        self.b.loecher(name, achse, [self._punkt(p) for p in punkte], d, koerper)

    def prisma(self, name, achse, punkte, a0, a1, op, koerper):
        a0, a1 = self._bereich(achse, a0, a1)
        self.b.prisma(name, achse, [self._punkt(p) for p in punkte], a0, a1, op, koerper)


def am_heck(b):
    """Bauer für die Teile am Heck (Rev. 27), siehe Gedreht."""
    return b if isinstance(b, Gedreht) else Gedreht(b)


def heck_rechteck(b, x0, x1, y0, y1):
    """Rechteck in gedrehten Koordinaten (Ausdrücke) -> (x0, x1, y0, y1) in cm in
    Fallenkoordinaten."""
    w, lang = b.wert, b.wert('innen_l')
    return lang - w(x1), lang - w(x0), -w(y1), -w(y0)


# --- Teile des Modells (je Teil eine Komponente, siehe GRUPPEN) ---------------

def geruest_bauen(b):
    """Spanplatten-Gerüst mit eingenutetem Polycarbonat.
    Boden, Stirnbrett, Heckbrett und Oberholme sind so breit, dass außen neben
    der Nut der Eingangsspule es_rand Holz bleibt (Rev. 23, vorher nut_wand
    neben der Seitenwandnut). Die Seitenwände stecken ringsum in Nuten:
    unten im Boden, vorn im Stirnbrett, hinten im Heckbrett, oben im Oberholm.
    Das Dach (um dach_einzug eingerückt) steckt ebenso ringsum in Nuten: vorn
    und hinten im Stirn- und Heckbrett, an den Längsseiten zwischen Oberholm
    und Dachleiste (Falz in ihrer Unterseite, Rev. 26). Es schwebt mittig,
    oben und unten mit Dichtband, ohne Schrauben. Die Dachleisten sind je
    Seite geteilt, an den Lücken läuft Regenwasser ab. Stirn- und Heckbrett sind gleich: Öffnung
    unten, oben führen sie die angehobene Tür. Alle Nuten liegen in
    Plattenflächen, keine in einer Spanplattenkante."""
    b.quader('Boden', 'x_vorn', 'x_hinten', '-aussen_y', 'aussen_y',
             '-span_d', '0 mm', NEU, 'Boden')
    for name, x0, x1, nut0, nut1 in (
            ('Stirnbrett', '-span_d', '0 mm', '-nut_t', '1 mm'),
            ('Heckbrett', 'innen_l', 'innen_l + span_d', 'innen_l - 1 mm', 'innen_l + nut_t')):
        b.quader(name, x0, x1, '-aussen_y', 'aussen_y', '0 mm', 'portal_h', NEU, name)
        b.quader(name + '_Oeffnung', '({}) - 1 mm'.format(x0), '({}) + 1 mm'.format(x1),
                 '-oeffnung_b / 2', 'oeffnung_b / 2', '-1 mm', 'oeffnung_h', WEG, name)
        # Nuten innen: Seitenwände (enden über der Seitenwand) und Dach
        for seite, y0, y1 in seiten('nut_y0', 'nut_y1'):
            b.quader('Nut_{}_{}'.format(name, seite), nut0, nut1, y0, y1,
                     '-1 mm', 'sw_z1 + nut_luft', WEG, name)
        b.quader('Nut_{}_Dach'.format(name), nut0, nut1, '-dl_falz_y', 'dl_falz_y',
                 'dach_z0 - nut_spiel / 2', 'dach_nut_z1', WEG, name)
    for seite, y0, y1 in seiten('holm_y0', 'aussen_y'):
        b.quader('Oberholm_' + seite, '0 mm', 'innen_l', y0, y1,
                 'holm_z0', 'innen_h', NEU, 'Oberholm_' + seite)

    # Nuten für die Seitenwände in Boden und Oberholmen
    for seite, y0, y1 in seiten('nut_y0', 'nut_y1'):
        # Boden: durchgehend über die ganze Länge (mit der Säge am einfachsten)
        b.quader('Nut_Boden_' + seite, 'x_vorn - 1 mm', 'x_hinten + 1 mm', y0, y1,
                 '-nut_t', '1 mm', WEG, 'Boden')
        # Oberholm: Nut in der Unterseite, über die ganze Länge
        b.quader('Nut_Oberholm_' + seite, '-1 mm', 'innen_l + 1 mm', y0, y1,
                 'holm_z0 - 1 mm', 'holm_z0 + nut_t', WEG, 'Oberholm_' + seite)

    for seite, y0, y1 in seiten('innen_b / 2', 'pg_aussen'):
        b.quader('Seitenwand_' + seite, '-sw_rand', 'innen_l + sw_rand', y0, y1,
                 '-sw_rand', 'sw_z1', NEU, 'Seitenwand_' + seite)
    b.quader('Dach', '-sw_rand', 'dach_x1', '-dach_y', 'dach_y',
             'dach_z0', 'dach_oben', NEU, 'Dach')

    # Dachleisten (Rev. 26) auf den Oberholmen: Der Falz in ihrer Unterseite
    # bildet mit dem Oberholm die Nut für die Längsseite des Daches
    for seite, y0, y1 in seiten('dl_y0', 'aussen_y'):
        f0, f1 = seiten('dl_y0 - 1 mm', 'dl_falz_y')[0 if seite == 'links' else 1][1:]
        for name, x0, x1 in dachleisten():
            name = name.format(seite)
            b.quader(name, x0, x1, y0, y1, 'innen_h', 'dl_z1', NEU, name)
            b.quader('Falz_' + name, '({}) - 1 mm'.format(x0), '({}) + 1 mm'.format(x1), f0, f1,
                     'innen_h - 1 mm', 'dach_nut_z1', WEG, name)



def fuehrung_abschnitte(b):
    """Abschnitte einer Führungsschiene: so wenige wie möglich, jeder passt auf
    den A1. Jeder Stoß liegt dort, wo er am weitesten von den Löchern in
    fuehrung_loecher entfernt ist. Ab dreimal fuehr_stoss_rand gilt jeder
    Abstand als gut, dann liegt der Stoß möglichst gleichmäßig. Bleibt
    weniger als fuehr_stoss_rand, kommt ein Abschnitt dazu. Gibt (Anzahl,
    Grenzen als Ausdrücke in z) zurück. Die Stöße stehen beim Skriptlauf
    fest, die Oberkante folgt portal_h live."""
    mm = b.mm
    hoehe, lang = mm('portal_h'), BAURAUM_MM - 6
    kurz, rand = 2 * mm('fuehr_schraub_rand'), mm('fuehr_stoss_rand')
    loecher = [(mm(z) - mm(r), mm(z) + mm(r)) for z, r in fuehrung_loecher()]

    def abstand(z):
        """Abstand zum nächsten Lochrand, negativ im Loch."""
        return min([max(a - z, z - e) for a, e in loecher] or [float('inf')])

    def versuch(n):
        stoesse, unten = [], 0.0
        for k in range(1, n):
            lo = max(unten + kurz, hoehe - (n - k) * lang)
            hi = min(unten + lang, hoehe - (n - k) * kurz)
            if lo > hi:
                return None
            ideal = hoehe * k / n
            kandidaten = [lo + 0.5 * i for i in range(int((hi - lo) / 0.5) + 1)]
            unten = max(kandidaten, key=lambda z: (round(min(abstand(z), 3 * rand), 3), -abs(z - ideal)))
            stoesse.append(unten)
        return stoesse

    n0 = max(1, int(math.ceil(hoehe / lang)))
    loesungen = []
    for n in range(n0, n0 + 4):
        stoesse = versuch(n)
        if stoesse is not None:
            loesungen.append((n, stoesse, min([abstand(z) for z in stoesse] or [float('inf')])))
            if loesungen[-1][2] >= rand:
                break
    n, stoesse, _ = next((l for l in loesungen if l[2] >= rand), max(loesungen, key=lambda l: l[2]))
    return n, ['0 mm'] + [mm_text(z / 10.0) for z in stoesse] + ['portal_h']


def fuehrung_loecher():
    """Löcher in den Führungsschienen, an denen kein Stoß liegen darf: (z,
    Radius) als Ausdrücke. Die lange Schraube in den Oberholm und die beiden
    Stecklöcher der hinteren Tür. Die übrigen Schrauben verteilt das
    Schraubbild je Abschnitt mit Abstand zu den Enden."""
    return [('holm_z0 + holm_h / 2', 'schraube_loch / 2'),
            ('stift_z', '(steck_d + 0.5 mm) / 2'),
            ('steck_offen_z', '(steck_d + 0.5 mm) / 2')]


def fuehrung_namen(b, ende='vorn'):
    """Namen der Führungsabschnitte je Seite, `ende` = 'vorn' oder 'hinten'."""
    n, _ = fuehrung_abschnitte(b)
    return {seite: ['Fuehrung_{}_{}_{}'.format(ende, seite, k + 1) for k in range(n)]
            for seite in ('links', 'rechts')}


def alle_fuehrungen(b):
    namen = []
    for ende in ('vorn', 'hinten'):
        for liste in fuehrung_namen(b, ende).values():
            namen += liste
    return namen


def x_ende(ende, x0, x1):
    """x-Bereich vorn wie angegeben, hinten am Kasten gespiegelt (x -> innen_l - x)."""
    if ende == 'vorn':
        return x0, x1
    return 'innen_l - ({})'.format(x1), 'innen_l - ({})'.format(x0)


def tuer_bauen(b):
    """Je Tür zwei Führungsschienen mit Schlitz und die Tür. Vorn die Falltür in
    der Stellung `tuer_unten`, hinten eine gleiche Tür in der Stellung
    `tuer_hinten_unten`. Vor den Türen liegt keine Schwelle, der Boden geht
    flach durch die Türebene. Geschlossen steht jede Tür auf einem Anschlag in
    den Führungen (auf einem Dämpfer aus Moosgummi, Rev. 25), darunter bleibt
    auch beim Aufprall spalt_unten frei: Ein Schwanz oder eine
    Pfote am Boden wird nicht eingeklemmt."""
    n, grenzen = fuehrung_abschnitte(b)
    for ende, tuer, unten in (('vorn', 'Tuer', 'tuer_unten'),
                              ('hinten', 'Tuer_hinten', 'tuer_hinten_unten')):
        namen = fuehrung_namen(b, ende)
        fx0, fx1 = x_ende(ende, 'x_fuehr', '-span_d')
        sx0, sx1 = x_ende(ende, 'x_schlitz_v', 'x_schlitz_h')
        tx0, tx1 = x_ende(ende, 'tuer_x0', 'tuer_x1')
        for seite, y0, y1 in seiten('fuehr_y0', 'fuehr_y1'):
            for k, name in enumerate(namen[seite]):
                b.quader(name, fx0, fx1, y0, y1, grenzen[k], grenzen[k + 1], NEU, name)
        for seite, y0, y1 in seiten('fuehr_y0 - 1 mm', 'schlitz_y'):
            # Der Schlitz endet unten bei schlitz_unten, darauf klebt der Dämpfer.
            # Die Tür setzt auf ihn auf und bleibt auch ganz zusammengedrückt
            # spalt_unten über dem Boden stehen.
            b.quader('Schlitz_{}_{}'.format(ende, seite), sx0, sx1, y0, y1,
                     'schlitz_unten', 'portal_h + 1 mm', WEG, namen[seite])
            daempfer = 'Daempfer_{}_{}'.format(ende, seite)
            b.quader(daempfer, sx0, sx1, y0, y1, 'schlitz_unten', 'anschlag_z', NEU, daempfer)
        b.quader(tuer, tx0, tx1, '-tuer_b / 2', 'tuer_b / 2',
                 unten, '{} + tuer_h'.format(unten), NEU, tuer)
    b.zylinder_achse('Tuer_Riegelloch', 'x', {'y': '0 mm', 'z': 'tuer_unten + loch_h'},
                     'stift_d + 1 mm', 'tuer_x0 - 1 mm', 'tuer_x1 + 1 mm', WEG, 'Tuer')


def riegel_hinten_bauen(b):
    """Riegel der hinteren Tür per Hand: je Seite ein Steckbolzen von außen
    durch die Führung ins Heckbrett. Zwei Löcher je Seite: bei stift_z liegt
    der Bolzen über der geschlossenen Tür (verriegelt, wie vorn
    die Riegelstange), bei steck_offen_z unter der angehobenen Tür (hält sie offen,
    beide Hände frei zum Umsetzen). Bolzen in der Stellung `steck_z`."""
    namen = fuehrung_namen(b, 'hinten')
    rand_aussen = 'innen_l - (x_fuehr)'          # Außenseite der hinteren Führung
    for seite, y in (('links', 'steck_y'), ('rechts', '-steck_y')):
        for wo, z in (('zu', 'stift_z'), ('offen', 'steck_offen_z')):
            mitte = {'y': y, 'z': z}
            b.zylinder_achse('Steckloch_{}_{}'.format(wo, seite), 'x', mitte, 'steck_d + 0.5 mm',
                             'innen_l + span_d - 1 mm', rand_aussen + ' + 1 mm', WEG, namen[seite])
            b.zylinder_achse('Heckbrett_Steckloch_{}_{}'.format(wo, seite), 'x', mitte,
                             'steck_d + 0.5 mm', 'innen_l + span_d - steck_tief',
                             'innen_l + span_d + 1 mm', WEG, 'Heckbrett')
        koerper = 'Steckbolzen_' + seite
        mitte = {'y': y, 'z': 'steck_z'}
        b.zylinder_achse(koerper, 'x', mitte, 'steck_d',
                         'innen_l + span_d - steck_tief + 0.5 mm', rand_aussen, NEU, koerper)
        b.zylinder_achse(koerper + '_Kopf', 'x', mitte, 'steck_kopf_d',
                         rand_aussen, rand_aussen + ' + steck_kopf_l', DAZU, koerper)


# Rohre über das Dach (Name, y, z) in Fallenkoordinaten; am Heck ist y gespiegelt
ROHRE = [('Riegelstange', '0 mm', 'stift_z'), ('Spulenleitung', 'es_zul_y', 'kabel_z')]


def riegel_bauen(b):
    """Riegel (Rev. 27): Der Hubmagnet sitzt am Heck auf dem Dach, so weit wie
    möglich von der Eingangsspule. Eine Riegelstange aus GFK (kein Metall) läuft
    in einem GFK-Rohr über das Dach nach vorn, durch die Riegelführung und die
    Bohrung im Stirnbrett. Die Riegelführung (PETG) ist an die Innenseite des
    Stirnbretts geschraubt: unten die Führung der Stange und die Sockel der
    beiden Rohre, darüber eine Wand bis über die Spulennut. Sie deckt dort die
    Lücke der Abdeckleisten zu, aus der die Zuleitung der Eingangsspule kommt:
    In einem Kanal an der Seite zum Stirnbrett läuft sie nach unten ins zweite
    Rohr und darin nach hinten ins Gehäuse. Der Magnethalter am Heckbrett ist
    der alte Halter, um die Mitte der Falle gedreht (Gedreht), mit einem Stutzen
    für die Rohre; dazwischen Raum für Ankerende, Kupplung und Hub. Stange und
    Hubmagnet (Platzhalter) in der Stellung `riegel_zug`."""
    b.zylinder_achse('Stirnbrett_Riegelbohrung', 'x', {'y': '0 mm', 'z': 'stift_z'},
                     'stift_d + 0.5 mm', '-span_d - 1 mm', '1 mm', WEG, 'Stirnbrett')
    # Riegelführung vorn: Wand am Stirnbrett, dahinter der Block mit Führung und Rohrsockeln
    rf = 'Riegelfuehrung'
    b.quader(rf, '0 mm', 'halter_d', '-rf_y', 'rf_y', 'halter_z0', 'rf_z1', NEU, rf)
    b.quader(rf + '_Block', 'halter_d', 'rf_x1', '-rf_y', 'rf_y', 'halter_z0', 'rohr_z1', DAZU, rf)
    b.zylinder_achse(rf + '_Stangenfuehrung', 'x', {'y': '0 mm', 'z': 'stift_z'}, 'stift_d + spiel_gleit',
                     '-1 mm', 'rf_x1 + 1 mm', WEG, rf)
    for name, y, z in ROHRE:
        b.zylinder_achse('{}_Sockel_{}'.format(rf, name), 'x', {'y': y, 'z': z}, 'rohr_d + rohr_spiel',
                         'rf_x1 - rohr_sockel', 'rf_x1 + 1 mm', WEG, rf)
    # Zuleitung: aus der Lücke der Abdeckleisten im Kanal nach unten, dann ins Rohr
    innen = 'rohr_d - 2 * rohr_wand'
    b.quader(rf + '_Kanal', '-1 mm', 'rf_kanal', 'es_zul_y - es_zul_d / 2', 'es_zul_y + es_zul_d / 2',
             'kabel_z - ({}) / 2'.format(innen), 'es_nz1', WEG, rf)
    b.zylinder_achse(rf + '_Leitung', 'x', {'y': 'es_zul_y', 'z': 'kabel_z'}, innen,
                     '-1 mm', 'rf_x1 - rohr_sockel + 1 mm', WEG, rf)
    # Schrauben ins Stirnbrett: unten zwei durch den Block (Senkung von hinten),
    # oben zwei durch die Wand, gleiches Lochbild wie der Magnethalter am Heckbrett
    for k, y in enumerate(('halter_schraube_y', '-halter_schraube_y')):
        for z in ('stift_z', 'rf_schraube_z'):
            b.zylinder_achse('Schraube_{}_{}_{}'.format(rf, k + 1, 'unten' if z == 'stift_z' else 'oben'), 'x',
                             {'y': y, 'z': z}, 'schraube_loch', '-1 mm', 'halter_d + 1 mm', WEG, rf)
        b.zylinder_achse('Senkung_{}_{}'.format(rf, k + 1), 'x', {'y': y, 'z': 'stift_z'}, 'rf_senk',
                         'halter_d', 'rf_x1 + 1 mm', WEG, rf)

    # Magnethalter am Heckbrett (gedreht): Wand, Boden unter dem Magneten, Stutzen
    h, mh = am_heck(b), 'Magnethalter'
    h.quader(mh, '0 mm', 'halter_d', '-halter_y', 'halter_y',
             'halter_z0', 'stift_z + mag_h / 2 + halter_oben', NEU, mh)
    h.quader(mh + '_Boden', 'halter_d', 'halter_x2', '-halter_y', 'halter_y',
             'halter_z0', 'halter_z0 + halter_boden', DAZU, mh)
    stutzen = 'halter_x2 - halter_stutzen'
    h.quader(mh + '_Stutzen', stutzen, 'halter_x2', '-halter_y', 'halter_y', 'halter_z0', 'rohr_z1', DAZU, mh)
    h.zylinder_achse(mh + '_Stangenfuehrung', 'x', {'y': '0 mm', 'z': 'stift_z'}, 'stift_d + 1 mm',
                     stutzen + ' - 1 mm', 'halter_x2 - rohr_sockel + 1 mm', WEG, mh)
    for name, y, z in ROHRE:
        h.zylinder_achse('{}_Sockel_{}'.format(mh, name), 'x', {'y': '-({})'.format(y), 'z': z},
                         'rohr_d + rohr_spiel', 'halter_x2 - rohr_sockel', 'halter_x2 + 1 mm', WEG, mh)
    # Zuleitung: aus dem Rohr waagerecht in den Stutzen, dort nach oben zur
    # Kabelverschraubung im Gehäuseboden
    h.zylinder(mh + '_Austritt', SPULE_AUSTRITT_X, '-es_zul_y', 'rohr_d - 1 mm',
               'kabel_z - ({}) / 2'.format(innen), 'rohr_z1 + 1 mm', WEG, mh)
    h.zylinder_achse(mh + '_Leitung', 'x', {'y': '-es_zul_y', 'z': 'kabel_z'}, innen,
                     SPULE_AUSTRITT_X, 'halter_x2 - rohr_sockel + 1 mm', WEG, mh)
    # Schrauben durch die Wand ins Heckbrett, neben dem Magneten. Der Stutzen
    # steht davor: je Seite eine nach außen offene Aussparung (rf_senk hoch),
    # damit Kopf und Bit von vorn durchgehen
    for k, (y, y0, y1) in enumerate((('halter_schraube_y', 'halter_schraube_y - rf_senk / 2', 'halter_y + 1 mm'),
                                     ('-halter_schraube_y', '-halter_y - 1 mm', '-halter_schraube_y + rf_senk / 2'))):
        h.zylinder_achse('Schraube_{}_{}'.format(mh, k + 1), 'x', {'y': y, 'z': 'stift_z'},
                         'schraube_loch', '-1 mm', 'halter_d + 1 mm', WEG, mh)
        h.quader('Zugang_{}_{}'.format(mh, k + 1), stutzen + ' - 1 mm', 'halter_x2 + 1 mm', y0, y1,
                 'stift_z - rf_senk / 2', 'stift_z + rf_senk / 2', WEG, mh)
    h.quader('REF_Hubmagnet', 'mag_x0', 'mag_x0 + mag_l', '-mag_b / 2', 'mag_b / 2',
             'stift_z - mag_h / 2', 'stift_z + mag_h / 2', NEU, 'REF_Hubmagnet')

    # Riegelstange und Rohre (Kaufteile, GFK)
    b.zylinder_achse('Riegelstange', 'x', {'y': '0 mm', 'z': 'stift_z'}, 'stift_d',
                     'stift_spitze', 'stift_hinten', NEU, 'Riegelstange')
    for name, y, z in ROHRE:
        b.zylinder_achse('Rohr_' + name, 'x', {'y': y, 'z': z}, 'rohr_d', 'rohr_x0', 'rohr_x1',
                         NEU, 'Rohr_' + name, d_innen=innen)


def lueft_raster(b):
    """Lage der Lüftungslöcher in cm: (Spalten x, Dachreihen y)."""
    s = b.wert('lueft_raster')
    xs = raster(s, b.wert('innen_l') - s, s)
    ym = b.wert('lueft_y')
    ys = raster(-ym, ym, b.wert('lueft_raster_quer')) if ym > 0 else []
    return xs, ys


def ueber_dach(b):
    """Teile am Heck, die knapp über dem Dach sitzen (Name, x0, x1, y0, y1 in cm,
    Fallenkoordinaten): Kamerahaube (auf Moosgummi) und Magnethalter (schwebt
    halter_luft über dem ganz angehobenen Dach). Unter ihnen entfallen die
    Dachlöcher, statt zugedeckt zu werden (Rev. 18, Rev. 27)."""
    return [('Kamerahaube',) + heck_rechteck(b, 'kam_x0', 'kam_x1', 'kam_y0', 'kam_y1'),
            ('Magnethalter',) + heck_rechteck(b, '0 mm', 'halter_x2', '-halter_y', 'halter_y')]


def unter_teil(b, x, y):
    """Name des Teils, unter dem das Dachloch bei (x, y) in cm liegt oder dem es
    näher als 1 mm kommt, sonst None."""
    r = b.wert('lueft_d / 2 + 1 mm')
    for name, x0, x1, y0, y1 in ueber_dach(b):
        if x + r > x0 and x - r < x1 and y + r > y0 and y - r < y1:
            return name
    return None


def dach_ausnahmen(b):
    """Dachlöcher des Rasters, die entfallen (x, y in cm): die unter Kamerahaube
    und Magnethalter. Dort wären sie zugedeckt."""
    xs, ys = lueft_raster(b)
    return [(x, y) for y in ys for x in xs if unter_teil(b, x, y)]


def dachloecher(b):
    """Lüftungslöcher im Dach (x, y in cm): das Raster ohne die Löcher unter
    Kamerahaube und Magnethalter. Eine Quelle für Modell, Bericht und Zuschnitt."""
    xs, ys = lueft_raster(b)
    return [(x, y) for y in ys for x in xs if not unter_teil(b, x, y)]


def lueftung_bauen(b):
    """Lüftungslöcher nur im Polycarbonat: zwei Reihen in jeder Seitenwand
    (unten und knapp unter den Oberholmen) und ein Feld im Dach zwischen den
    Oberholmen, ohne die Löcher unter Kamerahaube und Magnethalter. Gibt (Löcher
    Seitenwände gesamt, Löcher Dach) zurück."""
    xs, _ = lueft_raster(b)
    seite = [{'x': x, 'z': z} for z in (b.wert('lueft_z1'), b.wert('lueft_z2')) for x in xs]
    b.loecher('Lueftung_Seitenwaende', 'y', seite, 'lueft_d',
              ['Seitenwand_links', 'Seitenwand_rechts'])
    dach = [{'x': x, 'y': y} for x, y in dachloecher(b)]
    if dach:
        b.loecher('Lueftung_Dach', 'z', dach, 'lueft_d', ['Dach'])
    return 2 * len(seite), len(dach)


def schraubbild(b):
    """Lage aller Spax-Schrauben durch Polycarbonat und Türführung, in cm. Eine
    Quelle für Bohrungen, Bericht und Bohrplan (docs/07). Die Seitenwände
    stecken in Nuten und haben keine Schrauben."""
    w = b.wert
    abst, rand = w('schraub_abst'), w('schraub_rand')
    s = {}
    # Dachleisten (x, y), Rev. 26: durch die Leiste in den Oberholm, außen neben
    # dem Falz. Das Dach selbst hat keine Schrauben mehr.
    yd = w('dl_schraube_y')
    s['dachleiste'] = [(x, y) for y in (yd, -yd) for _, x0, x1 in dachleisten()
                       for x in verteilt(w(x0) + rand, w(x1) - rand, abst)]
    # Führungsschienen bei y = ±schraube_y ins Stirnbrett, je Abschnitt verteilt.
    # Eine lange Schraube je Seite geht durch Schiene und Stirnbrett bis in den
    # Oberholm und hält ihn vorn. Die übrigen meiden die Dachnut im Stirnbrett.
    n, grenzen = fuehrung_abschnitte(b)
    r = w('fuehr_schraub_rand')
    holm = w('holm_z0 + holm_h / 2')
    nut0 = w('dach_z0 - nut_spiel / 2 - spax_d / 2') - 0.1
    nut1 = w('dach_nut_z1 + spax_d / 2') + 0.1
    # Rev. 23: Die Spitzen erreichen fast die Rückseite, also auch nicht in
    # die obere Spulennut der Eingangsspule
    es0 = w('es_nz0 - spax_d / 2') - 0.2
    es1 = w('es_nz1 + spax_d / 2') + 0.2
    s['fuehrung_holm_z'] = holm
    s['fuehrung_abschnitte'] = []
    for k in range(n):
        z0, z1 = w(grenzen[k]), w(grenzen[k + 1])
        zs = [z for z in verteilt(z0 + r, z1 - r, abst)
              if not (nut0 <= z <= nut1) and not (es0 <= z <= es1) and abs(z - holm) >= 1.5]
        s['fuehrung_abschnitte'].append(zs + ([holm] if z0 <= holm < z1 else []))
    s['fuehrung_z'] = sorted(z for zs in s['fuehrung_abschnitte'] for z in zs)
    return s


def verschraubung_bauen(b):
    """Schraublöcher Ø schraube_loch in den Dachleisten und den
    Führungsschienen. Lage beim Skriptlauf fest."""
    s = schraubbild(b)
    leisten = [{'x': x, 'y': y} for x, y in s['dachleiste']]
    b.loecher('Schrauben_Dachleiste', 'z', leisten, 'schraube_loch', alle_dachleisten())
    y = b.wert('schraube_y')
    fuehrung = [{'y': v, 'z': z} for v in (y, -y) for z in s['fuehrung_z']]
    b.loecher('Schrauben_Fuehrung', 'x', fuehrung, 'schraube_loch', alle_fuehrungen(b))
    # Boden von unten in Stirn- und Heckbrett: je Seite eine Spax außen neben der
    # Spulennut (Rev. 23, innen liegt unter dem Stirnbrett die Quernut der
    # Eingangsspule), Loch im Boden und Vorbohrung mittig in der Kante. Hinten an
    # der gleichen Stelle.
    for brett, x in (('Stirnbrett', '-span_d / 2'), ('Heckbrett', 'innen_l + span_d / 2')):
        for seite, yb in (('links', 'boden_schraube_y'), ('rechts', '-boden_schraube_y')):
            b.zylinder('Schraube_Boden_{}_{}'.format(brett, seite), x, yb, 'schraube_loch',
                       '-span_d - 1 mm', '1 mm', WEG, 'Boden')
            b.zylinder('Vorbohrung_Boden_{}_{}'.format(brett, seite), x, yb, 'vorbohr_kante',
                       '-1 mm', 'spax_l_boden - span_d', WEG, brett)


def abstand_rechteck(u, v, u0, u1, v0, v1):
    """Abstand eines Punkts (u, v) zu einem achsparallelen Rechteck, 0 = darin."""
    du = max(u0 - u, 0, u - u1)
    dv = max(v0 - v, 0, v - v1)
    return math.hypot(du, dv)


def lichtschranke_bauen(b):
    """Bohrungen für die M8-Fassungen: A am Eingang, B am Napf."""
    for name, x, z in LICHTSCHRANKEN:
        b.zylinder_achse('Lichtschranke_' + name, 'y', {'x': x, 'z': z}, 'ls_loch',
                         None, None, WEG, ['Seitenwand_links', 'Seitenwand_rechts'], durch=True)


def chipleser_referenz_bauen(b):
    """Napf als Platzhalter, um die Lage im Innenraum zu prüfen."""
    b.zylinder('REF_Napf', 'napf_x', '0 mm', 'napf_d', '0 mm', 'napf_h', NEU, 'REF_Napf')
    b.zylinder('REF_Napf_Mulde', 'napf_x', '0 mm', 'napf_d - 12 mm', '8 mm', 'napf_h + 1 mm',
               WEG, 'REF_Napf')


def ls_bauteile_bauen(b):
    """Sender und Empfänger der Lichtschranken auf beiden Seiten, am äußeren Ende
    des Röhrchens in ihrer Abdeckung (ab Rev. 15). Platzhalter."""
    for name, x, z in LICHTSCHRANKEN:
        for seite, a0, a1 in (('links', 'lsh_y_b', 'lsh_y_e'),
                              ('rechts', '-lsh_y_e', '-lsh_y_b')):
            koerper = 'REF_LS_{}_{}'.format(name, seite)
            b.zylinder_achse(koerper, 'y', {'x': x, 'z': z}, 'ls_bauteil_d',
                             a0, a1, NEU, koerper)


# Abdeckleisten der Eingangsspule (Name, x0, x1, y0, y1, z0, z1): eine Quelle für
# Modell, Bericht und Prüfung. Im Stirnbrett von der Wicklung bis bündig mit der
# Rückseite, im Boden von der Wicklung bis bündig mit der Oberseite. Die Leisten im
# Stirnbrett werden am liegenden Brett gesetzt, vor dem Zusammenbau; oben bleibt die
# Lücke für die Zuleitung. Im Boden nur eine Leiste in der Türöffnung: Unter dem
# Stirnbrett bleibt die Quernut über der Wicklung ein geschlossener Kanal (dorthin
# käme nach dem Aufsetzen keine Leiste mehr), die Fuge Stirnbrett–Boden wird außen
# mit Silikon abgedichtet.
_ES_SEITE = ('es_ny0 + es_leiste_spiel', 'es_ny1 - es_leiste_spiel')
_ES_OBEN = ('es_nz0 + es_leiste_spiel', 'es_nz1 - es_leiste_spiel')
_ES_HALB = '(es_nz1 - es_leiste_spiel) / 2'
SPULENLEISTEN = [
    ('Spulenleiste_links_unten', 'es_lx0', '0 mm', _ES_SEITE[0], _ES_SEITE[1],
     '0 mm', _ES_HALB + ' - es_leiste_stoss / 2'),
    ('Spulenleiste_links_oben', 'es_lx0', '0 mm', _ES_SEITE[0], _ES_SEITE[1],
     _ES_HALB + ' + es_leiste_stoss / 2', _ES_OBEN[1]),
    ('Spulenleiste_rechts_unten', 'es_lx0', '0 mm', '-({})'.format(_ES_SEITE[1]), '-({})'.format(_ES_SEITE[0]),
     '0 mm', _ES_HALB + ' - es_leiste_stoss / 2'),
    ('Spulenleiste_rechts_oben', 'es_lx0', '0 mm', '-({})'.format(_ES_SEITE[1]), '-({})'.format(_ES_SEITE[0]),
     _ES_HALB + ' + es_leiste_stoss / 2', _ES_OBEN[1]),
    ('Spulenleiste_oben_links', 'es_lx0', '0 mm', 'es_zul_y + es_zul_luecke / 2',
     _ES_SEITE[0] + ' - es_leiste_stoss', _ES_OBEN[0], _ES_OBEN[1]),
    ('Spulenleiste_oben_rechts', 'es_lx0', '0 mm', '-({} - es_leiste_stoss)'.format(_ES_SEITE[0]),
     'es_zul_y - es_zul_luecke / 2', _ES_OBEN[0], _ES_OBEN[1]),
    ('Spulenleiste_Boden', 'es_bx0 + es_leiste_spiel', 'es_bx1 - es_leiste_spiel',
     '-(oeffnung_b / 2 - es_leiste_spiel)', 'oeffnung_b / 2 - es_leiste_spiel', 'es_lz0', '0 mm'),
]


def eingangsspule_bauen(b):
    """Eingangsspule (Rev. 23): die gekaufte Rahmenantenne direkt am Eingang, im
    Gerüst versteckt. Die Katze läuft beim Hereinkommen durch sie hindurch.
    Die Wicklung liegt am Grund einer U-Nut in der Rückseite des Stirnbretts
    (zwei senkrechte Schenkel bis zur Unterkante, oben quer über der Tür) und
    mit dem unteren Schenkel in einer Quernut im Boden, genau unter der Nut im
    Stirnbrett. Außerhalb der Türöffnung deckt das Stirnbrett die Quernut zu.
    Abdeckleisten füllen die Nuten bündig (in Silikon gesetzt), im Boden in der
    Türöffnung, wo die Katze darüber läuft. Einbau: Spule in die Nut des
    liegenden Stirnbretts legen, Leisten setzen, der untere Schenkel steht unten
    über. Das Stirnbrett kommt als erstes Brett senkrecht auf den Boden, dabei
    taucht der Schenkel in die Quernut ein; Seitenwände und Dach kommen danach
    von hinten, das Heckbrett zuletzt."""
    for seite, y0, y1 in seiten('es_ny0', 'es_ny1'):
        b.quader('Spulennut_Stirnbrett_' + seite, 'es_x0', '1 mm', y0, y1, '-1 mm', 'es_nz1',
                 WEG, 'Stirnbrett')
    b.quader('Spulennut_Stirnbrett_oben', 'es_x0', '1 mm', '-es_ny1', 'es_ny1', 'es_nz0', 'es_nz1',
             WEG, 'Stirnbrett')
    b.quader('Spulennut_Boden', 'es_bx0', 'es_bx1', '-es_ny1', 'es_ny1', 'es_z0', '1 mm', WEG, 'Boden')
    b.quader('REF_Eingangsspule', 'es_x0', 'es_x1', '-es_ya', 'es_ya', 'es_z0', 'es_z1',
             NEU, 'REF_Eingangsspule')
    b.quader('REF_Eingangsspule_Oeffnung', 'es_x0 - 1 mm', 'es_x1 + 1 mm', '-es_yi', 'es_yi',
             'es_zi0', 'es_zi1', WEG, 'REF_Eingangsspule')
    for name, x0, x1, y0, y1, z0, z1 in SPULENLEISTEN:
        b.quader(name, x0, x1, y0, y1, z0, z1, NEU, name)


def bohrlehre_magnethalter(app, design, b):
    """Lochbild der Riegelführung an der Innenseite des Stirnbretts (4 Schrauben
    + Mitte Riegelbohrung) als dünne Platte mit dem Umriss ihrer Wand, unten
    bis aufs Dach verlängert: Die Lehre steht auf dem Dach (die Wand endet
    höher, über dem ganz angehobenen Dach). Am Heckbrett gilt sie auch für den
    Magnethalter (Rev. 27): dort nur die unteren zwei Löcher. Ausgeblendet."""
    komp = b.teil('Bohrlehre_Magnethalter')
    ebenen = komp.constructionPlanes
    e_in = ebenen.createInput()
    e_in.setByOffset(komp.yZConstructionPlane, VI('-120 mm'))
    ebene = ebenen.add(e_in)
    ebene.name = 'Ebene_Bohrlehre'
    ebene.isLightBulbOn = False
    sk = komp.sketches.add(ebene)
    sk.name = 'Skizze_Bohrlehre_Magnethalter'
    x_e = ebene.geometry.origin.x

    def s(y, z):
        q = sk.modelToSketchSpace(adsk.core.Point3D.create(x_e, y, z))
        return P(q.x, q.y)

    z = b.wert('stift_z')
    ys = b.wert('halter_schraube_y')
    kreise = sk.sketchCurves.sketchCircles
    for y in (-ys, ys):
        for zs in (z, b.wert('rf_schraube_z')):
            kreise.addByCenterRadius(s(y, zs), b.wert('schraube_loch') / 2)
    kreise.addByCenterRadius(s(0, z), 0.15)    # Ø 3 mm: Mitte Riegelbohrung anzeichnen
    hy = b.wert('rf_y')
    sk.sketchCurves.sketchLines.addTwoPointRectangle(
        s(-hy, b.wert('dach_oben')), s(hy, b.wert('rf_z1')))
    prof = max((sk.profiles.item(i) for i in range(sk.profiles.count)),
               key=lambda p: p.areaProperties().area)
    ext = komp.features.extrudeFeatures.addSimple(prof, VI('3 mm'), NEU)
    lehre = ext.bodies.item(0)
    lehre.name = 'Bohrlehre_Magnethalter'
    material_zuweisen(app, design, lehre, 'PLA')
    lehre.isLightBulbOn = False
    return lehre


# --- Elektronik (Rev. 12, Schaltung in docs/10) ---------------------------------

def mm_text(cm):
    """Wert in cm -> Ausdruck in mm, für Lagen, die beim Skriptlauf feststehen."""
    return '{:.3f} mm'.format(cm * 10.0)


def fuss_schrauben(b):
    """Schrauben der Dachleisten unter den Gehäusefüßen in cm, je Seite, in
    gedrehten Koordinaten wie das Gehäuse (Rev. 27, siehe Gedreht): x ab dem
    Heckbrett, Seite 'links' = +y gedreht = rechts von der Tür aus gesehen.
    Sie werden durch längere ersetzt, die auch den Fuß halten."""
    x0, x1, lang = b.wert('fuss_x0'), b.wert('fuss_x1'), b.wert('innen_l')
    gedreht = [(lang - x, -y) for x, y in schraubbild(b)['dachleiste']]
    return {seite: [(x, y) for x, y in gedreht if x0 < x < x1 and y * vz > 0]
            for seite, vz in (('links', 1), ('rechts', -1))}


def auflage_flaechen(b):
    """Grundflächen der Teile, die auf oder knapp über dem Dach liegen: (Name,
    x0, x1, y0, y1) in cm, Fallenkoordinaten. Sie dürfen kein Lüftungsloch
    zudecken. Die Gehäusefüße stehen seit Rev. 26 auf den Dachleisten, deren
    Lippe liegt auf dem Dach. Dazu Riegelführung, Magnethalter und Kamerahaube."""
    w = b.wert
    lippen = [(n.format(seite), w(x0), w(x1), *sorted((vz * w('dl_y0'), vz * w('dach_y'))))
              for seite, vz in (('links', 1), ('rechts', -1)) for n, x0, x1 in dachleisten()]
    return lippen + [('Riegelfuehrung', 0.0, w('rf_x1'), -w('rf_y'), w('rf_y'))] + ueber_dach(b)


def kamera_lage(b):
    """Geneigte Kamera, Halteplatten und IR-Strahler in der Ebene x-z (cm), in
    gedrehten Koordinaten (x ab dem Heckbrett, Rev. 27). Kamera und Strahler
    sind um kam_neigung zur Tür hin geneigt. Ihre tiefste
    Stelle liegt kam_luft über dem Dach, die Objektiv- bzw. LED-Front bei
    kam_ox. Eine Quelle für Modell und Bericht."""
    w = b.wert
    th = b.winkel('kam_neigung')
    a = (math.sin(th), -math.cos(th))       # Blickrichtung: schräg zur Tür hin nach unten
    e = (math.cos(th), math.sin(th))        # entlang der Platine, zur Tür hin nach oben

    def ecken(s0, s1, t0, t1, ox, oz):
        return [{'x': ox + s * e[0] + t * a[0], 'z': oz + s * e[1] + t * a[1]}
                for s, t in ((s0, t0), (s1, t0), (s1, t1), (s0, t1))]

    def tiefste(s0, s1, t0, t1):
        return min(s * e[1] + t * a[1] for s in (s0, s1) for t in (t0, t1))

    boden = w('dach_oben + kam_luft')
    h0, h1 = -w('kam_halter_abst + kam_halter_d'), -w('kam_halter_abst')
    pl, pd, ob, oh = w('kam_pl'), w('kam_pd'), w('kam_ob'), w('kam_oh')
    fb, fh = w('kam_fb'), w('kam_fh')
    # Kamera, Ursprung = Mitte der Platinenrückseite. Auf der Platine der Block
    # des IR-Sperrfilters, darauf Objektivhalter und Objektiv.
    bloecke = [(-pl / 2, pl / 2, 0, pd), (-ob / 2, ob / 2, pd, oh)]
    if fh > pd:
        bloecke.append((-fb / 2, fb / 2, pd, fh))
    ox = w('kam_ox') - oh * a[0]
    oz = boden - min(tiefste(*k) for k in bloecke)
    lage = {'platine': ecken(-pl / 2, pl / 2, 0, pd, ox, oz),
            'objektiv': ecken(-ob / 2, ob / 2, pd - 0.05, oh, ox, oz),
            'halter': ecken(-pl / 2, pl / 2, h0, h1, ox, oz),
            'linse': (ox + oh * a[0], oz + oh * a[1]),
            'neigung': th}
    if fh > pd:
        lage['filter'] = ecken(-fb / 2, fb / 2, pd - 0.05, fh, ox, oz)
    # IR-Strahler, gleich geneigt
    il, idk = w('ir_l'), w('ir_d')
    ix = w('kam_ox') - idk * a[0]
    iz = boden - tiefste(-il / 2, il / 2, 0, idk)
    lage['ir'] = ecken(-il / 2, il / 2, 0, idk, ix, iz)
    lage['ir_halter'] = ecken(-il / 2 - 0.1, il / 2 + 0.1, h0, h1, ix, iz)
    return lage


def gehaeuse_bauen(b):
    """Elektronikgehäuse hinten auf dem Dach, direkt vor dem Heckbrett (Rev. 27,
    vorher hinter dem Stirnbrett; docs/07, Elektronik auf dem Dach). Gebaut in
    gedrehten Koordinaten (Gedreht): x ab dem Heckbrett, 'links' (+y) liegt von
    der Tür aus gesehen rechts. Dort das Akkufach mit Klappe: Scharnier am
    Heckbrett, geöffnet lehnt die Klappe daran, ein Magnet hält sie zu.
    Daneben das Elektronikfach mit verschraubtem Deckel, darauf Taster und
    Kippschalter. Das Gehäuse steht auf zwei Füßen, geh_luft über dem Dach: Die
    Lüftungslöcher bleiben frei, darunter sitzen Magnethalter, Rohre und
    Kamerahaube. Die Füße stehen auf den Dachleisten neben dem Gehäuse und
    greifen mit einem Arm unter seinen Boden. Sie sind durch die Dachleisten in
    die Oberholme geschraubt, das Gehäuse zusätzlich ins Heckbrett."""
    b = am_heck(b)
    geh, deckel, klappe = 'Gehaeuse_Elektronik', 'Deckel_Elektronik', 'Klappe_Akkufach'
    b.quader(geh, '0 mm', 'geh_x1', '-geh_y', 'geh_y', 'geh_z0', 'geh_z1', NEU, geh)
    b.quader(geh + '_Innenraum', 'geh_wand', 'geh_x1 - geh_wand', '-geh_y + geh_wand',
             'geh_y - geh_wand', 'geh_boden_z', 'geh_z1 + 1 mm', WEG, geh)
    b.quader(geh + '_Trennwand', '0 mm', 'geh_x1', 'elek_y1', 'akku_y0', 'geh_z0', 'geh_z1', DAZU, geh)
    # Schraubdome für den Deckel in den Ecken des Elektronikfachs
    for k, (x, y) in enumerate((x, y) for x in DOM_X for y in DOM_Y):
        b.quader('Dom_{}'.format(k + 1), '({}) - dom_a / 2'.format(x), '({}) + dom_a / 2'.format(x),
                 '({}) - dom_a / 2'.format(y), '({}) + dom_a / 2'.format(y),
                 'geh_boden_z - 0.5 mm', 'geh_z1', DAZU, geh)
        b.zylinder('Dom_Einsatz_{}'.format(k + 1), x, y, 'm3_einsatz',
                   'geh_z1 - m3_tief', 'geh_z1 + 1 mm', WEG, geh)
    # Säule mit Magnettasche an der Rückwand des Akkufachs, Gegenstück in der Klappe
    b.quader('Magnetsaeule', 'geh_x1 - geh_wand - 10 mm', 'geh_x1 - geh_wand + 0.5 mm',
             'magnet_y - 6 mm', 'magnet_y + 6 mm', 'geh_boden_z - 0.5 mm', 'geh_z1', DAZU, geh)
    b.zylinder('Magnettasche_Gehaeuse', 'geh_x1 - geh_wand - 5 mm', 'magnet_y', 'magnet_d',
               'geh_z1 - magnet_t', 'geh_z1 + 1 mm', WEG, geh)
    # Kabel: Verschraubungen im Boden und in der Stirnseite, Akkuleitung durch
    # die Trennwand, Ablauf im Akkufach
    unten = ('geh_z0 - 1 mm', 'geh_boden_z + 1 mm')
    for name, x, y in GEH_BODEN_LOECHER:
        b.zylinder(name, x, y, 'verschr_loch', unten[0], unten[1], WEG, geh)
    b.zylinder_achse('Verschraubung_Kanal_links', 'y', {'x': GEH_SEITE_LOCH[0], 'z': GEH_SEITE_LOCH[1]},
                     'verschr_loch', '-geh_y - 1 mm', '-geh_y + geh_wand + 1 mm', WEG, geh)
    b.zylinder_achse('Durchfuehrung_Akkuleitung', 'y', {'x': 'geh_x1 / 2', 'z': 'geh_boden_z + 6 mm'},
                     '8 mm', 'elek_y1 - 1 mm', 'akku_y0 + 1 mm', WEG, geh)
    b.zylinder('Ablauf_Akkufach', 'geh_x1 / 2 - 5 mm', '(akku_y0 + fuss_ya) / 2', '5 mm',
               unten[0], unten[1], WEG, geh)
    # Zwei Schrauben von innen ins Heckbrett (Bohrlehre_Gehaeuse)
    for k, y in enumerate(STIRN_SCHRAUBEN_Y):
        b.zylinder_achse('Schraube_Heckbrett_{}'.format(k + 1), 'x',
                         {'y': y, 'z': 'geh_z1 - stirn_schraube_z'}, 'schraube_loch',
                         '-1 mm', 'geh_wand + 1 mm', WEG, geh)

    # Deckel des Elektronikfachs mit Taster und Kippschalter
    oben = ('geh_z1 - 1 mm', 'geh_z1 + deckel_d + 1 mm')
    b.quader(deckel, '0 mm', 'geh_x1', '-geh_y', 'trenn_y - deckel_spalt / 2',
             'geh_z1', 'geh_z1 + deckel_d', NEU, deckel)
    for k, (x, y) in enumerate((x, y) for x in DOM_X for y in DOM_Y):
        b.zylinder('Deckel_Schraube_{}'.format(k + 1), x, y, 'm3_loch', oben[0], oben[1], WEG, deckel)
    b.zylinder('Deckel_Taster', 'bedien_x', 'taster_y', 'taster_loch', oben[0], oben[1], WEG, deckel)
    b.zylinder('Deckel_Kippschalter', 'bedien_x', 'kipp_y', 'kipp_loch', oben[0], oben[1], WEG, deckel)

    # Klappe des Akkufachs mit Scharnier am Heckbrett und Regenschürze an der Stirnseite
    b.quader(klappe, '0 mm', 'geh_x1 + klappe_griff', 'trenn_y + deckel_spalt / 2', 'geh_y + geh_wand',
             'geh_z1', 'geh_z1 + deckel_d', NEU, klappe)
    b.quader('Klappe_Schuerze', 'sch_d + sch_spiel', 'geh_x1 + klappe_griff', 'geh_y + 0.5 mm',
             'geh_y + geh_wand', 'geh_z1 - klappe_schuerze', 'geh_z1 + 0.5 mm', DAZU, klappe)
    b.zylinder('Magnettasche_Klappe', 'geh_x1 - geh_wand - 5 mm', 'magnet_y', 'magnet_d',
               'geh_z1 - 1 mm', 'geh_z1 + magnet_t', WEG, klappe)
    # Gelenkaugen am Gehäuse an beiden Enden; dort ist die Klappe vorn bis zu
    # ihrem Rand ausgespart, sonst schwenkt sie beim Öffnen in die Trennwand
    achse = {'x': 'sch_x', 'z': 'sch_z'}
    augen = (('akku_y0', 'akku_y0 + sch_auge', 'trenn_y', 'akku_y0 + sch_auge + sch_spiel'),
             ('geh_y - sch_auge', 'geh_y', 'geh_y - sch_auge - sch_spiel', 'geh_y + geh_wand + 1 mm'))
    for k, (y0, y1, a0, a1) in enumerate(augen):
        b.zylinder_achse('Scharnier_Gehaeuse_{}'.format(k + 1), 'y', achse, 'sch_d', y0, y1, DAZU, geh)
        b.quader('Klappe_Aussparung_{}'.format(k + 1), '-1 mm', 'sch_d + sch_spiel', a0, a1,
                 'geh_z1 - 1 mm', 'geh_z1 + deckel_d + 1 mm', WEG, klappe)
    y0, y1 = 'akku_y0 + sch_auge + sch_spiel', 'geh_y - sch_auge - sch_spiel'
    b.zylinder_achse('Scharnier_Klappe', 'y', achse, 'sch_d', y0, y1, DAZU, klappe)
    b.quader('Aussparung_Scharnier', '-1 mm', 'sch_d + sch_spiel',
             '({}) - sch_spiel'.format(y0), '({}) + sch_spiel'.format(y1),
             'sch_z - sch_d / 2 - sch_spiel', 'geh_z1 + 1 mm', WEG, geh)
    b.zylinder_achse('Scharnier_Bohrung', 'y', achse, 'sch_stift + spiel_gleit',
                     'akku_y0 - 1 mm', 'geh_y + 1 mm', WEG, [geh, klappe])
    b.zylinder_achse('Scharnierstift', 'y', achse, 'sch_stift', 'akku_y0 + 0.5 mm', 'geh_y - 0.5 mm',
                     NEU, 'Scharnierstift')

    # Füße auf den Dachleisten, mit einem Arm unter dem Gehäuseboden. Die
    # Schraube der Dachleiste darunter wird durch eine längere ersetzt, die
    # durch den Fuß geht. Das Gehäuse ist mit M4 auf die Arme geschraubt.
    fs = fuss_schrauben(b)
    arme = dict((seite, (y0, y1)) for seite, y0, y1 in seiten('fuss_ya', 'fuss_y0 + 1 mm'))
    for seite, y0, y1 in seiten('fuss_y0', 'fuss_y1'):
        fuss = 'Fuss_Gehaeuse_' + seite
        b.quader(fuss, 'fuss_x0', 'fuss_x1', y0, y1, 'dl_z1', 'geh_z0', NEU, fuss)
        b.quader(fuss + '_Arm', 'fuss_x0', 'fuss_x1', arme[seite][0], arme[seite][1],
                 'geh_z0 - fuss_arm', 'geh_z0', DAZU, fuss)
        for x, y in fs[seite]:
            b.zylinder(fuss + '_Senkung', mm_text(x), mm_text(y), 'fuss_senk',
                       'dl_z1 + fuss_steg', 'geh_z0 + 1 mm', WEG, fuss)
            b.zylinder(fuss + '_Schraube', mm_text(x), mm_text(y), 'schraube_loch',
                       'dl_z1 - 1 mm', 'dl_z1 + fuss_steg + 1 mm', WEG, fuss)
        y = 'fuss_ey' if seite == 'links' else '-fuss_ey'
        for k, x in enumerate(FUSS_EINSATZ_X):
            b.zylinder('{}_Einsatz_{}'.format(fuss, k + 1), x, y, 'm4_einsatz',
                       'geh_z0 - m4_tief', 'geh_z0 + 1 mm', WEG, fuss)
            b.zylinder('Loch_{}_{}'.format(fuss, k + 1), x, y, 'm4_loch',
                       unten[0], unten[1], WEG, geh)

    # Platzhalter der Elektronik, nur zur Kontrolle der Lage (docs/10)
    b.quader('REF_Akkuplatte', 'geh_x1 / 2 - platte_b / 2', 'geh_x1 / 2 + platte_b / 2',
             'akku_y0', 'akku_y0 + platte_d', 'geh_boden_z + platte_z',
             'geh_boden_z + platte_z + platte_l', NEU, 'REF_Akkuplatte')
    b.quader('REF_Akku_NPF', 'geh_x1 / 2 - akku_b / 2', 'geh_x1 / 2 + akku_b / 2',
             'akku_y0 + platte_d', 'akku_y0 + platte_d + akku_h', 'geh_boden_z + platte_z + 2 mm',
             'geh_boden_z + platte_z + 2 mm + akku_l', NEU, 'REF_Akku_NPF')
    xr, yr = 'geh_x1 - geh_wand - 8 mm', '-geh_y + geh_wand + 10 mm'
    zp = 'geh_boden_z + bolzen_h'
    b.quader('REF_HAT_SIM7600', xr + ' - hat_l', xr, yr, yr + ' + hat_b', zp, zp + ' + hat_h',
             NEU, 'REF_HAT_SIM7600')
    b.quader('REF_Pi_Zero', xr + ' - pi_l', xr, '-45 mm', '-45 mm + pi_b', zp, zp + ' + pi_h',
             NEU, 'REF_Pi_Zero')
    zr = 'geh_boden_z + raster_z'
    zb = zr + ' + 1.6 mm'
    b.quader('REF_Lochraster', 'geh_wand + 7 mm', 'geh_wand + 7 mm + raster_l', yr, yr + ' + raster_b',
             zr, zb, NEU, 'REF_Lochraster')
    b.quader('REF_ESP32_Board', 'geh_wand + 13 mm', 'geh_wand + 13 mm + esp_l', '-108 mm',
             '-108 mm + esp_b', zb, zb + ' + esp_h', NEU, 'REF_ESP32_Board')
    b.quader('REF_Wandler_5V', 'geh_wand + 13 mm', 'geh_wand + 13 mm + wandler_l', '-75 mm',
             '-75 mm + wandler_b', zb, zb + ' + 7 mm', NEU, 'REF_Wandler_5V')
    b.quader('REF_Funkempfaenger', 'geh_wand + 42 mm', 'geh_wand + 42 mm + funk_l', '-75 mm',
             '-75 mm + funk_b', zb, zb + ' + 6 mm', NEU, 'REF_Funkempfaenger')
    b.quader('REF_LTE_Antenne', 'geh_x1 - geh_wand - 1.5 mm', 'geh_x1 - geh_wand',
             '-geh_y + geh_wand + 12 mm', '-geh_y + geh_wand + 12 mm + lte_l',
             'geh_z1 - 35 mm', 'geh_z1 - 35 mm + lte_b', NEU, 'REF_LTE_Antenne')
    b.zylinder('REF_Taster', 'bedien_x', 'taster_y', 'taster_loch - 0.2 mm',
               'geh_z1 - taster_tief', 'geh_z1 + deckel_d', NEU, 'REF_Taster')
    b.zylinder('REF_Taster_Ring', 'bedien_x', 'taster_y', 'taster_loch + 3 mm',
               'geh_z1 + deckel_d', 'geh_z1 + deckel_d + 2 mm', DAZU, 'REF_Taster')
    b.quader('REF_Kippschalter', 'bedien_x - 6.5 mm', 'bedien_x + 6.5 mm', 'kipp_y - 4 mm',
             'kipp_y + 4 mm', 'geh_z1 - 15 mm', 'geh_z1 - 0.5 mm', NEU, 'REF_Kippschalter')
    b.zylinder('REF_Kippschalter_Hebel', 'bedien_x', 'kipp_y', 'kipp_loch - 0.5 mm',
               'geh_z1 - 1 mm', 'geh_z1 + deckel_d + 14 mm', DAZU, 'REF_Kippschalter')


def kamera_bauen(b):
    """Kamerahaube unter dem Gehäuse, vor dem Heckbrett neben dem Magnethalter
    (Rev. 27, gedreht wie das Gehäuse): in der Mitte das Kamerafach, an den
    Seiten je ein IR-Fach. Die Dachlöcher unter der Haube entfallen
    (dachloecher). Die Wände gehen bis aufs Dach (Moosgummi), damit sich die
    IR-LEDs nicht im Dach spiegeln. Kamera (Arducam B0423, hochkant) und
    IR-Strahler sind um kam_neigung zur Tür hin geneigt und blicken schräg
    durch das Dach in die Falle. Die Haube ist von innen an den Gehäuseboden
    geschraubt."""
    b = am_heck(b)
    haube, geh = 'Kamerahaube', 'Gehaeuse_Elektronik'
    b.quader(haube, 'kam_x0', 'kam_x1', 'kam_y0', 'kam_y1', 'kam_z0', 'geh_z0', NEU, haube)
    faecher = (('IR_rechts', 'kam_y0 + kam_wand', 'kam_y0 + kam_wand + ir_fach', 'ir_halter'),
               ('Kamera', 'kam_fy0', 'kam_fy1', 'halter'),
               ('IR_links', 'kam_y1 - kam_wand - ir_fach', 'kam_y1 - kam_wand', 'ir_halter'))
    for fach, y0, y1, _ in faecher:
        b.quader('Kamerahaube_Fach_' + fach, 'kam_x0 + kam_wand', 'kam_x1 - kam_wand', y0, y1,
                 'kam_z0 - 1 mm', 'geh_z0 - kam_deckel', WEG, haube)
    # Geneigte Halteplatten, seitlich an den Fachwänden angebunden. Im Kamerafach
    # bleibt an der linken Wand ein Spalt für das Flachbandkabel: Die Kamera
    # wird so eingebaut, dass ihr Stecker zu diesem Spalt zeigt.
    lage = kamera_lage(b)
    for fach, y0, y1, teil in faecher:
        ende = 'kam_fy1 - kam_kabel' if fach == 'Kamera' else '({}) + 0.5 mm'.format(y1)
        b.prisma('Kamerahaube_Halter_' + fach, 'y', lage[teil], '({}) - 0.5 mm'.format(y0),
                 ende, DAZU, haube)
    # Kamera und IR-Strahler (Platzhalter)
    b.prisma('REF_Kamera', 'y', lage['platine'], 'kam_cy - kam_pb / 2', 'kam_cy + kam_pb / 2',
             NEU, 'REF_Kamera')
    if 'filter' in lage:
        b.prisma('REF_Kamera_Filter', 'y', lage['filter'], 'kam_cy - kam_fb / 2',
                 'kam_cy + kam_fb / 2', DAZU, 'REF_Kamera')
    b.prisma('REF_Kamera_Objektiv', 'y', lage['objektiv'], 'kam_cy - kam_ob / 2',
             'kam_cy + kam_ob / 2', DAZU, 'REF_Kamera')
    for seite, y in (('rechts', 'ir_y_r'), ('links', 'ir_y_l')):
        name = 'REF_IR_LED_' + seite
        b.prisma(name, 'y', lage['ir'], '{} - ir_b / 2'.format(y), '{} + ir_b / 2'.format(y), NEU, name)
    # Schlitz für das Kamerakabel (an der linken Fachwand, über dem Spalt) und
    # Löcher für die IR-Leitungen durch Kopfplatte und Gehäuseboden
    z0, z1 = 'geh_z0 - kam_deckel - 1 mm', 'geh_boden_z + 1 mm'
    b.quader('Schlitz_Kamerakabel', 'kam_x0 + kam_wand', 'kam_x0 + kam_wand + 24 mm', 'kam_fy1 - 3 mm',
             'kam_fy1', z0, z1, WEG, [haube, geh])
    for seite, y in (('rechts', 'ir_y_r'), ('links', 'ir_y_l')):
        b.zylinder('Loch_IR_' + seite, 'kam_ox - 4 mm', y, '4 mm', z0, z1, WEG, [haube, geh])
    # Verschraubung mit dem Gehäuseboden: Gewindeeinsätze M3 in der Kopfplatte
    for k, (x, y) in enumerate(KAM_EINSATZ):
        b.zylinder('Kamerahaube_Einsatz_{}'.format(k + 1), x, y, 'm3_einsatz',
                   'geh_z0 - m3_tief', 'geh_z0 + 1 mm', WEG, haube)
        b.zylinder('Loch_Kamerahaube_{}'.format(k + 1), x, y, 'm3_loch',
                   'geh_z0 - 1 mm', 'geh_boden_z + 1 mm', WEG, geh)


def lesemodul_bauen(b):
    """Lesemodul (Platzhalter, Typ und Maße offen) im Elektronikfach auf
    Abstandsbolzen (Rev. 23), seit Rev. 27 mit dem Gehäuse am Heck. Die
    Zuleitung der Eingangsspule verlässt die Spulennut oben bei es_zul_y,
    läuft im Kanal der Riegelführung nach unten, im Rohr über das Dach nach
    hinten, aus dem Stutzen des Magnethalters nach oben und durch die
    Kabelverschraubung im Gehäuseboden (GEH_BODEN_LOECHER) zum Modul darüber.
    Kein Kabel liegt in der Falle."""
    b = am_heck(b)
    z0 = 'geh_boden_z + mod_bolzen'
    x1 = 'geh_x1 - geh_wand - 4 mm'
    b.quader('REF_Lesemodul', x1 + ' - mod_l', x1, '-es_zul_y - mod_b / 2', '-es_zul_y + mod_b / 2',
             z0, z0 + ' + mod_h', NEU, 'REF_Lesemodul')


def kabelkanal_bauen(b):
    """Kabelkanäle (Kaufteil, selbstklebend) außen an den Oberholmen, von der
    Türschranke T bis zu den Füßen des Elektronikgehäuses am Heck (Rev. 27).
    Links und rechts sind nur über das Gehäuse verbunden: keine
    Leiterschleife um den Kasten (docs/10)."""
    for seite, y0, y1 in seiten('aussen_y', 'aussen_y + kanal_t'):
        name = 'REF_Kabelkanal_' + seite
        b.quader(name, 'ls_t_x - 10 mm', 'innen_l - fuss_x0', y0, y1, 'holm_z0 + (holm_h - kanal_b) / 2',
                 'holm_z0 + (holm_h + kanal_b) / 2', NEU, name)


def ls_strebe_x(b, x_ls):
    """x der Strebe einer Lichtschranken-Abdeckung in cm: an der
    Lichtschranke, wenn dort zwischen den Lochspalten der Seitenwand Platz
    ist, sonst in der nächsten Lücke davor."""
    w = b.wert
    xs, _ = lueft_raster(b)
    halb = w('lsh_strebe_b / 2 + lueft_d / 2 + 1 mm')
    rand = w('lsh_strebe_b / 2')

    def frei(x):
        return rand <= x <= w('innen_l') - rand and all(abs(x - xl) >= halb for xl in xs)

    if frei(x_ls):
        return x_ls
    luecken = [g for g in [xs[0] / 2] + [(a + c) / 2 for a, c in zip(xs, xs[1:])]
               + [(xs[-1] + w('innen_l')) / 2] if frei(g)]
    vorn = [g for g in luecken if g < x_ls]
    return max(vorn) if vorn else min(luecken, key=lambda g: abs(g - x_ls))


def ls_abdeckungen_bauen(b):
    """Abdeckungen für Sender und Empfänger der Lichtschranken T, A und B auf
    beiden Seiten (docs/10). Jede Abdeckung ist zugleich das Röhrchen: Ein
    Lichtkanal ls_rohr_d führt von der Bohrung in der Seitenwand nach außen,
    an seinem Ende sitzt das Bauteil (IR-LED bzw. Fototransistor) in einer
    Fassung. Aus schwarzem PETG gedruckt schirmt sie Streulicht ab. Eine
    Strebe zwischen den Lochspalten reicht bis zum Boden und zum Oberholm,
    mit Moosgummi an den Enden ist die Abdeckung dazwischen eingeklemmt, ohne
    Schrauben. Liegt die Lichtschranke in einer Lochspalte (B), sitzt die
    Strebe in der Lücke davor, ein Steg verbindet sie mit dem Gehäuse. Das
    Kabel läuft über dem Lichtkanal zurück zur Wand und in einer Nut der
    Strebe nach oben zum Kabelkanal."""
    w = b.wert
    for name, x, z in LICHTSCHRANKEN:
        xs_cm = ls_strebe_x(b, w(x))
        xs = mm_text(xs_cm)
        versatz = abs(xs_cm - w(x)) > EPS
        xa, xe = sorted((xs_cm, w(x)))
        for seite in ('links', 'rechts'):
            def yb(a0, a1):
                """y-Bereich als Abstand nach außen, rechts gespiegelt (klein vor groß)."""
                return (a0, a1) if seite == 'links' else ('-({})'.format(a1), '-({})'.format(a0))
            ab = 'Abdeckung_LS_{}_{}'.format(name, seite)
            zl, zh = '({}) - lsh_b / 2'.format(z), '({}) + lsh_b / 2'.format(z)
            # Gehäuse um Lichtkanal und Fassung
            y0, y1 = yb('sh_y0', 'lsh_y1')
            b.quader(ab, '({}) - lsh_b / 2'.format(x), '({}) + lsh_b / 2'.format(x), y0, y1, zl, zh, NEU, ab)
            # Strebe bis Boden und Oberholm, bei Versatz ein Steg zum Gehäuse
            y0, y1 = yb('sh_y0', 'aussen_y')
            b.quader(ab + '_Strebe', '({}) - lsh_strebe_b / 2'.format(xs), '({}) + lsh_strebe_b / 2'.format(xs),
                     y0, y1, 'sh_klemm', 'holm_z0 - sh_klemm', DAZU, ab)
            if versatz:
                b.quader(ab + '_Steg', mm_text(xa), mm_text(xe), y0, y1, zl, zh, DAZU, ab)
            # Lichtkanal, Fassung für das Bauteil, Raum für die Beinchen dahinter
            mitte = {'x': x, 'z': z}
            a0, a1 = yb('sh_y0 - 1 mm', 'lsh_y_b + 0.5 mm')
            b.zylinder_achse(ab + '_Lichtkanal', 'y', mitte, 'ls_rohr_d', a0, a1, WEG, ab)
            a0, a1 = yb('lsh_y_b', 'lsh_y_e')
            b.zylinder_achse(ab + '_Fassung', 'y', mitte, 'ls_bauteil_d + lsh_spiel', a0, a1, WEG, ab)
            zk0, zk1 = '({}) + 5 mm'.format(z), '({}) + 5 mm + lsh_kabel'.format(z)
            y0, y1 = yb('lsh_y_e - 0.5 mm', 'lsh_y_e + lsh_hinten')
            b.quader(ab + '_Hinten', '({}) - 4 mm'.format(x), '({}) + 4 mm'.format(x), y0, y1,
                     '({}) - 4 mm'.format(z), zk1, WEG, ab)
            # Kabel: über dem Lichtkanal zurück zur Wand, dort zur Strebe und in ihr nach oben
            y0, y1 = yb('sh_y0 - 1 mm', 'lsh_y_e + 1 mm')
            b.quader(ab + '_Kabel_zurueck', '({}) - lsh_kabel / 2'.format(x), '({}) + lsh_kabel / 2'.format(x),
                     y0, y1, zk0, zk1, WEG, ab)
            y0, y1 = yb('sh_y0 - 1 mm', 'sh_y0 + lsh_kabel')
            if versatz:
                b.quader(ab + '_Kabel_quer', mm_text(xa - w('lsh_kabel / 2')), mm_text(xe + w('lsh_kabel / 2')),
                         y0, y1, zk0, zk1, WEG, ab)
            b.quader(ab + '_Kabel_hoch', '({}) - lsh_kabel / 2'.format(xs), '({}) + lsh_kabel / 2'.format(xs),
                     y0, y1, zk0, 'holm_z0', WEG, ab)
            y0, y1 = yb('sh_y0 - 1 mm', 'aussen_y + 1 mm')
            b.quader(ab + '_Kabelausgang', '({}) - lsh_kabel / 2'.format(xs), '({}) + lsh_kabel / 2'.format(xs),
                     y0, y1, 'holm_z0 - sh_klemm - 8 mm', 'holm_z0', WEG, ab)


def hinweise_lichtschranken(b):
    """Bericht zu den Abdeckungen der Lichtschranken (Rev. 15). Nur Parameter
    und Lagen, läuft also auch ohne Fusion."""
    mm, w = b.mm, b.wert
    ok = lambda bedingung: '' if bedingung else '! '
    h = []
    xs, _ = lueft_raster(b)
    r = w('lueft_d') / 2
    zs = (w('lueft_z1'), w('lueft_z2'))
    flaechen, streben, groesst = [], [], 0.0
    for name, x, z in LICHTSCHRANKEN:
        xl, zl, xst = w(x), w(z), ls_strebe_x(b, w(x))
        hb, sb = w('lsh_b / 2'), w('lsh_strebe_b / 2')
        flaechen += [(xl - hb, xl + hb, zl - hb, zl + hb),
                     (xst - sb, xst + sb, w('sh_klemm'), w('holm_z0 - sh_klemm'))]
        if abs(xst - xl) > EPS:
            flaechen.append((min(xst, xl), max(xst, xl), zl - hb, zl + hb))
        streben.append('{} {:.0f}'.format(name, xst * 10))
        breit = (max(xl + hb, xst + sb) - min(xl - hb, xst - sb)) * 10
        groesst = max(groesst, breit, mm('holm_z0 - 2 * sh_klemm'), mm('lsh_y1 - sh_y0'))
    zu = {(x, z) for x in xs for z in zs for x0, x1, z0, z1 in flaechen
          if x + r > x0 and x - r < x1 and z + r > z0 and z - r < z1}
    h.append('{}Abdeckungen der Lichtschranken T, A und B, je links und rechts (6 Stück, schwarz): zugleich das '
             'Röhrchen, Lichtkanal Ø {:.0f} mm, das Bauteil sitzt in einer Fassung {:.0f} mm hinter der Wand. '
             'Streben bei x = {} mm, mit Moosgummi zwischen Boden und Oberholm eingeklemmt. Seitenlöcher '
             'zugedeckt: {}'.format(ok(not zu), mm('ls_rohr_d'), mm('lsh_y_b - pg_aussen'), ', '.join(streben),
                                    len(zu)))
    ueber = mm('lsh_y1 - aussen_y')
    h.append('Die Abdeckungen stehen {:.0f} mm über das Holz (Röhrchen {:.0f} mm lang). Die Bohrungen Ø {:.1f} in '
             'der Seitenwand brauchen keine Fassung. Kabel in der Nut der Strebe zum Kabelkanal'.format(
                 ueber, mm('ls_rohr_l'), mm('ls_loch')))
    h.append('{}Druckteile Lichtschranken (PETG schwarz): größtes Maß {:.0f} mm, liegend auf der Wandseite '
             'drucken'.format(ok(groesst <= BAURAUM_MM - 6), groesst))
    return h


def bohrlehre_gehaeuse(app, design, b):
    """Lochbild der zwei Schrauben, mit denen das Elektronikgehäuse ins
    Heckbrett geschraubt wird (Rev. 27), zum Anzeichnen an der Innenseite des
    Heckbretts. Oberkante bündig mit der Oberkante des Heckbretts, eine Kante
    bündig mit seiner linken Seite (von der Tür aus gesehen). Ausgeblendet."""
    komp = b.teil('Bohrlehre_Gehaeuse')
    ebenen = komp.constructionPlanes
    e_in = ebenen.createInput()
    e_in.setByOffset(komp.yZConstructionPlane, VI('innen_l + 160 mm'))
    ebene = ebenen.add(e_in)
    ebene.name = 'Ebene_Bohrlehre_Gehaeuse'
    ebene.isLightBulbOn = False
    sk = komp.sketches.add(ebene)
    sk.name = 'Skizze_Bohrlehre_Gehaeuse'
    x_e = ebene.geometry.origin.x

    def s(y, z):
        q = sk.modelToSketchSpace(adsk.core.Point3D.create(x_e, y, z))
        return P(q.x, q.y)

    z = b.wert('geh_z1 - stirn_schraube_z')
    ys = [-b.wert(y) for y in STIRN_SCHRAUBEN_Y]      # gedreht: Lage am Heckbrett
    kreise = sk.sketchCurves.sketchCircles
    for y in ys:
        kreise.addByCenterRadius(s(y, z), b.wert('schraube_loch') / 2)
    sk.sketchCurves.sketchLines.addTwoPointRectangle(
        s(min(ys) - 1.5, z - 1.5), s(b.wert('aussen_y'), b.wert('portal_h')))
    prof = max((sk.profiles.item(i) for i in range(sk.profiles.count)),
               key=lambda p: p.areaProperties().area)
    ext = komp.features.extrudeFeatures.addSimple(prof, VI('3 mm'), NEU)
    lehre = ext.bodies.item(0)
    lehre.name = 'Bohrlehre_Gehaeuse'
    material_zuweisen(app, design, lehre, 'PLA')
    lehre.isLightBulbOn = False
    return lehre


def druckteile_elektronik(b):
    """Druckmaße der neuen Druckteile (Name, L, B, H in mm) für den Bauraum-Check."""
    mm = b.mm
    return [('Gehaeuse_Elektronik', mm('geh_l'), mm('geh_b'), mm('geh_h + sch_d / 2 + deckel_d / 2')),
            ('Deckel_Elektronik', mm('geh_l'), mm('geh_y + trenn_y'), mm('deckel_d')),
            ('Klappe_Akkufach', mm('geh_l + klappe_griff'), mm('geh_y + geh_wand - trenn_y'),
             mm('klappe_schuerze + sch_d / 2 + deckel_d / 2')),
            ('Fuss_Gehaeuse', mm('fuss_x1 - fuss_x0'), mm('fuss_y1 - fuss_ya'), mm('geh_z0 - dl_z1')),
            ('Kamerahaube', mm('kam_x1 - kam_x0'), mm('kam_y1 - kam_y0'), mm('geh_z0 - kam_z0')),
            ('Riegelfuehrung', mm('rf_x1'), mm('2 * rf_y'), mm('rf_z1 - halter_z0')),
            ('Magnethalter', mm('halter_x2'), mm('2 * halter_y'), mm('rohr_z1 - halter_z0'))]


def spulenfeld(b, x, y, z):
    """Betrag des Felds der Eingangsspule am Punkt (x, y, z in mm) im Verhältnis
    zum Feld in ihrer Mitte (Rev. 27). Biot-Savart für ein Rechteck in der
    Mitte der Wicklung, ohne Metall in der Nähe, gleiche Annahmen wie
    sim/feldmodell.py. Für den Bericht: wie stark Bauteile an dieser Stelle
    das Feld spüren und die Spule verstimmen können (die Verstimmung durch
    Metall fällt etwa mit dem Quadrat dieses Anteils)."""
    xm = b.mm('es_xm')
    ya = b.mm('es_yi + es_band / 2')
    z0, z1 = b.mm('es_z0 + es_band / 2'), b.mm('es_z1 - es_band / 2')
    ecken = [(xm, -ya, z0), (xm, ya, z0), (xm, ya, z1), (xm, -ya, z1)]

    def feld(p):
        summe = [0.0, 0.0, 0.0]
        for i in range(4):
            a = [ecken[i][k] - p[k] for k in range(3)]
            c = [ecken[(i + 1) % 4][k] - p[k] for k in range(3)]
            la, lc = math.sqrt(sum(v * v for v in a)), math.sqrt(sum(v * v for v in c))
            nenner = la * lc * (la * lc + sum(a[k] * c[k] for k in range(3)))
            if nenner < 1e-12:
                continue
            f = (la + lc) / nenner
            kreuz = (a[1] * c[2] - a[2] * c[1], a[2] * c[0] - a[0] * c[2], a[0] * c[1] - a[1] * c[0])
            for k in range(3):
                summe[k] += f * kreuz[k]
        return math.sqrt(sum(v * v for v in summe))

    return feld((x, y, z)) / feld((xm, 0.0, (z0 + z1) / 2))


def feld_am_heck(b):
    """Abstand hinter der Spulenebene (mm) und Feldanteil (%) für Gehäuse,
    Hubmagnet und Akku am Heck (Rev. 27). Gehäuse: größter Wert an seiner
    Seite zur Tür (Ecken und Mitte)."""
    mm, lang = b.mm, b.mm('innen_l')
    ebene = mm('es_xm')
    xg = lang - mm('geh_x1')
    oben = mm('geh_z1 + deckel_d')
    geh = max(spulenfeld(b, xg, y, z) for y in (-mm('geh_y'), 0.0, mm('geh_y'))
              for z in (mm('geh_z0'), (mm('geh_z0') + oben) / 2, oben))
    xm = lang - mm('mag_x0 + mag_l / 2')
    mag = spulenfeld(b, xm, 0.0, mm('stift_z'))
    xa = lang - mm('geh_x1 / 2')
    akku = spulenfeld(b, xa, -mm('akku_y0 + platte_d + akku_h / 2'), mm('geh_boden_z + platte_z + 2 mm + akku_l / 2'))
    return {'gehaeuse': (xg - ebene, 100 * geh), 'magnet': (lang - mm('mag_x0 + mag_l') - ebene, 100 * mag),
            'akku': (xa - mm('akku_b / 2') - ebene, 100 * akku)}


def zuleitung_laenge(b):
    """Länge der Zuleitung der Eingangsspule von der Spulennut bis zum
    Lesemodul im Gehäuse in mm, grob (Rev. 27): Kanal der Riegelführung,
    Rohr, Stutzen, unter dem Gehäuse hoch und im Fach zum Modul, ohne
    Reserve."""
    mm = b.mm
    runter = mm('(es_nz0 + es_nz1) / 2 - kabel_z')
    laengs = mm('innen_l') - mm(SPULE_AUSTRITT_X)
    hoch = mm('geh_boden_z + mod_bolzen - kabel_z')
    return runter + laengs + hoch + 40.0


def hinweise_dach(b):
    """Bericht zum Dach in der Nut (Rev. 26)."""
    mm = b.mm
    ok = lambda bedingung: '' if bedingung else '! '
    h = []
    je_seite = mm('nut_spiel / 2')
    druck = (mm('sw_band') - je_seite) / mm('sw_band') * 100
    lippe = mm('dl_z1 - dach_nut_z1')
    laengs = ALPHA_PC * mm('dach_x1 + sw_rand') * 40 / 2
    quer = ALPHA_PC * mm('2 * dach_y') * 40 / 2
    h.append('{}Dach mit Spiel (Rev. 26): steckt ringsum in Nuten {:.0f} mm hoch, vorn und hinten {:.1f} mm tief im '
             'Stirn- und Heckbrett, an den Seiten {:.0f} mm unter der Lippe der Dachleiste (Falz {:.0f} x {:.1f} mm '
             'in ihrer Unterseite, darunter der Oberholm). Keine Schrauben, je Seite {:.1f} mm Luft oben und '
             'unten: Das Dach schwebt {:.1f} mm über dem Oberholm und gibt bei einem Stoß nach. Dichtband '
             '{:.1f} mm wie bei den Seitenwänden ({:.0f} % zusammengedrückt): unten auf dem Oberholm an seiner '
             'Innenkante, oben unter der Lippe an ihrer Innenkante, vorn und hinten beidseitig am Plattenrand. '
             'Lippe {:.0f} mm dick'.format(
                 ok(je_seite >= 0.75 and 15 <= druck <= 50 and mm('dl_ueber') >= mm('sw_rand') and lippe >= 10),
                 mm('dach_d + nut_spiel'), mm('sw_rand'), mm('dl_ueber'),
                 mm('dach_nut_z1 - innen_h'), mm('dl_falz_y - dl_y0'), je_seite, mm('dach_z0 - innen_h'),
                 mm('sw_band'), druck, lippe))
    h.append('{}Luft am Nutgrund {:.1f} mm, Wärmedehnung des Daches bei 40 K je Ende längs ca. {:.1f} mm, quer '
             'ca. {:.1f} mm'.format(ok(mm('nut_luft') >= max(laengs, quer)), mm('nut_luft'), laengs, quer))
    h.append('{}Dachleisten (Spanplatte {:.0f} mm): je Seite {} Stück {:.1f} x {:.0f} mm, Lücken {:.0f} mm vorn, '
             'dazwischen und hinten. Dort läuft Regenwasser über die Dachkante auf den Oberholm und nach außen ab, '
             'sonst stünde das Dach als Wanne zwischen Leisten, Stirn- und Heckbrett'.format(
                 ok(mm('dl_luecke') >= 10 and mm('dl_l') <= 2440), mm('dl_h'), DACHLEISTE_TEILE, mm('dl_l'),
                 mm('aussen_y - dl_y0'), mm('dl_luecke')))
    halter, haube = mm('halter_z0 - dach_nut_z1'), mm('kam_z0 - dach_nut_z1')
    rohr = mm('stift_z - rohr_d / 2 - dach_nut_z1')
    h.append('{}Über dem ganz angehobenen Dach: Riegelführung und Magnethalter {:.1f} mm Luft, Rohre {:.1f} mm, '
             'Kamerahaube {:.1f} mm (Moosgummi dazwischen). Der Riegel liegt so hoch wie in Rev. 25, die Tür '
             'bleibt {:.0f} mm hoch'.format(ok(halter >= 0.5 and haube > 0 and rohr >= 3), halter, rohr, haube,
                                            mm('tuer_h')))
    return h


def hinweise_elektronik(b):
    """Bericht zur Elektronik (Rev. 12, seit Rev. 27 am Heck). Nutzt nur
    Parameter und Lagen, läuft also auch ohne Fusion. Lagen des Gehäuses sind in
    gedrehten Koordinaten geschrieben (Gedreht), die Ausgaben in
    Fallenkoordinaten (x ab dem Stirnbrett)."""
    mm, w = b.mm, b.wert
    ok = lambda bedingung: '' if bedingung else '! '
    h = []
    lang = mm('innen_l')
    oben = mm('geh_z1 + deckel_d')
    h.append('{}Elektronikgehäuse {:.0f} x {:.0f} x {:.0f} mm hinten auf dem Dach (Rev. 27), direkt vor dem Heckbrett '
             '(x = {:.0f} bis {:.0f} mm), auf zwei Füßen {:.0f} mm über dem Dach. Oberkante mit Deckel {:.0f} mm '
             'über dem Boden, {:.0f} mm unter der Oberkante des Heckbretts: von hinten nicht zu sehen'.format(
                 ok(oben + 2 <= mm('portal_h')), mm('geh_l'), mm('geh_b'), mm('geh_h'), lang - mm('geh_x1'), lang,
                 mm('geh_luft'), oben, mm('portal_h') - oben))
    f = feld_am_heck(b)
    h.append('{}Abstand zur Eingangsspule (Vorgabe Rev. 27): Gehäuse {:.0f} mm hinter der Spulenebene, dort '
             'höchstens {:.1f} % des Felds der Spulenmitte; Hubmagnet {:.0f} mm ({:.1f} %), NP-F-Akku {:.0f} mm '
             '({:.1f} %). Bis Rev. 26 stand das Gehäuse 20 mm hinter der Spule bei über 100 %. Rechnung ohne Metall '
             '(Biot-Savart wie sim/), die Verstimmung durch Metall fällt etwa mit dem Quadrat des Anteils. '
             'Grenze hier 5 % (neben der Spulenhalterung galten 30 cm mit ca. 4 % als gut)'.format(
                 ok(max(v for _, v in f.values()) <= 5.0), f['gehaeuse'][0], f['gehaeuse'][1], f['magnet'][0],
                 f['magnet'][1], f['akku'][0], f['akku'][1]))
    xs, _ = lueft_raster(b)
    dach, weg = dachloecher(b), dach_ausnahmen(b)
    r = w('lueft_d') / 2
    halter_oben = mm('rohr_z1')
    loch_frei = min(abstand_rechteck(x, y, *rechteck) for x, y in dach
                    for _, *rechteck in ueber_dach(b)) * 10 - r * 10
    _, kx0, kx1, ky0, ky1 = ueber_dach(b)[0]
    h.append('{}Unter dem Gehäuse: Magnethalter mit Stutzen {:.0f} mm unter dem Gehäuseboden, Kamerahaube {:.0f} mm '
             'neben dem Magnethalter. Unter Haube und Magnethalter entfallen {} Dachlöcher ({}), {:.0f} mm Luft '
             'zum nächsten'.format(
                 ok(mm('geh_z0') - halter_oben >= 10 and ky0 * 10 - mm('halter_y') >= 3 and loch_frei >= 1),
                 mm('geh_z0') - halter_oben, ky0 * 10 - mm('halter_y'), len(weg),
                 ', '.join('x {:.0f} / y {:.0f}'.format(x * 10, y * 10) for x, y in weg) or 'keins',
                 loch_frei))
    zu = sorted({name for name, x0, x1, y0, y1 in auflage_flaechen(b) for x, y in dach
                 if x + r > x0 and x - r < x1 and y + r > y0 and y - r < y1})
    unter = sum(1 for x, y in dach if x + r > (lang - mm('geh_x1')) / 10 and abs(y) - r < w('geh_y'))
    h.append('{}Dachlöcher: {}; {} liegen unter dem Gehäuse mit {:.0f} mm Luft darüber'.format(
        ok(not zu), 'keins zugedeckt' if not zu else 'ZUGEDECKT von ' + ', '.join(zu), unter, mm('geh_luft')))
    # Akkufach und Elektronikfach
    ax, ay, az = mm('geh_x1 - 2 * geh_wand'), mm('geh_y - geh_wand - akku_y0'), mm('geh_z1 - geh_boden_z')
    quer = mm('platte_d + akku_h')
    ueber = az - mm('platte_z + 2 mm + akku_l')
    h.append('{}Akkufach (von der Tür aus gesehen rechts) innen {:.0f} x {:.0f} x {:.0f} mm: Akkuplatte {:.0f} x '
             '{:.0f} x {:.0f} an der Trennwand, NP-F-Akku bis {:.1f} mm dick senkrecht eingeschoben, darüber '
             '{:.0f} mm und daneben je {:.0f} mm zum Greifen. Ablauf Ø 5 im Boden'.format(
                 ok(quer + 3 <= ay and ueber >= mm('akku_griff') and mm('platte_b') + 10 <= ax),
                 ax, ay, az, mm('platte_b'), mm('platte_l'), mm('platte_d'), mm('akku_h'), ueber,
                 (ax - mm('akku_b')) / 2))
    h.append('Elektronikfach innen {:.0f} x {:.0f} x {:.0f} mm: HAT und Pi nebeneinander auf {:.0f} mm Bolzen, '
             'darüber in {:.0f} mm die Lochrasterplatine mit ESP32-Board, Wandler und Funkempfänger, '
             'LTE-Antenne innen an der Wand zur Tür. Deckel mit 4 x M3 in Gewindeeinsätze (Platzhalter, mit der '
             'Steuerplatine aus docs/15 anzupassen)'.format(
                 ax, mm('elek_y1 + geh_y - geh_wand'), az, mm('bolzen_h'), mm('raster_z')))
    h.append('Bedienung auf dem Deckel: Taster mit Leuchtring Ø {:.0f} und Kippschalter AUTO/FUNK Ø {:.1f}. '
             'Daneben die Klappe des Akkufachs: Scharnier am Heckbrett, offen lehnt sie daran, ein Magnet 6 x 3 '
             'hält sie zu. Scharnierstift Ø {:.0f} x {:.0f}. Bedient wird von hinten'.format(
                 mm('taster_loch'), mm('kipp_loch'), mm('sch_stift'), mm('geh_y - akku_y0 - 1 mm')))
    # Befestigung
    fs = fuss_schrauben(b)
    tief = mm('spax_l_fuss - fuss_steg - dl_h')
    xe = sorted({round(lang - x * 10) for x, _ in fs['links'] + fs['rechts']})
    senk = mm('fuss_senk / 2')
    fuss_rand = min(min(abs(y) * 10 - senk - mm('fuss_y0'), mm('fuss_y1') - abs(y) * 10 - senk)
                    for _, y in fs['links'] + fs['rechts']) if fs['links'] and fs['rechts'] else -1
    unter = mm('geh_z0 - fuss_arm - dach_oben')
    h.append('{}Füße L-förmig: Sie stehen auf den hinteren Dachleisten ({:.0f} bis {:.0f} mm neben der '
             'Mitte) und greifen mit einem Arm {:.0f} x {:.0f} mm unter den Gehäuseboden, {:.0f} mm über dem '
             'Dach. Die Schrauben der Dachleisten bei x = {} mm werden durch Spax 4 x {:.0f} ersetzt (durch Fuß '
             'und Leiste), '
             '{:.0f} mm im Oberholm, Spitze {:.0f} mm vor der Unterseite, Senkung {:.1f} mm vom Fußrand. '
             'Gehäuse mit 4 x M4 in Gewindeeinsätze auf die Arme'.format(
                 ok(fs['links'] and fs['rechts'] and 12 <= tief <= mm('holm_h') - 2 and fuss_rand >= 2
                    and mm('fuss_arm') >= mm('m4_tief') + 2 and unter >= 10),
                 mm('fuss_y0'), mm('fuss_y1'), mm('fuss_unter'), mm('fuss_arm'), unter,
                 ', '.join(str(x) for x in xe) or 'KEINE', mm('spax_l_fuss'), tief, mm('holm_h') - tief,
                 fuss_rand))
    tief_s = mm('spax_l_stirn - geh_wand')
    h.append('{}Gehäuse zusätzlich mit 2 Spax 4 x {:.0f} von innen ins Heckbrett: {:.0f} mm tief, Spitze {:.0f} mm '
             'vor der Außenseite, an der die hintere Tür läuft (Bohrlehre_Gehaeuse)'.format(
                 ok(mm('span_d') - tief_s >= 3), mm('spax_l_stirn'), tief_s, mm('span_d') - tief_s))
    # Kamera (Lage gedreht: x ab dem Heckbrett, Blick zur Tür hin)
    lage = kamera_lage(b)
    lx, lz = lage['linse'][0] * 10, lage['linse'][1] * 10
    hoehe = lz - mm('dach_oben')
    grenze = math.degrees(math.atan2(mm('kam_x1 - kam_wand') - lx, hoehe))
    th = math.degrees(lage['neigung'])
    ab, bis = max(0.0, th - KAMERA_BILDFELD / 2.0), min(grenze, th + KAMERA_BILDFELD / 2.0)
    napf = lang - mm('napf_x')
    kopf = math.degrees(math.atan2(napf - lx, lz - 100))
    teile = (lage['platine'] + lage.get('filter', []) + lage['objektiv'] + lage['halter'] + lage['ir'] +
             lage['ir_halter'])
    drin = all(w('kam_x0') <= p['x'] <= w('kam_x1 - kam_wand') and
               w('dach_oben') < p['z'] <= w('geh_z0 - kam_deckel') for p in teile)
    seitlich = mm('(kam_fach - kam_pb) / 2')
    quer_ok = (seitlich >= mm('kam_kabel') and mm('kam_fb') <= mm('kam_fach') and
               mm('kam_ob') <= mm('kam_fach') and mm('ir_b') <= mm('ir_fach'))
    h.append('{}Kamera Arducam B0423 (IMX462) hochkant: Platine {:.0f} x {:.0f} mm im Fach {:.0f} mm breit, {:.0f} mm '
             'Spalt an einer Fachwand für das Flachbandkabel (Stecker zum Spalt), Schlitz 24 x 3 mm durch '
             'Kopfplatte und Gehäuseboden. IR-Strahler {:.0f} mm breit in Fächern von {:.0f} mm. Kamerahaube '
             '{:.0f} x {:.0f} x {:.0f} mm, von der Tür aus gesehen links'.format(
                 ok(quer_ok), mm('kam_pl'), mm('kam_pb'), mm('kam_fach'), mm('kam_kabel'), mm('ir_b'),
                 mm('ir_fach'), mm('kam_x1 - kam_x0'), mm('kam_y1 - kam_y0'), mm('geh_z0 - kam_z0')))
    boden_von = lx + lz * math.tan(math.radians(ab))
    boden_bis = min(lx + lz * math.tan(math.radians(bis)), mm('innen_l'))
    h.append('{}Kamera {:.0f}° zur Tür hin geneigt, Objektiv {:.1f} mm über dem Dach bei x = {:.0f} mm. Sicht '
             'durch das Dach von {:.0f}° bis {:.0f}° gegen die Senkrechte (Bildfeld {}°, Haubenwand {:.0f}°): '
             'Boden von ca. x = {:.0f} mm bis {}, Kopf der Katze am Napf bei {:.0f}°{}'.format(
                 ok(drin), th, hoehe, lang - lx, ab, bis, KAMERA_BILDFELD, grenze, lang - boden_von,
                 'zum Stirnbrett' if lang - boden_bis < 1 else '{:.0f} mm'.format(lang - boden_bis),
                 kopf, '' if ab <= kopf <= bis else ' – außerhalb'))
    a_x = lang - mm('ls_a_x')
    a_winkel = math.degrees(math.atan2(a_x - lx, lz - mm('ls_z')))

    def quer(x, z):
        """Breite des Bildfelds quer zur Falle an der Stelle (x, z) in mm, x gedreht."""
        tiefe = (x - lx) * math.sin(lage['neigung']) - (z - lz) * math.cos(lage['neigung'])
        return 2 * tiefe * math.tan(math.radians(KAMERA_QUER / 2.0))

    h.append('{}Lichtschranke A startet die Videoaufnahme: ihre Stelle liegt bei {:.0f}° im Bildfeld der '
             'Kamera. Quer ({}°) sieht sie dort ca. {:.0f} von {:.0f} mm Breite, am Boden {:.0f} mm'.format(
                 ok(ab <= a_winkel <= bis), a_winkel, KAMERA_QUER, min(quer(a_x, mm('ls_z')), mm('innen_b')),
                 mm('innen_b'), min(quer(a_x, 0.0), mm('innen_b'))))
    # Lesemodul im Elektronikfach, Zuleitung im Rohr (Rev. 27)
    mod_oben = mm('geh_boden_z + mod_bolzen + mod_h')
    mod_x1 = mm('geh_x1 - geh_wand - 4 mm')
    im_fach = (mm('-es_zul_y - mod_b / 2') >= mm('-geh_y + geh_wand') and mm('-es_zul_y + mod_b / 2') <=
               mm('elek_y1 - dom_a') and mod_x1 - mm('mod_l') >= mm('geh_wand') and mod_oben <= mm('geh_z1') - 10)
    h.append('{}Lesemodul (Platzhalter {:.0f} x {:.0f} x {:.0f} mm, Typ offen) im Elektronikfach auf {:.0f} mm '
             'Bolzen. Die Zuleitung der Eingangsspule (Rev. 27) kommt bei y = {:.0f} mm oben aus der Spulennut, '
             'läuft im Kanal der Riegelführung {:.0f} mm nach unten, im Rohr {:.0f} x {:.0f} über das Dach nach '
             'hinten, aus dem Stutzen des Magnethalters nach oben und durch eine Kabelverschraubung M12 im '
             'Gehäuseboden: ca. {:.0f} mm bis zum Modul, verdrillt. Kein Kabel liegt in der Falle. Die längere '
             'Leitung bringt Kapazität in den Schwingkreis: eingebaut abgleichen'.format(
                 ok(im_fach), mm('mod_l'), mm('mod_b'), mm('mod_h'), mm('mod_bolzen'), mm('es_zul_y'),
                 mm('(es_nz0 + es_nz1) / 2 - kabel_z'), mm('rohr_d'), mm('rohr_d - 2 * rohr_wand'),
                 zuleitung_laenge(b)))
    # Türschranke
    d_tuer = mm('ls_t_x - tuer_x1')
    loch = min(math.hypot(mm('ls_t_x') - x * 10, mm('ls_t_z') - z)
               for x in xs for z in (mm('lueft_z1'), mm('lueft_z2')))
    h.append('{}Türschranke T {:.0f} mm hinter dem Stirnbrett, {:.0f} mm hinter der geschlossenen Tür, {:.0f} mm '
             'hoch (docs/10: 30–50 und 50–100 mm), {:.0f} mm zum nächsten Lüftungsloch. Sie bleibt nah an der '
             'Spule: nur kleine Bauteile, Leitungen verdrillt, gepulst nur, während der Leser nicht sendet'.format(
                 ok(30 <= d_tuer <= 50 and 50 <= mm('ls_t_z') <= 100 and loch >= mm('(lueft_d + ls_loch) / 2 + 5 mm')),
                 mm('ls_t_x'), d_tuer, mm('ls_t_z'), loch))
    h.append('Kabel: Verschraubungen M12 im Gehäuseboden (Hubmagnet, Eingangsspule, rechter Kabelkanal), in der '
             'linken Stirnseite (linker Kabelkanal) und Druckausgleich M12. Kabelkanäle außen an den Oberholmen '
             'von x = {:.0f} mm (Türschranke T) bis {:.0f} mm. Links und rechts nur über das Gehäuse verbinden, '
             'keine Schleife um den Kasten'.format(mm('ls_t_x - 10 mm'), mm('innen_l - fuss_x0')))
    druck = druckteile_elektronik(b)
    gross = max(max(l, br, ho) for _, l, br, ho in druck)
    h.append('{}Druckteile Elektronik (PETG, besser ASA in der Sonne): {}. Größtes Maß {:.0f} mm'.format(
        ok(gross <= BAURAUM_MM - 6), ', '.join('{} {:.0f} x {:.0f} x {:.0f}'.format(n, l, br, ho)
                                               for n, l, br, ho in druck), gross))
    return h


def materialien_und_optik(app, design, b):
    """Material je Körper, Holzoptik für die Spanplatte, Durchsicht fürs Glas.
    Was beim Material nicht klappt, meldet der Validierungsbericht (Standardblock)."""
    material = {n: mat for mat, namen in MATERIAL_GRUPPEN for n in namen}
    for name, k in b.alle_koerper():
        mat = material.get(name)
        for praefix, m in MATERIAL_PRAEFIX:
            if mat is None and name.startswith(praefix):
                mat = m
        if mat:
            material_zuweisen(app, design, k, mat)
    try:
        holz = holzoptik_suchen(app, design)
        if holz:
            for n in MATERIAL_GRUPPEN[0][1]:
                b.koerper(n).appearance = holz
    except:
        pass
    for n, deckkraft in DURCHSICHT.items():
        try:
            b.koerper(n).opacity = deckkraft
        except:
            pass


def step_export(design, b):
    """Je Teil eine STEP-Datei (Dateiname = Teilname), dazu die ganze Falle.
    Ohne die REF_-Platzhalter. Gibt Hinweiszeilen zurück, bricht nie ab."""
    if not STEP_EXPORT:
        return ['STEP-Export aus. STEP_EXPORT = True oben im Skript schreibt je Teil eine Datei '
                'nach ' + EXPORT_ORDNER]
    try:
        os.makedirs(EXPORT_ORDNER, exist_ok=True)
        em = design.exportManager
        n = 0
        for name, komp in b.teile.items():
            if name.startswith('REF_'):
                continue
            k = komp.bRepBodies.item(0)
            sichtbar = k.isLightBulbOn
            k.isLightBulbOn = True          # ausgeblendete Teile (Bohrlehre) mitnehmen
            try:
                em.execute(em.createSTEPExportOptions(
                    os.path.join(EXPORT_ORDNER, name + '.step'), komp))
                n += 1
            finally:
                k.isLightBulbOn = sichtbar
        em.execute(em.createSTEPExportOptions(
            os.path.join(EXPORT_ORDNER, SKRIPT_NAME + '.step')))
        return ['STEP: {} Teile und die ganze Falle ({}.step) nach {}. Die Teile liegen dort, '
                'wo sie in der Falle sitzen'.format(n, SKRIPT_NAME, EXPORT_ORDNER)]
    except:
        return ['! STEP-Export fehlgeschlagen: ' + traceback.format_exc().strip().splitlines()[-1]]


def spulenleisten_masse(b):
    """Abdeckleisten der Eingangsspule: (Name, L, B, H in mm), L = größtes Maß."""
    mm = b.mm
    out = []
    for name, x0, x1, y0, y1, z0, z1 in SPULENLEISTEN:
        d = sorted((mm(x1) - mm(x0), mm(y1) - mm(y0), mm(z1) - mm(z0)), reverse=True)
        out.append((name, d[0], d[1], d[2]))
    return out


def hinweise_eingangsspule(b):
    """Bericht zur Eingangsspule (Rev. 23): Lage, Nuten, Abdeckleisten, Metall
    in Spulennähe. Nur Parameter und Lagen, läuft also auch ohne Fusion."""
    mm = b.mm
    ok = lambda bedingung: '' if bedingung else '! '
    h = []
    seitlich, oben, unten = mm('es_yi - oeffnung_b / 2'), mm('es_zi1 - oeffnung_h'), mm('-es_zi0')
    h.append('{}Antenne (Rev. 23): nur die Eingangsspule, gekaufte Rahmenantenne innen frei {:.0f} x {:.0f} mm '
             '(quer x hoch), Wicklung {:.0f} x {:.0f} mm (Breite Platzhalter, messen). Sie steckt im Stirnbrett, '
             '{:.0f} mm hinter seiner Vorderseite, und umschließt die Türöffnung seitlich mit je {:.0f} mm, oben mit '
             '{:.0f} mm, unten liegt der Schenkel {:.0f} mm unter der Bodenoberseite: Die Katze läuft hindurch'.format(
                 ok(seitlich > 0 and oben > 0 and unten > 0 and mm('es_nz1') <= mm('portal_h') - 20),
                 mm('es_b'), mm('es_h'), mm('es_dicke'), mm('es_band'), mm('es_x0 + span_d'), seitlich, oben,
                 unten))
    zur_wand, zur_dach = mm('es_ny0 - nut_y1'), mm('es_ny0 - dach_y - nut_luft')
    vorn = mm('span_d - es_nut_t')
    h.append('{}Spulennut im Stirnbrett (Rückseite, Fräser {:.0f} mm, {:.0f} tief): zwei senkrechte Nuten bei '
             '{:.0f} bis {:.0f} mm neben der Mitte von der Unterkante bis {:.1f} mm, oben quer von {:.1f} bis '
             '{:.1f} mm. Steg zur Seitenwandnut {:.1f} mm, zur Dachnut {:.1f} mm, außen {:.0f} mm Holz, vorn {:.0f} mm. '
             'Wicklung {:.1f} mm Luft je Seite'.format(
                 ok(min(zur_wand, zur_dach) >= 5 and mm('es_rand') >= 12 and vorn >= 10 and mm('es_spiel') >= 0.5),
                 mm('es_nut_b'), mm('es_nut_t'), mm('es_ny0'), mm('es_ny1'), mm('es_nz1'), mm('es_nz0'),
                 mm('es_nz1'), zur_wand, zur_dach, mm('es_rand'), vorn, mm('es_spiel')))
    unter_pc = mm('-sw_rand - es_zi0')
    auflage_v, auflage_h = mm('es_bx0 + span_d'), mm('-es_bx1')
    h.append('{}Quernut im Boden für den unteren Schenkel: {:.0f} breit, {:.0f} tief (Rest {:.0f} mm), {:.0f} bis '
             '{:.0f} mm hinter der Vorderseite des Stirnbretts, über die ganze Spule ({:.0f} mm). Das Stirnbrett '
             'deckt sie außerhalb der Türöffnung zu und steht davor auf {:.0f} und dahinter auf {:.0f} mm. Sie '
             'kreuzt die Seitenwandnuten, die Wicklung liegt dort {:.1f} mm unter dem Polycarbonat'.format(
                 ok(mm('span_d - es_boden_t') >= 6 and unter_pc >= 1 and auflage_h >= 3 and auflage_v >= 6),
                 mm('es_nut_b'), mm('es_boden_t'), mm('span_d - es_boden_t'), auflage_v, mm('es_bx1 + span_d'),
                 mm('2 * es_ny1'), auflage_v, auflage_h, unter_pc))
    masse = spulenleisten_masse(b)
    gross = max(l for _, l, _, _ in masse)
    h.append('{}Abdeckleisten ({} Stück, PETG oder ASA, dunkel): im Stirnbrett je Seite 2 und oben 2, im Boden '
             'eine in der Türöffnung. {:.1f} mm schmaler als die Nut, in Silikon gesetzt, bündig. Oben bleibt bei '
             'y = {:.0f} mm eine Lücke von {:.0f} mm für die Zuleitung, die Wand der Riegelführung deckt sie zu. Unter '
             'dem Stirnbrett bleibt die Quernut ein geschlossener Kanal, die Fuge Stirnbrett–Boden außen mit '
             'Silikon abdichten. Größte Leiste {:.0f} mm{}'.format(
                 ok(gross <= BAURAUM_MM - 6), len(masse), 2 * mm('es_leiste_spiel'), mm('es_zul_y'),
                 mm('es_zul_luecke'), gross, ' – passt auf den A1' if gross <= BAURAUM_MM - 6 else ' – ZU LANG'))
    h.append('Einbau: Spule ins liegende Stirnbrett legen (unterer Schenkel steht {:.0f} mm über), Zuleitung '
             'zur Lücke oben führen, am Modul probelesen, dann die Leisten im Stirnbrett setzen. Das Stirnbrett '
             'kommt als erstes Brett senkrecht auf den Boden, der Schenkel taucht in die Quernut. Seitenwände und '
             'Dach von hinten, das Heckbrett, dann die Dachleisten. Danach die Bodenleiste in der Türöffnung. '
             'Zuletzt die Riegelführung: Zuleitung in ihren Kanal legen und durch das obere Rohr nach hinten '
             'ziehen (Rev. 27)'.format(
                 mm('-es_z0')))
    # Metall in Spulennähe: dämpft und verstimmt, deshalb eingebaut abgleichen
    s = schraubbild(b)
    schraube_boden = mm('boden_schraube_y - es_ya - spax_d / 2')
    fuehrung = mm('es_yi - schraube_y - spax_d / 2')
    fz = [z * 10 for z in s['fuehrung_z']]
    oben_frei = min(abs(z - mm('(es_zi1 + es_z1) / 2')) for z in fz) - mm('spax_d / 2 + es_band / 2')
    f = feld_am_heck(b)
    h.append('{}Metall bei der Spule: Bodenschrauben {:.0f} mm neben der Wicklung, Führungsschrauben {:.0f} mm '
             '(keine an der oberen Spulennut, nächste {:.0f} mm neben der Wicklung). Vorn kein Metall mehr '
             '(Rev. 27): Riegelstange Ø {:.0f} und Rohre aus GFK, Riegelführung aus PETG. Hubmagnet, Gehäuse und '
             'Akku am Heck, {:.0f} bis {:.0f} mm hinter der Spule (höchstens {:.1f} % des Felds der Spulenmitte). '
             'Schrauben bis 30 mm neben der Wicklung besser aus Edelstahl A2. Spule erst fertig eingebaut, mit '
             'Akku im Fach und verlegter Zuleitung, abgleichen und die Reichweite prüfen (docs/06)'.format(
                 ok(schraube_boden >= 5 and fuehrung >= 10 and oben_frei >= 5), schraube_boden, fuehrung,
                 oben_frei, mm('stift_d'), min(a for a, _ in f.values()), max(a for a, _ in f.values()),
                 max(v for _, v in f.values())))
    luft_rueck = mm('innen_l - napf_x - napf_d / 2')
    h.append('{}Lichtschranke A {:.0f} und B {:.0f} mm hinter dem Stirnbrett, {:.0f} mm hoch; Napf bis Heckbrett '
             '{:.0f} mm'.format(ok(luft_rueck > 0 and mm('ls_z') > mm('napf_h')),
                                mm('ls_a_x'), mm('ls_x'), mm('ls_z'), luft_rueck))
    return h


def hinweise_fuehrung(b):
    """Bericht zu den Abschnitten der Führungsschienen (Rev. 17). Nur Parameter
    und Lagen, läuft also auch ohne Fusion."""
    mm = b.mm
    ok = lambda bedingung: '' if bedingung else '! '
    n, grenzen = fuehrung_abschnitte(b)
    z_g = [mm(g) for g in grenzen]
    laengen = [z_g[k + 1] - z_g[k] for k in range(n)]
    loecher = [(mm(z), mm(r)) for z, r in fuehrung_loecher()]
    loecher += [(z * 10, mm('schraube_loch / 2')) for z in schraubbild(b)['fuehrung_z']]
    stoesse = z_g[1:-1]
    rand = min([abs(zs - z) - r for zs in stoesse for z, r in loecher] or [float('inf')])
    # Unter- und Oberkante der Tür laufen zwischen geschlossen und gespannt
    wege = [(mm('anschlag_z'), mm('tuer_offen_unten')),
            (mm('anschlag_z + tuer_h'), mm('tuer_offen_unten + tuer_h'))]
    gekreuzt = [z for z in stoesse if any(a < z < e for a, e in wege)]
    passt = max(laengen) <= BAURAUM_MM - 6
    if stoesse:
        stoss = 'Stoß bei {} mm, {:.1f} mm vom nächsten Lochrand, {}'.format(
            ', '.join('{:.0f}'.format(z) for z in stoesse), rand,
            'keine Türkante läuft darüber' if not gekreuzt else 'eine Türkante läuft darüber: im Schlitz anfasen')
    else:
        stoss = 'ohne Stoß'
    return ['{}Führungsschiene je Seite {} Abschnitte ({} mm) x {:.1f} x {:.1f} mm{}, Schlitz {:.0f} mm breit, '
            '{:.0f} mm tief; flach auf der Rückseite drucken. {}'.format(
                ok(passt and rand >= mm('fuehr_stoss_rand') - 0.01), n,
                ' und '.join('{:.0f}'.format(l) for l in laengen), mm('fuehr_y1 - fuehr_y0'),
                mm('-span_d - x_fuehr'), ' – passt auf den A1' if passt else ' – ZU LANG für den A1!',
                mm('spalt_d'), mm('schlitz_y - fuehr_y0'), stoss)]


def hinweise_sammeln(b, anzahl_loecher):
    mm = b.mm
    ok = lambda bedingung: '' if bedingung else '! '
    h = []

    # Aufbau: je Teil eine Komponente mit genau einem Körper
    mehrfach = [n for n, k in b.teile.items() if k.bRepBodies.count != 1]
    h.append('{}{} Teile als eigene Komponenten in {}{}'.format(
        ok(not mehrfach), len(b.teile), ', '.join(b.gruppen),
        ' – nicht genau ein Körper: ' + ', '.join(mehrfach) if mehrfach else ''))

    # Außenmaße über alle sichtbaren Körper, Gewicht ohne REF_-Körper
    lo, hi, masse = [1e9] * 3, [-1e9] * 3, 0.0
    for name, k in b.alle_koerper():
        if not k.isLightBulbOn:
            continue
        bb = k.boundingBox
        for j, (a, e) in enumerate(((bb.minPoint.x, bb.maxPoint.x),
                                    (bb.minPoint.y, bb.maxPoint.y),
                                    (bb.minPoint.z, bb.maxPoint.z))):
            lo[j], hi[j] = min(lo[j], a), max(hi[j], e)
        if not name.startswith('REF_'):
            masse += k.physicalProperties.mass
    h.append('Innenraum {:.0f} x {:.0f} x {:.0f} mm (L x B x H)'.format(
        mm('innen_l'), mm('innen_b'), mm('innen_h')))
    h.append('Außen ca. {:.0f} x {:.0f} x {:.0f} mm mit Magnet, Führung, Antennen, '
             'Lichtschranken und Elektronikgehäuse, ca. {:.1f} kg ohne REF-Teile (Akku, Platinen)'.format(
                 (hi[0] - lo[0]) * 10, (hi[1] - lo[1]) * 10, (hi[2] - lo[2]) * 10, masse))

    # Tür
    h.append('Öffnung {:.0f} x {:.0f} mm, Tür {:.0f} x {:.0f} x {:.0f} mm, überdeckt '
             'seitlich je {:.0f} und oben {:.0f} mm'.format(
                 mm('oeffnung_b'), mm('oeffnung_h'), mm('tuer_b'), mm('tuer_h'),
                 mm('tuer_d'), mm('tuer_ueberlapp'), mm('anschlag_z + tuer_h - oeffnung_h')))
    fall = mm('tuer_offen_unten - anschlag_z')
    h.append('Fallhöhe der Tür {:.0f} mm, freier Fall ca. {:.2f} s: Magnet mind. 0,5 s '
             'bestromen, damit die Riegelstange erst nach der Tür zurückkommt'.format(
                 fall, math.sqrt(2 * fall / 1000.0 / G)))

    # Riegel
    sperr = mm('stift_z - stift_d / 2 - anschlag_z - tuer_h')
    h.append('{}Aushebelsicherung: Tür zu, Luft Türoberkante bis Riegelstange {:.1f} mm'.format(
        ok(0.5 <= sperr <= 5.0), sperr))
    # Schwanzschutz (Rechnung ausführlich in sim/schwanz.py und docs/07)
    masse = mm('tuer_b') * mm('tuer_h') * mm('tuer_d') * 1.2e-6           # kg, Polycarbonat
    energie = masse * G * fall / 1000.0
    beim_aufprall = mm('anschlag_z - daempf_hub')
    h.append('{}Schwanzschutz: Tür steht zu {:.1f} mm über dem Boden (auf dem Dämpfer, Schlitzende bei {:.1f} mm), '
             'beim Aufprall mit ganz zusammengedrücktem Dämpfer {:.1f} mm, angehoben bis zum Riegel {:.1f} mm. '
             'Ein Schwanz bis {:.0f} mm Dicke wird nicht eingeklemmt'.format(
                 ok(mm('spalt_unten') >= 25 and beim_aufprall >= mm('spalt_unten') - 0.01),
                 mm('anschlag_z'), mm('schlitz_unten'), beim_aufprall, mm('anschlag_z + sperr_spalt'),
                 mm('spalt_unten')))
    h.append('{}Dämpfer (Rev. 25): je Führung ein Stück Moosgummi {:.0f} × {:.0f} × {:.0f} mm, selbstklebend, auf dem '
             'Anschlag (4 Stück), federt bis {:.1f} mm ein. Schont Tür und Führung und macht das Zufallen leiser. '
             'Geschlossen steht die Tür {:.1f} mm über dem Boden, sie ist {:.0f} mm hoch'.format(
                 ok(mm('daempf_min') < mm('daempf_d')), mm('spalt_d'), mm('schlitz_y - fuehr_y0 + 1 mm'),
                 mm('daempf_d'), mm('daempf_min'), mm('anschlag_z'), mm('tuer_h')))
    h.append('Keine Schwelle, Boden flach durch die Türebene. Spalt Tür zum Sturz der Öffnung {:.1f} mm. '
             'Fallenergie {:.2f} J ({:.0f} g aus {:.0f} mm), trifft nur einen Schwanz in der Luft. '
             'Türunterkante runden'.format(mm('-span_d - tuer_x1'), energie, masse * 1000, fall))
    # Hintere Tür
    rand_tuer = min(mm('steck_y - fuehr_y0'), mm('tuer_b / 2 - steck_y')) - mm('steck_d / 2')
    s_bild = schraubbild(b)
    zu_schraube = min(math.hypot(mm('schraube_y - steck_y'), mm(z) - zz * 10)
                      for z in ('stift_z', 'steck_offen_z') for zz in s_bild['fuehrung_z'])
    h.append('{}Hintere Tür wie vorn, Riegel per Hand: je Seite ein Steckbolzen Ø {:.0f} bei {:.0f} mm '
             '(verriegelt, {:.1f} mm über der Tür) oder {:.1f} mm (hält die offene Tür). Bolzen {:.1f} mm '
             'vom Rand der Türecke, {:.0f} mm von der nächsten Schraube'.format(
                 ok(rand_tuer >= 2 and zu_schraube >= mm('(steck_d + schraube_loch) / 2 + 3 mm')),
                 mm('steck_d'), mm('stift_z'), mm('stift_z - steck_d / 2 - anschlag_z - tuer_h'),
                 mm('steck_offen_z'), rand_tuer, zu_schraube))
    hub, hub_min = mm('riegel_hub'), mm('riegel_hub_min')
    h.append('{}Hubmagnet (Zugmagnet, stromlos ausgefahren): Hub {:.1f} mm, nötig {:.1f} mm{}'.format(
        ok(hub >= hub_min), hub, hub_min, '' if hub >= hub_min else ' – ZU KURZ'))
    h.append('{}Riegelloch {:.0f} mm über der Türunterkante, Riegelachse {:.0f} mm über dem Boden, '
             '{:.1f} mm über der Dachnut im Stirnbrett'.format(
                 ok(mm('loch_h') >= mm('2 * (stift_d + 1 mm)')
                    and mm('stift_z - stift_d / 2 - dach_oben - nut_spiel / 2') >= 3),
                 mm('loch_h'), mm('stift_z'),
                 mm('stift_z - stift_d / 2 - dach_oben - nut_spiel / 2')))
    lang_st = mm('stift_hinten - stift_spitze')
    h.append('{}Riegel (Rev. 27): Der Hubmagnet sitzt am Heck auf dem Dach (Magnethalter am Heckbrett, x = {:.0f} '
             'bis {:.0f} mm). Eine Riegelstange aus GFK Ø {:.0f} x {:.0f} mm läuft im Rohr {:.0f} x {:.0f} über das '
             'Dach nach vorn, durch die Riegelführung (PETG, x = 0 bis {:.0f} mm) und das Stirnbrett. Vorn ragt nur '
             'ihre Spitze {:.0f} mm vor die Tür. Vorderste Stelle der Falle: Boden bei {:.0f} mm'.format(
                 ok(mm('stift_spitze') >= mm('x_vorn')), mm('innen_l - halter_x2'), mm('innen_l'), mm('stift_d'),
                 lang_st, mm('rohr_d'), mm('rohr_d - 2 * rohr_wand'), mm('rf_x1'), mm('stift_vor'), mm('x_vorn')))
    rohr_l = mm('rohr_x1 - rohr_x0')
    dehnung = 7e-6 * lang_st * 40          # GFK, 40 K
    frei_kn = mm('kupplung_l + halter_stutzen - rohr_sockel')
    h.append('{}Riegelstange: Beim Auslösen zieht der Magnet (Zug), danach schiebt seine Feder sie mit wenigen N '
             'zurück. Im Rohr (innen {:.0f} mm, {:.0f} mm lang, Sockel {:.0f} mm tief, je Ende {:.0f} mm Luft) kann '
             'sie nicht ausknicken, frei ist sie nur vor dem Magneten auf ca. {:.0f} mm. Wärmedehnung bei 40 K ca. '
             '{:.2f} mm. Kupplung (Gewindehülse) vor dem Magneten: Länge so einstellen, dass die Spitze gespannt '
             '{:.0f} mm vor der Tür steht. Die Rohre stecken nur in den Sockeln, zum Tauschen einen Halter abschrauben'.format(
                 ok(mm('rohr_d - 2 * rohr_wand') > mm('stift_d') and mm('rohr_sockel') >= 3 * mm('rohr_luft') + 5
                    and dehnung < mm('stift_vor') / 2 and frei_kn <= 40),
                 mm('rohr_d - 2 * rohr_wand'), rohr_l, mm('rohr_sockel'), mm('rohr_luft'), frei_kn, dehnung,
                 mm('stift_vor')))
    rand_nut = mm('nut_y0 - schraube_y')
    rand_schlitz = mm('schraube_y - schlitz_y')
    h.append('{}Schrauben der Führungsschienen bei y = ±{:.1f} mm: {:.1f} mm zur Seitenwandnut, '
             '{:.1f} mm zum Schlitz (Achse)'.format(
                 ok(min(rand_nut, rand_schlitz) >= mm('schraube_loch')),
                 mm('schraube_y'), rand_nut, rand_schlitz))

    # Nuten, Überstand, Wärmedehnung der Seitenwand in der Nut
    laenge = mm('innen_l + 2 * sw_rand')
    dehnung_sw = ALPHA_PC * laenge * 40 / 2
    je_seite = mm('nut_spiel / 2')
    kippen = math.degrees(math.atan2(mm('nut_spiel'), mm('sw_rand')))
    druck = (mm('sw_band') - je_seite) / mm('sw_band') * 100
    h.append('{}Seitenwände mit Spiel (Rev. 24): je Seite {:.1f} mm Luft in der Nut, die Kante kann bis {:.0f}° '
             'kippen, die Wand liegt also frei auf und gibt bei einem Stoß nach. Kein Silikon, kein Kleber, '
             'keine Schrauben. Weiches Dichtband {:.1f} mm je Seite am Plattenrand ({:.0f} % zusammengedrückt) '
             'füllt den Spalt, dort klemmt keine Kralle, und die Wand klappert nicht. Abdeckungen der '
             'Lichtschranken {:.1f} mm vor der Wand'.format(
                 ok(je_seite >= 0.75 and 15 <= druck <= 50 and mm('sh_spalt') > je_seite),
                 je_seite, kippen, mm('sw_band'), druck, mm('sh_spalt')))
    h.append('{}Nuten {:.0f} x {:.0f} mm, Polycarbonat steckt {:.1f} mm tief, Luft am Nutgrund '
             '{:.1f} mm je Seite (Dehnung der Seitenwand bei 40 K ca. {:.1f} mm je Ende)'.format(
                 ok(mm('nut_luft') >= dehnung_sw), mm('pg_d + nut_spiel'), mm('nut_t'),
                 mm('sw_rand'), mm('nut_luft'), dehnung_sw))
    h.append('Holz steht {:.1f} mm über die Seitenwände (dazwischen liegt im Stirnbrett die Eingangsspule), '
             'Dach {:.0f} mm von den Außenkanten eingerückt. Seitenwände und Dach ohne Schrauben, ringsum in '
             'Nuten'.format(mm('aussen_y - pg_aussen'), mm('dach_einzug')))
    h += hinweise_dach(b)

    # Chip-Leser: Eingangsspule (Rev. 23)
    h += hinweise_eingangsspule(b)

    # Druckteile
    h += hinweise_fuehrung(b)
    h.append('Riegelführung {:.0f} x {:.0f} x {:.0f} mm, Magnethalter {:.0f} x {:.0f} x {:.0f} mm (PETG)'.format(
        mm('rf_x1'), mm('2 * rf_y'), mm('rf_z1 - halter_z0'), mm('halter_x2'), mm('2 * halter_y'),
        mm('rohr_z1 - halter_z0')))
    xs, _ = lueft_raster(b)
    frei = min(x * 10 for x in xs) - mm('lueft_d / 2') - mm('rf_x1')
    h.append('{}Riegelführung endet {:.1f} mm vor der ersten Lochspalte im Dach'.format(ok(frei >= 0), frei))
    tief_h = mm('spax_l_halter - halter_d')
    # Aussparung im Stutzen des Magnethalters: Abstand zu den Rohrsockeln und zum Magneten
    zug_innen = mm('halter_schraube_y - rf_senk / 2')
    sockel_aussen = max(abs(mm(y)) for _, y, _ in ROHRE) + mm('(rohr_d + rohr_spiel) / 2')
    h.append('{}Riegelführung (4 Schrauben) und Magnethalter (2) mit Spax 4 x {:.0f} in Stirn- bzw. Heckbrett: '
             '{:.0f} mm tief, Spitze {:.0f} mm vor der Außenseite, an der die Tür läuft. Unten durch Senkungen Ø '
             '{:.0f} im Block der Riegelführung, am Magnethalter durch je eine seitlich offene Aussparung im Stutzen '
             '({:.1f} mm neben dem nächsten Rohrsockel). Vorn Edelstahl A2, die oberen {:.0f} mm unter der Wicklung. '
             'Eine Bohrlehre für beide (am Heckbrett nur die unteren Löcher)'.format(
                 ok(mm('span_d') - tief_h >= 3 and tief_h >= 10 and mm('es_zi1 - rf_schraube_z - spax_d / 2') >= 30
                    and zug_innen - sockel_aussen >= 2 and zug_innen > mm('mag_b / 2')),
                 mm('spax_l_halter'), tief_h, mm('span_d') - tief_h, mm('rf_senk'), zug_innen - sockel_aussen,
                 mm('es_zi1 - rf_schraube_z - spax_d / 2')))

    h.append('Mechanik bewegen (Ändern -> Parameter): tuer_unten = anschlag_z schließt die Tür, '
             'riegel_zug = riegel_hub zieht die Riegelstange.')
    h.append('Hubmagnet ist nur ein Platzhalter {:.0f} x {:.0f} x {:.0f} mm: Kaufteil wählen, '
             'dann mag_* und riegel_hub anpassen.'.format(mm('mag_l'), mm('mag_b'), mm('mag_h')))
    n_seite, n_dach = anzahl_loecher
    d = mm('lueft_d')
    h.append('{}Lüftung: {} Löcher Ø {:.0f} in den Seitenwänden, {} im Dach, offen ca. {:.0f} cm²{}'.format(
        ok(d <= 30 and n_dach > 0), n_seite, d, n_dach,
        (n_seite + n_dach) * math.pi * (d / 20.0) ** 2,
        ' – Ø über 30 mm!' if d > 30 else ''))

    # Verschraubung (Spax)
    s = schraubbild(b)
    h.append('Schraublöcher: Dachleisten {} x Ø {:.1f} (oben ansenken), je Führungsschiene {} x Ø {:.1f} '
             '(je Abschnitt {}), Riegelführung 4 und Magnethalter 2 x Ø {:.1f}, Boden 4 x Ø {:.1f} (unten ansenken). '
             'Dach und Seitenwände keine. Bohrplan in docs/07'.format(
                 len(s['dachleiste']), mm('schraube_loch'), len(s['fuehrung_z']), mm('schraube_loch'),
                 '/'.join(str(len(zs)) for zs in s['fuehrung_abschnitte']),
                 mm('schraube_loch'), mm('schraube_loch')))
    # Bodenschrauben (Rev. 23): außen neben der Spulennut, Abstand zu ihr, zur
    # Außenkante und zur Seitenwandnut
    by = mm('boden_schraube_y')
    zur_es, zur_kante, zur_nut = by - mm('es_ny1'), mm('aussen_y') - by, by - mm('nut_y1')
    tief_b = mm('spax_l_boden - span_d')
    h.append('{}Boden in Stirn- und Heckbrett: je Seite eine Spax {:.0f} x {:.0f} von unten bei y = ±{:.0f} mm '
             '(außen neben der Spulennut, innen liegt unter dem Stirnbrett die Quernut), {:.0f} mm in die Kante '
             '(vorbohren Ø {:.1f}). Achse {:.1f} mm von der Spulennut, {:.1f} mm von der Außenkante, {:.1f} mm '
             'von der Seitenwandnut'.format(
                 ok(min(zur_es, zur_kante) >= 2 * mm('spax_d') and zur_nut >= mm('schraube_loch')
                    and tief_b >= 20),
                 mm('spax_d'), mm('spax_l_boden'), by, tief_b, mm('vorbohr_kante'),
                 zur_es, zur_kante, zur_nut))
    tief_f = mm('spax_l + span_d + x_fuehr')
    rest_f = mm('span_d') - tief_f
    tief_d = mm('spax_l_leiste - dl_h')
    rest_d = mm('holm_h') - tief_d
    yd = mm('dl_schraube_y')
    h.append('{}Spax {:.0f} x {:.0f} Führungsschienen: {:.0f} mm ins Stirnbrett, Spitze {:.0f} mm vor '
             'der Rückseite; je Seite eine 4 x 50 bei {:.0f} mm Höhe bis in den Oberholm'.format(
                 ok(rest_f >= 2 and tief_f >= 12 and min(len(zs) for zs in s['fuehrung_abschnitte']) >= 2),
                 mm('spax_d'), mm('spax_l'), tief_f, rest_f, s['fuehrung_holm_z'] * 10))
    zum_falz, zur_kante_d, zur_swnut = yd - mm('dl_falz_y'), mm('aussen_y') - yd, yd - mm('nut_y1')
    je_leiste = len(s['dachleiste']) // (2 * DACHLEISTE_TEILE)
    h.append('{}Dachleisten: je {} Spax {:.0f} x {:.0f} (Senkkopf, Edelstahl A2) bei y = ±{:.1f} mm, {:.0f} mm in die '
             'Oberholme, Spitze {:.0f} mm vor der Unterseite. Achse {:.1f} mm vom Falz, {:.1f} mm von der '
             'Außenkante, {:.1f} mm neben der Seitenwandnut unten im Oberholm'.format(
                 ok(rest_d >= 2 and tief_d >= 12 and min(zum_falz, zur_kante_d) >= 2 * mm('spax_d')
                    and zur_swnut >= mm('schraube_loch')),
                 je_leiste, mm('spax_d'), mm('spax_l_leiste'), yd, tief_d, rest_d, zum_falz, zur_kante_d,
                 zur_swnut))
    h.append('Führungsschrauben in {} mm Höhe, keine im Bereich der Dachnut des Stirnbretts'.format(
        ', '.join('{:.0f}'.format(z * 10) for z in s['fuehrung_z'])))
    h += hinweise_elektronik(b)
    h += hinweise_lichtschranken(b)
    h.append('Lüftungs- und Schraublöcher, die geneigte Kamera und die Schrauben unter den Füßen und in '
             'den Führungsschienen hängen nicht an Parametern: nach Änderung neu ausführen.')
    return h


def run(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface

        # 1) Neues Dokument — nie ins aktive Dokument bauen
        doc = app.documents.add(
            adsk.core.DocumentTypes.FusionDesignDocumentType)
        try:
            doc.name = '{}_r{}'.format(SKRIPT_NAME, REVISION)        # rein kosmetisch
        except RuntimeError:
            pass

        design = adsk.fusion.Design.cast(app.activeProduct)
        design.designType = adsk.fusion.DesignTypes.ParametricDesignType
        root = design.rootComponent

        # 2) User-Parameter
        up = design.userParameters
        for name, ausdruck, einheit, kommentar in PARAMETER:
            up.add(name, VI(ausdruck), einheit, kommentar)
        for name, ausdruck, kommentar in ABGELEITET:
            up.add(name, VI(ausdruck), 'mm', 'abgeleitet: ' + kommentar)
        for name, ausdruck, kommentar in STELLUNG:
            up.add(name, VI(ausdruck), 'mm', kommentar)

        # 3) Geometrie
        b = Bauer(design, root)
        geruest_bauen(b)
        tuer_bauen(b)
        riegel_bauen(b)
        riegel_hinten_bauen(b)
        anzahl_loecher = lueftung_bauen(b)
        lichtschranke_bauen(b)
        verschraubung_bauen(b)
        chipleser_referenz_bauen(b)
        ls_bauteile_bauen(b)
        eingangsspule_bauen(b)
        gehaeuse_bauen(b)
        kamera_bauen(b)
        lesemodul_bauen(b)
        kabelkanal_bauen(b)
        ls_abdeckungen_bauen(b)
        bohrlehre_magnethalter(app, design, b)
        bohrlehre_gehaeuse(app, design, b)

        # 4) Material und Optik
        materialien_und_optik(app, design, b)

        # 5) Ergebnis einpassen und Bericht ausgeben
        app.activeViewport.fit()
        hinweise = hinweise_sammeln(b, anzahl_loecher)
        hinweise += step_export(design, b)
        if b.ungebunden:
            hinweise.append('! Nicht parametrisch gebunden: ' + ', '.join(b.ungebunden))
        if b.ausgelassen:
            hinweise.append('! Schnitt ohne Treffer, nicht angelegt: ' + ', '.join(b.ausgelassen))
        validierungs_bericht(app, design, ui, hinweise=hinweise)

    except:
        if ui:
            ui.messageBox('Skript fehlgeschlagen:\n{}'.format(
                traceback.format_exc()))
