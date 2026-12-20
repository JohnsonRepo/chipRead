# Kastenfalle.py – erstes Mechanik-Modell der eigenen Kastenfalle
#
# Erzeugt ein neues Dokument. Jedes Teil ist eine eigene Komponente mit genau
# einem Körper und lässt sich einzeln als STEP exportieren (STEP_EXPORT unten
# oder in Fusion). Die Teile liegen in Gruppen (Komponenten im Browser):
#   - Geruest_Holz (bis Rev. 41 Geruest_Spanplatte; seit Rev. 42 Birke-Multiplex 18 mm):
#     Boden, Stirnbrett, Heckbrett, zwei Oberholme an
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
#     Abschnitte geteilt, die auf den A1 passen, der Magnethalter auf dem
#     Dach, das Elektronikgehäuse mit Deckel und Klappe auf zwei Füßen, die
#     Kamerahaube darunter, der Wickelrahmen der Napfspule aus zwei Lagen
#     mit je vier Ecken und versetzten Stößen (Wickelrahmen_vorn_,
#     Wickelrahmen_hinten_, hinten oben ein Steg unter dem Dach) mit zwei
#     Abdeckstreifen für die Seitenschenkel (Wickelrahmen_Abdeckung_), die
#     Abdeckungen der Lichtschranken und die Bohrlehren (ausgeblendet).
#   - Kaufteile: Riegelstift (Stahl), zwei Steckbolzen (Stahl), Scharnierstift,
#     Schrauben und Muttern M3 aus Polyamid am Wickelrahmen (Rev. 38).
#   - Elektronik: REF_-Platzhalter der Schaltung aus docs/10 (Akku, Akkuplatte,
#     HAT, Pi, Lochrasterplatine mit ESP32, Wandler, Funkempfänger,
#     LTE-Antenne, Taster, Kippschalter, Kamera, IR-Strahler, Lesemodul,
#     Kabelkanäle).
#   - Referenz: Hubmagnet als Platzhalter und die REF_-Teile für den
#     Chip-Leser: Futternapf, die Napfspule im Wickelrahmen (Rev. 30),
#     Sender und Empfänger der Lichtschranken T (Tür), A (Eingang) und B
#     (Napf) in ihren Abdeckungen außen an beiden Seitenwänden.
# Alle Komponenten liegen unverschoben im Ursprung der Falle und sind fixiert.
# Bewegt wird über Parameter, nicht durch Ziehen.
#
# Mechanik: Fallschieber mit Riegel am Hubmagneten.
#   Der Hubmagnet liegt auf dem Dach direkt hinter dem Stirnbrett, nach vorn
#   ragt nichts über die Falle. Sein Stift läuft waagerecht durch eine Bohrung
#   im Stirnbrett. Gespannt steckt er im Loch der Tür und trägt sie. Der Magnet
#   (Zugmagnet, stromlos von seiner Feder ausgefahren) zieht den Stift kurz
#   zurück, die Tür fällt. Danach fährt der Stift wieder aus und liegt knapp
#   über der Oberkante der geschlossenen Tür. Das ist die Aushebelsicherung,
#   ohne weiteres Teil. Strom fließt nur beim Auslösen.
#
# Elektronik (Rev. 12, Schaltung in docs/10): Das Gehäuse steht vorn auf dem
#   Dach direkt hinter dem Stirnbrett und ist von vorn nicht zu sehen. Links
#   das Akkufach mit Klappe (NP-F-Akku), rechts das Elektronikfach mit
#   verschraubtem Deckel, darauf Taster mit Leuchtring und Kippschalter
#   AUTO/FUNK. Es steht auf zwei Füßen auf den Dachleisten, geh_luft über dem
#   Dach, kein Teil deckt ein Lüftungsloch zu. Die Füße sind durch die
#   Dachleisten in die Oberholme geschraubt (Rev. 26), das Gehäuse zusätzlich
#   ins Stirnbrett. Darunter sitzen der Magnethalter und die Kamerahaube direkt
#   hinter dem Stirnbrett: Die Kamera (Rev. 18, seit Rev. 40 ein Modul
#   OV7670/OV7725 mit Stiftleiste) blickt schräg nach hinten durch das Dach
#   in die Falle, die Dachlöcher unter der Haube entfallen. Das Lesemodul
#   sitzt im Elektronikfach (Rev. 23), die Zuleitung der Napfspule kommt im
#   rechten Kabelkanal (Rev. 28). Mit TESTBOX = True (Rev. 40) steht an
#   derselben Stelle die Testbox für den Vortest bis zur Steuerplatine.
#
# Antenne (Rev. 28, Entscheidung des Entwicklers 04.12.2026): die Napfspule,
#   eine selbst gewickelte Rahmenspule außen um den Kasten, auf Höhe des
#   Nackens der Katze, die am Napf frisst. Seit Rev. 29 (Konzept des
#   Entwicklers) wird sie vorher in einen engen gedruckten Wickelrahmen
#   gewickelt und mit Silikon vergossen. Seit Rev. 30 (Vorgabe des
#   Entwicklers) liegt sie unten in einer Spulennut oben im Boden, oben in
#   Spulennuten in der Unterseite der Oberholme, an den Seiten außen in der
#   Vertiefung neben den Seitenwänden; zwischen den Oberholmen läuft der
#   Rahmen als Steg unter dem Dach. Sie kommt beim Zusammenbau vor den
#   Seitenwänden und Oberholmen hinein. Die Falle steht flach. Der Rahmen
#   besteht seit Rev. 32 aus zwei Lagen, die ohne Stützen drucken. Bis Rev. 27
#   war es die gekaufte Rahmenantenne als Eingangsspule im Stirnbrett (die
#   Katze lief beim Hereinkommen hindurch), bis Rev. 22 Dach-, Seiten-, Boden-
#   und Rahmenspule (Vergleich docs/08, sim/napfspule.py).
#
# Koordinaten: x = Länge (Innenseite Stirnbrett bei 0, Heckbrett bei +x),
# y = Breite (Mitte 0, +y = links, von der Tür aus gesehen), z = Höhe
# (Bodenoberseite = 0).
#
# Mechanik bewegen, unter Ändern -> Parameter:
#   tuer_unten  Türunterkante über Boden: anschlag_z = zu, tuer_offen_unten = gespannt
#   riegel_zug  0 mm = Stift ausgefahren, riegel_hub = vom Magneten gezogen
#   tuer_hinten_unten, steck_z  hintere Tür und Steckbolzen (zu / offen halten)
# Alle Maße sind User-Parameter und bauen das Modell live um. Ausnahmen: Die
# Lüftungslöcher, die geneigte Kamera und die Schrauben unter den Füßen und in
# den Führungsschienen werden beim Skriptlauf gesetzt, nach Änderungen neu
# ausführen.
#
# Daneben gehört die gleichnamige .manifest-Datei.

import adsk.core, adsk.fusion, traceback, math, os

SKRIPT_NAME = 'Kastenfalle'   # = Dateiname des Skripts
REVISION = 43                 # bei jeder Änderung hochzählen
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
# r27: (04.12.2026, nur im Git-Verlauf) Elektronikgehäuse, Kamerahaube, Lesemodul und
#     Hubmagnet ans Heck, Riegelstange aus GFK über das Dach, damit sie weit von der
#     Eingangsspule im Stirnbrett weg sind.
# r28: Napfspule statt Eingangsspule (04.12.2026, Test des Entwicklers: Läuft die Katze nur
#     kurz durch die Spule, reicht das nicht immer; besser liest die Spule am Napf, während
#     die Katze einige Sekunden frisst). Laut sim/napfspule.py liest eine Spule hinter dem
#     Napf (im Heckbrett) nicht, der Nacken muss beim Fressen in der Spulenebene liegen.
#     Entscheidung des Entwicklers: selbst gewickelte Rahmenspule außen um den Kasten bei
#     ns_x, im Ring der Spulenhalter wie Stufe 2 bis Rev. 22 (vier Träger, vier Deckel mit
#     Feder, Zunge in der Vertiefung, kein Metall), oben über den Dachleisten (Rev. 26),
#     darunter zwei Kufen. Die Spulenenden gehen rechts durch die Zunge in den Kabelkanal
#     und durch eine eigene Kabelverschraubung ins Elektronikgehäuse. Elektronik, Kamera
#     und Hubmagnet wieder vorn wie Rev. 26 (Wunsch des Entwicklers, die Spule ist jetzt
#     ca. 50 cm weit weg), Riegelstift aus Stahl, Rev. 27 entfällt. Spulennut und Quernut
#     der Eingangsspule, ihre Abdeckleisten und das Loch in der Vorderwand des Gehäuses
#     entfallen. Außenmaße, Nuten, Schrauben und Polycarbonat bleiben wie Rev. 26
#     (holz_ueber hält aussen_y bei 200 mm).
# r29: Napfspule im Wickelrahmen (04.12.2026, Vorgabe des Entwicklers: Nut im Boden statt
#     Ring unter dem Boden und Kufen; Spule in einer engen gedruckten Form wickeln, mit
#     Silikon vergießen und als Ganzes einlegen, damit sie sich nicht verformt). Vier
#     Rahmenecken mit nach außen offenem Kanal, auf dem Wickelbrett verklebt und gewickelt.
#     Unten schmal in der Spulennut (von unten quer durch den Boden, 6 x 6 mm), Seiten und
#     oben breiter. Die geschlossene Spule passt nur von hinten über den Kasten, wenn das
#     Heckbrett ab ist (Stirn- und Heckbrett sind 486 mm hoch); dazu liegt sie oben auf den
#     Dachleisten, unten frei, und wird bei ns_x um sr_hub in die Nut gehoben, zwei
#     Auflagen füllen dann den Spalt über den Dachleisten. Kufen, Spulenhalter mit Zunge
#     und Deckel entfallen, die Falle steht wieder auf dem Boden.
# r30: Spulennuten oben im Boden und in den Oberholmen (04.12.2026, Vorgabe des Entwicklers:
#     die Nut für die Unterseite der Spule auf der Oberseite der Bodenplatte, die
#     Oberseite in einer Nut in den Oberholmen). Auf Rückfrage gewählt: Seitenschenkel außen
#     in der Vertiefung (zwischen Seitenwand und Holzkante), oben in der Mitte ein
#     gedruckter Steg unter dem Dach. Die Nuten (bn_b x bn_t, Fräser 6 mm, außen gestoppt)
#     gehen unter bzw. über den Seitenwandnuten durch, Boden und Oberholm behalten dort
#     5,5 mm. Füllstücke am Rahmen schließen die Bodennut zwischen den Seitenwänden und den
#     Schlitz unter den Oberholmen. Die Spule ist kleiner (Drahtmitte ca. 346 x 254 mm),
#     Startwert 23 Windungen. Auflagen, Hub und Kerbe entfallen, die Kabelkanäle laufen
#     wieder durch, die Spulenenden gehen unter dem rechten Oberholm in den Kanal.
#     Zusammenbau: Boden und Stirnbrett, Rahmen in die Bodennut, Seitenwände von hinten
#     durch den Rahmen, Oberholme von oben, Dach von hinten über den Steg, dann Heckbrett
#     und Dachleisten. Ausbauen lässt sich die Spule nur durch Zerlegen.
# r31: Flachdübel an den Stößen des Wickelrahmens (04.12.2026, auf Nachfrage des
#     Entwicklers, wie die Ecken zum Wickeln verbunden werden; angeboten waren Zapfen an
#     der einen Ecke). Bis Rev. 30 waren sie nur stumpf gestoßen und verklebt; das
#     Wickelbrett ist je Seite 0,5 mm kleiner als die Öffnung, die Ecken konnten also bis
#     0,5 mm versetzt liegen (Stufe am Kanalgrund, scheuert am Lack). Ein angeformter
#     Zapfen säße an der Rückseite, beim Druck also oben, und hinge 8 mm frei über (vorn
#     liegt an den Seiten der Kanal). Deshalb hat jeder Stoß eine Tasche, die in beide
#     Ecken reicht und nach hinten offen ist (ohne Stützen), und einen losen Flachdübel
#     16 x 1,8 x 3,5 mm (Wickelrahmen_Duebel_*, flach gedruckt). Rahmen mit der
#     Vorderseite auf den Tisch um das Wickelbrett, Dübel mit 2K-Epoxid von oben in die
#     Taschen, Reihenfolge egal. Die Dübel richten den Kanalgrund quer zum Schenkel aus.
#     Die Ecken bleiben so groß wie in Rev. 30, am Holz ändert sich nichts.
# r32: Wickelrahmen in zwei Lagen, ohne Stützen druckbar (07.12.2026, Rückmeldung des
#     Entwicklers: beim Druck auf dem A1 Fäden und Stützen in der Rille). Bis Rev. 31 lag
#     jede Ecke mit der Vorderseite auf dem Bett. Die hintere Kanalwand hing dann 3 mm
#     frei über dem nach außen offenen Kanal (am Steg 9 mm), und in den oberen Ecken
#     standen ab 5,4 mm Höhe zwei getrennte Inseln (Seitenschenkel und Steg), dazwischen
#     zog die Düse Fäden. Jetzt ist jede Ecke an der Rückseite des Kanals (sr_kx1)
#     geteilt: vorn Kanalgrund, vordere Kanalwand und Füllstücke (Wickelrahmen_vorn_*,
#     oben eine Feder 0,6 x 0,4 mm auf dem Kanalgrund, um die Ecke herum), hinten die
#     hintere Kanalwand als flache Platte mit dem Steg (Wickelrahmen_hinten_*, unten die
#     Nut für die Feder). Beide Lagen liegen mit der Vorderseite auf dem Bett, nichts
#     hängt über. Die Stöße der hinteren Lage liegen sr_versatz neben denen der vorderen
#     (Windrad), jede hintere Ecke überbrückt einen Stoß der vorderen, die Feder läuft
#     unter den Stößen der hinteren durch und richtet den Kanalgrund aus. Die
#     Seitenschenkel sind jetzt überall 5,4 mm lang (bis Rev. 31 in der Vertiefung 12 mm),
#     breit bleibt nur der Steg. Flachdübel und Taschen aus Rev. 31 entfallen. Am Holz
#     ändert sich nichts.
# r33: Wickelkanal tiefer (10.12.2026, Wunsch des Entwicklers: mehr Spiel für die Wicklung,
#     die Nut wird danach mit Elektronik-Silikon und einer Abdeckung versiegelt). ns_w 3
#     statt 2 mm, der Kanal ist damit 4 statt 3 mm tief (Wicklung 3, Silikon 1), 23
#     Windungen füllen 39 statt 58 % des Platzes. Der Rahmen wird 1 mm stärker (sr_d 5,5),
#     nur nach außen: Innenseiten, Kanalgrund, Feder und Nut bleiben, wo sie waren. Die
#     Spulennuten in Boden und Oberholmen werden 1 mm tiefer (14,5 statt 13,5 mm), unter
#     bzw. über ihnen bleiben 4,5 statt 5,5 mm Holz. Breiter (x) geht der Kanal nicht, ohne
#     die 6-mm-Spulennut zu verbreitern.
# r34: Abdeckstreifen für die Seitenschenkel (10.12.2026, Wunsch des Entwicklers: den Kanal
#     nach dem Vergießen abdecken). Nur an den Seiten ist dafür Platz: unten liegt der Kanal
#     auf dem Grund der Bodennut, oben 0,5 mm unter dem Grund der Oberholmnut, am Steg unter
#     dem Dach. Je Seite ein flacher Streifen (Wickelrahmen_Abdeckung_links/_rechts) über
#     die ganze Außenseite des Schenkels, mit einer Rippe, die in den Kanal greift und den
#     Streifen ausrichtet. Er reicht von sr_abd_luft über dem Boden bis sr_abd_luft unter
#     den Oberholm, auf der Seite der Spulenenden nur bis sr_abd_ende unter ihre
#     Austrittsstelle. In das frische Silikon gedrückt, flach gedruckt (Außenseite auf
#     dem Bett, Rippe oben). Am Holz und am Rahmen ändert sich nichts.
# r35: Klebezunge am Wickelrahmen (10.12.2026, Wunsch des Entwicklers: der Rahmen soll mit
#     2K-Epoxid verklebt von allein halten; bisher hielt nur der untere Teil). Bis Rev. 34
#     berührten sich die beiden Lagen an den Seitenschenkeln und am Steg nur auf dem 0,6 mm
#     schmalen Streifen des Kanalgrunds neben der Feder: Die Stöße oben und an den Seiten
#     waren mit ca. 18 mm² überbrückt, unten tragen die Füllstücke. Jetzt läuft der
#     Kanalgrund der vorderen Lage dort, wo der Rahmen 12 mm tief sein darf, hinter dem
#     Kanal als Klebezunge weiter bis sr_x2 (seit Rev. 36 sr_x1): an den Seitenschenkeln in der Vertiefung
#     (sr_kz0 bis sr_kz1) und unter dem Steg. Die hintere Lage ist dort ebenso tief und
#     liegt außen an der Zunge, mit sr_kl_spiel Klebespalt. Jeder Stoß ist damit auf
#     sr_versatz mit ca. 234 mm² überbrückt (pruefen.py, klebeflaechen()). Die hintere
#     Unterkante des Stegs ist jetzt die Kante der Zunge, R 1,5 statt 2. Am Holz, an der
#     Wicklung und an den Abdeckstreifen ändert sich nichts.
# r36: Steifer Wickelrahmen (11.12.2026, Rückmeldung des Entwicklers: der Rahmen ist sehr
#     wackelig). Ursache laut sim/wickelrahmen.py: In den Spulennuten war er nur 5,4 x 5,5 mm
#     stark und dort ein nach außen offenes C, an den vier Ecken also fast ohne
#     Verdrehsteifigkeit (ca. 8 mm^4). Eine Rippe an den Seiten allein hilft deshalb kaum.
#     Jetzt sind die Spulennuten 18 statt 6 mm breit (bn_b, drei Gänge mit dem 6-mm-Fräser
#     bn_fraeser, mittig um die Spule, bn_gaenge()), der Rahmen ist überall 17,4 mm lang
#     (x), der Kanal bleibt in der Mitte bei ns_x. Vordere Lage 7,2 mm vor dem Kanal,
#     hintere Lage 7,2 mm dahinter, Klebezunge und Steg bis sr_x1 (sr_x2 und sr_breit
#     entfallen). An den Seitenschenkeln der vorderen Lage eine Rippe vor dem Kanal, 10 mm
#     nach außen in die Vertiefung (sr_rippe, sr_ry, Ecken gefast), der Abdeckstreifen
#     liegt dahinter (sr_wx0 bis sr_wx1). Laut Balkenmodell gegen Verdrehen ca. 17-mal,
#     gegen Kippen in der Bodennut ca. 38-mal, in der Ebene ca. 6-mal so steif. Zum
#     nächsten Lüftungsloch vorn und hinten je 11,3 mm. Wicklung, Feld, Füllstückhöhen,
#     Wickelbrett und Abdeckstreifen bleiben; am Holz werden die drei Spulennuten breiter.
# r37: Steckverbindungen am Wickelrahmen (14.12.2026, Wunsch des Entwicklers: der Rahmen
#     soll durch Steckverbindungen zusammenhalten und zusätzlich verklebt werden; die
#     verklebte Antenne blieb auf Dauer nicht stabil). An jedem der acht Stöße ein
#     Schwalbenschwanz in der Rahmenebene (sr_sw_*), durch die ganze Lage, beim Druck
#     senkrecht, ohne Überhang: Die Ecken werden von oben ineinandergesetzt und halten in
#     der Ebene ohne Kleber zusammen. Oben und unten verbinden zehn lose Steckstifte
#     (Achtkant Ø 5 x 8, liegend gedruckt, sr_stift_*) die beiden Lagen neben jedem Stoß
#     und an den Ecken. Dafür reicht der Steg zwischen den Oberholmen jetzt so tief wie die
#     Füllstücke unter ihnen (sr_sz0 = sr_fz1, 18,5 statt 10,5 mm hoch), die Klebezunge
#     unter dem Steg entfällt, die Lagen liegen dort wie unten flächig aneinander. Die
#     hintere Lage bekommt an den Seitenschenkeln ebenfalls eine Rippe (hinter dem
#     Abdeckstreifen, sr_rx2), sonst wäre dort für den Schwalbenschwanz kein Platz, und wird
#     mit der Rückseite auf das Bett gelegt. Das Wickelbrett braucht keine Ausklinkung mehr.
#     In Richtung der Spulenachse halten Schwalbenschwänze und Stifte nur durch Reibung, dort
#     hält der Kleber (und eingebaut die Spulennuten). Wicklung, Feld, Holz und
#     Abdeckstreifen bleiben.
# r38: Verschraubte Stöße oben und unten (16.12.2026, Rückmeldung des Entwicklers: an den
#     Seiten ist der Rahmen jetzt stabil, oben und unten sehr wackelig). Ursache: Die linke
#     und die rechte Hälfte hängen nur oben und unten in der Mitte zusammen. Dort greifen
#     zwei Schwalbenschwänze, die sich in Richtung der Spulenachse schieben lassen, und die
#     30 mm Überlappung der Lagen trug nur einen Stift, um den sich die Hälften wie ein Buch
#     aufklappen ließen. Jetzt je Stoß oben und unten eine Senkschraube M3 x 16 aus
#     Polyamid quer durch beide Lagen (sr_schrauben(), sr_schr_*): vorn rund mit Senkung 90°
#     in Stufen von sr_schicht, hinten eine Tasche für die Mutter M3 in der Rückseite
#     (sr_mu_*) mit zwei Brückenschichten, beides liegt beim Druck auf dem Bett, ohne
#     Stützen. Die Stöße der hinteren Lage liegen oben und unten 57 statt 30 mm neben denen
#     der vorderen (sr_versatz_ou): Die Stifte bei 15 und 45 mm liegen beide in der
#     Überlappung, die Schraube mittig dazwischen (sr_schr_y). Die längste hintere Ecke wird
#     243 mm lang; damit sie auf den A1 passt, trägt am oberen Stoß der hinteren Lage die
#     rechte Ecke den Zapfen (sr_schwalben()). Die vorderen Ecken ändern sich nur um Loch und
#     Senkung: Schon gedruckte bohrt man mit der Bohrlehre_Wickelrahmen (Zapfen in den
#     Stiftlöchern, ausgeblendet), neu drucken muss man nur die vier hinteren Ecken. An den
#     Seiten, am Holz, an Wicklung, Feld und Abdeckstreifen ändert sich nichts.
# r39: Schrauben M3 x 12 statt 16 (16.12.2026, der Entwickler hat Senkschrauben M3 x 12 aus
#     Polyamid da und druckt den Rahmen ohnehin ganz neu). Mit 12 mm endete die Spitze 1,2 mm
#     vor der Mutter. Der Kopf sitzt jetzt so tief, dass die Spitze wie bisher sr_schr_ueber
#     über die Mutter hinausragt (sr_kopf_x, aus sr_schr_l abgeleitet): 4,2 mm unter der
#     Vorderseite in einer Bohrung Ø sr_senk_d, darunter die Senkung (sr_senk_x). Mit 16 mm
#     ergäbe sich wieder Rev. 38. Damit die Wand zur gefasten Unterkante des Stegs nicht unter
#     1,6 mm fällt, liegen die Schrauben sr_schr_dz = 0,5 mm neben der Höhe der Stifte, zum
#     Kanal hin (unten tiefer, oben höher); die Bohrlehre bleibt symmetrisch (um 180° gedreht
#     zeigt die Führung auf die andere Seite). Mutter, Tasche, hintere Ecken, Stifte und
#     Zusammenbau bleiben.
#     Nachtrag 16.12.2026: Kabelkanal 15 x 15 mm bestellt (kanal_t 15 statt 12, kanal_b
#     bleibt 15); pruefen.py ohne Befund, sonst nichts geändert.
# r40: Testbox für den Vortest (17.12.2026, Wunsch des Entwicklers: eine Elektronikbox für
#     den Test mit dem jetzigen Aufbau, bis die Steuerplatine von PCBWay da ist). Schalter
#     TESTBOX (True): Statt des Elektronikgehäuses steht an derselben Stelle auf denselben
#     Füßen eine Box 200 x 250 x 105 mm (TESTBOX_WERTE, Wand 2,4, Trennwand 5). Links das
#     Akkufach: die gemessene Akkuplatte NP-F 92 x 52 x 23 längs hochkant an der Trennwand auf
#     zwei Stützen, mit M6 x 10 durch die Trennwand, Platz für gerade USB-Stecker an beiden
#     Enden und den Stecker 8 V oben (Buchsen laut Entwickler: USB-C/USB-A an den Enden, 8 V an
#     beiden Seiten). Rechts das Elektronikfach mit einem ganzen Steckbrett (830 Kontakte) auf
#     Schienen, darauf das Waveshare ESP32-S3-DEV-KIT-N8R8, das A7670E-HAT auf vier Säulen,
#     das Lesemodul ZC-134 im Rahmen (es treibt die Napfspule), FPC-Antenne an der Rückwand,
#     GNSS-Antenne unter dem Deckel; Kabelverschraubungen M12 für Napfspule und
#     Lichtschranken, Druckausgleich, sieben Schrauben im Deckel (TB_DOM_EXTRA), keine
#     Bedienelemente. Platzhalter für Stecker, Gegenmuttern und Schraubenköpfe (pruefen.py).
#     gehaeuse_bauen() ist dafür in Bausteine geteilt (gehaeuse_schale, magnet_saeule,
#     stirnbrett_schrauben, deckel_bauen, klappe_bauen, fuesse_bauen); mit TESTBOX = False
#     entsteht das Gehäuse wie in Rev. 39, bis auf drei Punkte, die für beide gelten:
#     Kamerahaube für das Kameramodul OV7670/OV7725 mit Stiftleiste 2 x 9 statt der Arducam
#     B0423 (kam_stift_*, Halteplatte endet unter der Stiftleiste, Schlitz für die
#     Dupont-Kabel aus kamera_schlitz(), filterloser Block entfällt, Bildfeld 65° x 51°;
#     die Halteplatte geht von Wand zu Wand, kam_kabel entfällt, eine Rippe kam_rippe
#     verbindet sie mit Kopfplatte und Vorderwand), die Scharnierachse der Klappe an deren
#     Unterseite (sch_z), die Platte beginnt an der Achse, und unter den Gelenkaugen am
#     Gehäuse je ein Keil unter 45° zur Vorderwand (scharnier_stuetze). Damit drucken
#     Gehäuse (Boden unten), Klappe (Oberseite unten), Kamerahaube (Kopfplatte unten) und
#     Füße (Oberseite unten) ohne Stützen; die Durchlässe der Testbox sind oben spitz.
#     testbox_3mf.py schreibt die Druckteile der Testbox als Bambu-Studio-Projekt und prüft
#     Überhang und Halt Schicht für Schicht.
#     Nachtrag 17.12.2026 (Vorgabe des Entwicklers: der 30-cm-Wickelrahmen 23 mm breiter, die
#     Falle bleibt): Parameter sr_breiter (Standard 0), die Seitenschenkel rücken je Seite
#     sr_breiter / 2 nach außen. Damit die lange hintere Ecke oben und unten auf den A1 passt
#     (sonst 254,5 mm), liegen die Stöße oben und unten bei sr_jo bzw. sr_ju (= ±sr_breiter / 2)
#     statt in der Mitte, Stifte, Schraube und hinterer Stoß gehen mit. Mit sr_breiter = 0
#     ändert sich nichts. wickelrahmen_3mf.py --innen-h 300 --breiter 23.
# r41: Wickelrahmen der Falle 23 mm breiter (17.12.2026, Vorgabe des Entwicklers: der Rahmen,
#     der in die Falle kommt, 23 mm breiter; die Falle nicht 30 cm hoch, die Polycarbonatplatten
#     sind bestellt, also der Rahmen wieder 25 cm). sr_breiter ist jetzt 23 mm: Seitenschenkel
#     je Seite 11,5 mm weiter außen in der Vertiefung, Stöße oben und unten 11,5 mm aus der
#     Mitte, Drahtmitte 370 x 254,5 statt 347 x 254,5 mm, Wickelbrett 363 x 231. Am Holz werden
#     nur die Spulennuten in Boden und Oberholmen je Seite 11,5 mm länger (bn_y). Die Rippe an
#     den Seitenschenkeln endet 2,5 statt 14 mm vor der Holzkante; der Bericht verlangt jetzt
#     nur noch, dass sie im Holz bleibt (2 mm), damit liegt die Falle auf dem Holz auf, nicht
#     auf der Rippe. Zwischen Seitenwandnut und Seitenschenkel läge in Boden- und
#     Oberholmnut je ein ca. 12 mm langes Stück frei (unten stünde Wasser darin): Füllstück
#     außen (_Fuellung_aussen) wie die Füllstücke innen. Falle, Polycarbonat, Wicklung
#     (23 Windungen) und Abdeckstreifen bleiben.
# r42: Seitenwandnut wie gefräst, Birke-Multiplex 18 mm, Schrauben an allen vier Seiten
#     (18.12.2026). Der Entwickler hat die Seitenwandnuten im Boden gefräst, laut seinen Fotos
#     ca. 16,8 bis 23,6 mm von der Außenkante statt 30 bis 36 mm: Der Rahmen aus Rev. 41 wäre
#     je Seite 1,5 bis 2 mm zu schmal gewesen. Auf Vorschlag folgt das Modell der Nut: nut_y0/1
#     177/183 (innen_b 356 statt 330, Außenmaß 400 bleibt), nut_tol 1 mm zusätzlicher Abstand von
#     Rahmen und Füllstücken zur Nut (Fotomaß). Holz ist Birke-Multiplex 18 mm (span_d, Boden
#     822 x 400 wie geliefert); innen_h 249, damit die Unterseite der Oberholme bei 231 mm
#     bleibt: Seitenwände, Tür (236 mm, halter_luft 1,5) und Dach (763 x 336) bleiben, das
#     Polycarbonat ist bestellt. Führungen bleiben (schraube_y 151 fest). Schrauben: Dachleisten
#     4 x 30 bei 191,5 mm (sonst in der Seitenwandnut), Gehäusefüße 4 x 40. Testbox 58 mm über
#     dem Dach (Feld knapp unter 5 %). Röhrchen der Lichtschranken 17 statt 30 mm, die
#     Abdeckungen stehen weiter 6 mm über das Holz. Wickelrahmen: sr_breiter 0, der Rahmen folgt
#     der Nut (Drahtmitte 375 x 254,5, Wickelbrett 368 x 231), längste hintere Ecke bleibt
#     243 mm (sr_hinten_l, Stöße oben und unten 13 mm aus der Mitte), Rippe 9 statt 10 mm
#     (1 mm vor der Holzkante), Spulennut 6,5 mm vor der Außenkante, 3,5 mm Holz darunter bzw.
#     darüber (Multiplex). Neu: je Seitenschenkel eine Senkschraube M3 x 12 mit Mutter durch
#     beide Rippen über dem Abdeckstreifen (sr_schrauben() 'links'/'rechts', Tasche gedreht),
#     dazwischen ein gedruckter Klotz im Schlitz (Wickelrahmen_Klotz_*, sr_klotz_*), eingesetzt
#     nach Wickeln, Silikon und Abdeckstreifen. Material Birke-Multiplex im Standardblock,
#     Gruppe Geruest_Holz. Alle acht Ecken neu drucken.
# r43: Abdeckungen der Lichtschranken hinten offen (20.12.2026, Frage des Entwicklers, wie die
#     Dioden zu befestigen sind; in Bambu Studio sah er nur volle Körper). Seit Rev. 15 schloss
#     eine 3 mm starke Rückwand (lsh_wand) Fassung und Raum für die Beinchen ganz ein: Die LED
#     bzw. der Fototransistor (Kragen Ø 5,8) passte weder durch den Lichtkanal Ø 5 noch durch die
#     Kabelnut 4 x 4 hinein, und alle Öffnungen lagen auf der Wandseite, die beim Druck auf dem
#     Bett liegt. Jetzt geht der Raum hinter der Fassung (_Hinten, 8 x 13 mm) durch die Rückwand
#     nach außen: Bauteil von außen einsetzen, Raum danach mit schwarzem, neutral vernetzendem
#     Silikon bündig füllen (hält das Bauteil, dichtet gegen Licht und Regen; am 20.12.2026 statt
#     Heißkleber, nur Text, gleiche Geometrie, deshalb weiter Rev. 43). Holz, Polycarbonat und alles
#     andere bleiben. Druckteile ohne Fusion: lichtschranken_3mf.py.

BAURAUM_MM = 256.0            # Bambu Lab A1
EPS = 1e-6                    # cm
G = 9.81                      # m/s²
ALPHA_PC = 65e-6              # Wärmedehnung Polycarbonat, 1/K
DACHLEISTE_TEILE = 2          # Dachleisten je Seite (Rev. 26), dazwischen und an den Enden Ablauflücken
# Testbox für den Vortest (Rev. 40, 17.12.2026): True baut statt des Elektronikgehäuses
# eine Testbox für den Aufbau bis zur Steuerplatine (ESP32-S3-DEV-KIT auf einem Steckbrett,
# Kamera OV7670, Modem A7670E-HAT, Lesemodul ZC-134 an der Napfspule, Akkuplatte NP-F).
# Gleiche Füße, Klappe und Kamerahaube, Maße in TESTBOX_WERTE und den Parametern tb_*.
# False baut das Elektronikgehäuse für die Steuerplatine (Rev. 12 bis 39).
TESTBOX = True

# STEP-Export: True schreibt je Teil eine Datei (Dateiname = Teilname) und die
# ganze Falle nach EXPORT_ORDNER. Die REF_-Platzhalter bekommen keine eigene Datei.
STEP_EXPORT = False
EXPORT_ORDNER = os.path.expanduser('~/Desktop/FusionExport/' + SKRIPT_NAME)

# Gliederung im Browser: Gruppe -> Teile. Jedes Teil ist eine Komponente mit
# genau einem Körper. Einträge mit '_' am Ende sind Präfixe.
ELEKTRONIK_REF = ['REF_Akku_NPF', 'REF_Akkuplatte', 'REF_HAT_SIM7600', 'REF_Pi_Zero',
                  'REF_Steckbrett', 'REF_ESP32_DevKit', 'REF_HAT_A7670E', 'REF_ZC134',
                  'REF_LTE_FPC', 'REF_GNSS_Antenne', 'REF_Stecker_', 'REF_Mutter_', 'REF_Kopf_',
                  'REF_Lochraster', 'REF_ESP32_Board', 'REF_Wandler_5V', 'REF_Funkempfaenger',
                  'REF_LTE_Antenne', 'REF_Taster', 'REF_Kippschalter', 'REF_Kamera', 'REF_Kamera_Stecker',
                  'REF_IR_LED_links', 'REF_IR_LED_rechts', 'REF_Lesemodul',
                  'REF_Kabelkanal_']
GRUPPEN = [
    ('Geruest_Holz',       ['Boden', 'Stirnbrett', 'Heckbrett', 'Oberholm_', 'Dachleiste_']),
    ('Polycarbonat',       ['Dach', 'Seitenwand_', 'Tuer', 'Tuer_hinten']),
    ('Druckteile',         ['Fuehrung_', 'Magnethalter', 'Gehaeuse_', 'Deckel_', 'Klappe_',
                            'Fuss_', 'Kamerahaube', 'Wickelrahmen_', 'Abdeckung_LS_',
                            'Bohrlehre_']),
    ('Kaufteile',          ['Riegelstift', 'Steckbolzen_', 'Scharnierstift', 'Daempfer_',
                            'Schraube_Wickelrahmen_', 'Mutter_Wickelrahmen_']),
    ('Elektronik',         ELEKTRONIK_REF),
    ('Referenz',           ['REF_']),
]

# (Name, Ausdruck, Einheit, Kommentar). Kaufteilmaße sind Annahmen, bis das
# Teil gewählt und gemessen ist.
PARAMETER = [
    ('spiel_gleit', '0.2 mm', 'mm', 'Gleitpassung, diametral (Riegelstift im Magnethalter)'),
    # Innenraum (Vorgabe)
    ('innen_l', '750 mm', 'mm', 'Innenlänge, Stirnbrett bis Heckbrett'),
    ('innen_b', '356 mm', 'mm', 'Innenbreite zwischen den Seitenwänden (Rev. 23 bis 41 330 mm; seit Rev. 42 356: die Seitenwandnuten im Boden sind 17 bis 23 mm von der Außenkante gefräst, Foto des Entwicklers 18.12.2026: 16,8 bis 23,6)'),
    ('innen_h', '249 mm', 'mm', 'Innenhöhe, Boden bis Dach (seit Rev. 42 249 statt 250: Platten 18 statt 19 mm, die Unterseite der Oberholme bleibt auf 231 mm, Seitenwände und Wickelrahmen bleiben gleich)'),
    # Plattenmaterial
    ('span_d', '18 mm', 'mm', 'Holzplatten: Birke-Multiplex 18 mm (gekauft, Angabe des Entwicklers 18.12.2026; bis Rev. 41 Spanplatte 19 mm angenommen)'),
    ('pg_d',   '4 mm',  'mm', 'Polymerglas Seitenwände (Polycarbonat)'),
    ('dach_d', 'pg_d',  'mm', 'Dach (Polycarbonat)'),
    # Nuten für das Polycarbonat (in Plattenflächen, nie in Plattenkanten)
    ('nut_t',       '8 mm',   'mm', 'Nuttiefe'),
    ('nut_spiel',   '2 mm',   'mm', 'Nut breiter als die Platte (Nutbreite = Plattendicke + nut_spiel): je Seite 1 mm Spiel, die Seitenwand sitzt nicht fest (Rev. 24)'),
    ('nut_luft',    '1.5 mm', 'mm', 'Luft am Nutgrund je Seite, Wärmedehnung des Polycarbonats'),
    ('sw_band',     '1.5 mm', 'mm', 'Seitenwand: weiches Dichtband (Zellkautschuk) je Seite am Plattenrand, füllt das Spiel in der Nut, nur für den Bericht'),
    ('holm_b',      '62 mm',  'mm', 'Oberholm quer (Plattenstreifen, außen bündig), reicht 27 mm über die Seitenwandnut nach innen'),
    ('holm_h',      'span_d', 'mm', 'Oberholm hoch'),
    ('dach_einzug', '32 mm',  'mm', 'Dach endet so weit vor den Außenkanten (seit Rev. 23)'),
    # Dachleisten (Rev. 26): bilden mit dem Oberholm die Nut für die Längsseiten des Daches
    ('dl_ueber',    '15 mm',  'mm', 'Dachleiste: Lippe greift so weit über die Dachkante'),
    ('dl_h',        'span_d', 'mm', 'Dachleiste hoch (Plattenstärke)'),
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
    # Riegel und Hubmagnet
    ('stift_d',          '5 mm',   'mm', 'Riegelstift Ø (Stahl)'),
    ('sperr_spalt',      '2.5 mm', 'mm', 'Tür zu: Luft Türoberkante bis Riegelstift (Aushebelsicherung)'),
    ('stift_vor',        '2 mm',   'mm', 'Stiftspitze steht gespannt so weit vor der Tür'),
    ('riegel_hub',       '10 mm',  'mm', 'Hub des Magneten (Annahme, Kaufteil noch offen)'),
    ('riegel_zug',       '0 mm',   'mm', 'STELLUNG Riegel: 0 = ausgefahren (stromlos), riegel_hub = gezogen'),
    # Magnethalter (PETG) auf dem Dach, an die Rückseite des Stirnbretts geschraubt
    ('halter_d',         '6 mm',   'mm', 'Magnethalter: Wand am Stirnbrett'),
    ('halter_boden',     '3 mm',   'mm', 'Magnethalter: Boden unter dem Magneten'),
    ('halter_luft',      '1.5 mm', 'mm', 'Magnethalter schwebt so weit über dem ganz angehobenen Dach (Oberkante der Dachnut, Rev. 26; seit Rev. 42 1,5 statt 0,5 mm: das Dach liegt 1 mm tiefer, Riegel und Tür bleiben auf derselben Höhe)'),
    ('halter_rand',      '12 mm',  'mm', 'Magnethalter seitlich neben dem Magneten (dort die Schrauben)'),
    ('halter_oben',      '4 mm',   'mm', 'Wand am Stirnbrett reicht so weit über den Magneten'),
    ('halter_hinten',    '4 mm',   'mm', 'Boden reicht so weit hinter den Magneten'),
    ('mag_luft',         '2 mm',   'mm', 'Luft Magnet bis Halterwand'),
    # Hintere Tür: gleiche Tür und Führung wie vorn, Riegel per Hand
    ('steck_d',      '5 mm',  'mm', 'Steckbolzen Ø (Riegel der hinteren Tür, Stahl)'),
    ('steck_tief',   '8 mm',  'mm', 'Steckbolzen greift so tief ins Heckbrett (Sackloch)'),
    ('steck_kopf_d', '12 mm', 'mm', 'Kopf bzw. Ring des Steckbolzens'),
    ('steck_kopf_l', '4 mm',  'mm', 'Kopf außen vor der Führung'),
    ('schraube_loch',    '4.5 mm', 'mm', 'Durchgang Holzschraube 4 mm'),
    # Verschraubung (Spax; Seitenwände stecken in Nuten)
    ('spax_d',       '4 mm',   'mm', 'Spax Ø (Halbrund- oder Linsenkopf mit Unterlegscheibe)'),
    ('spax_l',       '25 mm',  'mm', 'Spax-Länge Führungsschienen'),
    ('spax_l_leiste', '30 mm', 'mm', 'Spax-Länge Dachleisten in die Oberholme (Senkkopf, Rev. 26; seit Rev. 42 30 statt 35 mm, Holz 18 mm)'),
    ('spax_l_boden', '50 mm',  'mm', 'Spax-Länge Boden von unten in Stirn- und Heckbrett (Senkkopf)'),
    ('vorbohr_kante', '2.5 mm', 'mm', 'Vorbohrung in der Plattenkante'),
    ('schraub_abst', '150 mm', 'mm', 'größter Schraubenabstand'),
    ('schraub_rand', '30 mm',  'mm', 'erste Schraube vom Ende des Trägers'),
    ('mag_l',            '30 mm',  'mm', 'Hubmagnet Länge in Stiftrichtung (Platzhalter)'),
    ('mag_b',            '20 mm',  'mm', 'Hubmagnet Breite (Platzhalter)'),
    ('mag_h',            '16 mm',  'mm', 'Hubmagnet Höhe (Platzhalter)'),
    # Chip-Leser: Napf nur als Referenz
    ('napf_d',        '120 mm', 'mm', 'Futternapf Ø (Kunststoff oder Keramik, kein Metall)'),
    ('napf_h',        '45 mm',  'mm', 'Futternapf Höhe'),
    ('napf_abst',     '70 mm',  'mm', 'Napfmitte vor dem Heckbrett (Annahme der Simulation)'),
    # Napfspule (Rev. 28): selbst gewickelte Rahmenspule außen um den Kasten, auf Höhe
    # des Nackens der fressenden Katze (sim/napfspule.py). Seit Rev. 29 im Wickelrahmen
    # (vier gedruckte Ecken, auf dem Wickelbrett gewickelt, mit Silikon vergossen), seit
    # Rev. 30 unten in einer Spulennut oben im Boden, oben in Spulennuten in den
    # Oberholmen, an den Seiten in der Vertiefung, dazwischen als Steg unter dem Dach
    ('ns_x',          '575 mm', 'mm', 'Napfspule: Mitte des Wickelkanals (x), Nacken der fressenden Katze, zwischen zwei Lochspalten'),
    ('ns_t',          '3 mm',   'mm', 'Napfspule: Wickelkanal breit (x)'),
    ('ns_w',          '3 mm',   'mm', 'Napfspule: Platz für die Wicklung am Kanalgrund, quer zur Kastenwand (23 Windungen CuL 0,4 mm: ca. 3,5 mm² Draht); seit Rev. 33 3 statt 2 mm, Spiel beim Wickeln'),
    ('holz_ueber',    '18 mm',  'mm', 'Holz steht so weit über die Seitenwände (Rev. 23 bis 41 31 mm; seit Rev. 42 18 mm, so liegen die gefrästen Nuten im Boden): Platz für die Abdeckungen der Lichtschranken und die Kabel'),
    ('boden_schraube_rand', '9 mm', 'mm', 'Bodenschrauben so weit von der Außenkante (Lage wie Rev. 23–26)'),
    ('bn_b',            '18 mm',   'mm', 'Spulennuten quer im Boden (von oben) und in den Oberholmen (von unten) breit, mittig um die Spule: seit Rev. 36 drei Gänge mit dem Fräser bn_fraeser (bis Rev. 35 6 mm, ein Gang), der Rahmen wird so viel stärker und steifer'),
    ('bn_fraeser',      '6 mm',    'mm', 'Fräser der Spulennuten (Oberfräse am Anschlag): bn_b ist ein Vielfaches davon, die Gänge liegen nebeneinander, jeder endet außen rund'),
    ('sr_grund',        '1.5 mm',  'mm', 'Wickelrahmen: Grund des Kanals zwischen Kasten und Wicklung'),
    ('sr_sil',          '1 mm',    'mm', 'Wickelrahmen: Silikon über der Wicklung bis zur Kanalkante'),
    ('sr_wand',         '1.2 mm',  'mm', 'Wickelrahmen: Auflage des Abdeckstreifens vor und hinter dem Kanal (bis Rev. 35 die ganze Kanalwand; seit Rev. 36 ist der Rahmen so stark wie die Spulennut)'),
    ('sr_spiel',        '0.3 mm',  'mm', 'Wickelrahmen in den Spulennuten: je Seite Luft in x (vorn und hinten)'),
    ('sr_rippe',        '9 mm',    'mm', 'Rippe an den Seitenschenkeln (Rev. 36): steht vor dem Kanal so weit über die Außenseite des Rahmens nach außen in die Vertiefung, steift den Rahmen in seiner Ebene aus und trägt seit Rev. 42 die Seitenschraube (bis Rev. 41 10 mm; seit Rev. 42 9, bleibt 1 mm im Holz)'),
    ('sr_rippe_fase',   '3 mm',    'mm', 'Rippe: äußere Ecken oben und unten so weit gefast (keine Spitze für die Hand, Oberholm frei)'),
    ('sr_luft',         '0.5 mm',  'mm', 'Wickelrahmen: Luft zu Holz und Polycarbonat und zum Grund der Spulennuten in den Oberholmen'),
    ('sr_breiter',      '0 mm',    'mm', 'Wickelrahmen so viel breiter (y), je Seite die Hälfte weiter außen in der Vertiefung (nur für Versuche, wickelrahmen_3mf.py --breiter; Rev. 41 23 mm gegenüber der Nut aus Rev. 40, seit Rev. 42 0: der Rahmen folgt der gefrästen Seitenwandnut)'),
    ('nut_tol',         '1 mm',    'mm', 'Seitenwandnut im Boden vom Foto gemessen (Rev. 42, ±0,5 mm): Rahmen und Füllstücke halten zusätzlich so viel Abstand zur Nut des Modells'),
    ('sr_radius',       '3 mm',    'mm', 'Wickelrahmen: Biegeradius der Wicklung an den Ecken (Kanalgrund gerundet)'),
    ('sr_steg_fase',    '1 mm',    'mm', 'Steg unter dem Dach: Unterkanten vorn und hinten gefast (liegen beim Druck auf dem Bett; bis Rev. 36 hinten R 1,5 an der Klebezunge)'),
    ('sr_ende_ab',      '6 mm',    'mm', 'Spulenenden verlassen den Kanal am rechten Schenkel so weit unter dem Oberholm'),
    ('sr_feder_b',      '0.6 mm',  'mm', 'Wickelrahmen: Feder oben auf dem Kanalgrund der vorderen Lage, breit (quer zum Schenkel, eine Druckbahn)'),
    ('sr_feder_h',      '0.4 mm',  'mm', 'Wickelrahmen: Feder hoch (zwei Schichten), greift in die Nut der hinteren Lage'),
    ('sr_feder_spiel',  '0.15 mm', 'mm', 'Wickelrahmen: Spiel der Feder in der Nut je Seite (wie die Flachdübel aus Rev. 31)'),
    ('sr_versatz',      '30 mm',   'mm', 'Wickelrahmen: Stöße der hinteren Lage an den Seiten so weit neben denen der vorderen (oben und unten seit Rev. 38 sr_versatz_ou)'),
    ('sr_versatz_ou',   '57 mm',   'mm', 'Wickelrahmen: Stöße der hinteren Lage oben und unten so weit neben denen der vorderen (Rev. 38, bis Rev. 37 sr_versatz): beide Stifte neben der Schraube liegen in der Überlappung; mehr passt nicht auf den A1 (längste hintere Ecke sr_hinten_l)'),
    ('sr_hinten_l',     '243 mm',  'mm', 'Wickelrahmen: längste hintere Ecke (unten rechts, oben links) so lang; die Stöße oben und unten liegen danach neben der Mitte (sr_ju, sr_jo), passt auf den A1 (Rev. 42, bis Rev. 41 über sr_breiter)'),
    ('sr_kl_spiel',     '0.2 mm',  'mm', 'Wickelrahmen: Klebespalt zwischen der Klebezunge der vorderen Lage und der hinteren Lage (Rev. 35), für 2K-Epoxid'),
    # Steckverbindungen (Rev. 37): Schwalbenschwanz an jedem Stoß, Steckstifte zwischen den Lagen
    ('sr_sw_l',         '6 mm',    'mm', 'Schwalbenschwanz an den Stößen (Rev. 37): so weit greift der Zapfen in die Nachbarecke'),
    ('sr_sw_b0',        '4 mm',    'mm', 'Schwalbenschwanz: Hals am Stoß breit'),
    ('sr_sw_b1',        '7 mm',    'mm', 'Schwalbenschwanz: Kopf breit (Flanken ca. 14°)'),
    ('sr_sw_spiel',     '0.15 mm', 'mm', 'Schwalbenschwanz: Spiel je Seite für 2K-Epoxid (Passprobe, docs/06)'),
    ('sr_stift_d',      '5 mm',    'mm', 'Steckstifte zwischen den Lagen (Rev. 37): Achtkant, über die Ecken gemessen; liegend gedruckt'),
    ('sr_stift_l',      '8 mm',    'mm', 'Steckstifte lang, je Lage die Hälfte'),
    ('sr_stift_spiel',  '0.15 mm', 'mm', 'Steckstifte: Loch je Seite größer als der Stift über die Ecken (Passprobe)'),
    ('sr_stift_luft',   '0.5 mm',  'mm', 'Steckstifte: Loch so viel tiefer als der halbe Stift (Platz für Epoxid)'),
    ('sr_stift_a',      '15 mm',   'mm', 'Steckstifte so weit neben den Stößen oben und unten'),
    ('sr_stift_e',      '150 mm',  'mm', 'äußere Steckstifte so weit von der Mitte (unten zwischen den Seitenwänden, oben unter den Oberholmen)'),
    # Verschraubung der Stöße oben und unten (Rev. 38): je eine Senkschraube aus Polyamid quer
    # durch beide Lagen, Kopf vorn versenkt, Mutter hinten in einer Tasche. Kein Metall
    ('sr_schicht',      '0.2 mm',  'mm', 'Schichthöhe beim Druck: Brückenschichten über der Mutterntasche, Stufen der Senkung (45°)'),
    ('sr_schr_d',       '3 mm',    'mm', 'Schraube M3: Senkschraube DIN 963 (ISO 2009) aus Polyamid, Nenn-Ø'),
    ('sr_schr_l',       '12 mm',   'mm', 'Schraube lang, mit Kopf (Senkschraube): M3 x 12 (Rev. 39, vorher 16); der Kopf sitzt so tief, dass die Spitze sr_schr_ueber über die Mutter ragt'),
    ('sr_schr_ueber',   '0.4 mm',  'mm', 'Schraubenspitze ragt so weit über die Mutter hinaus (Rev. 39)'),
    ('sr_schr_dz',      '0.5 mm',  'mm', 'Schrauben so weit neben der Höhe der Stifte, zum Kanal hin (Rev. 39): mehr Wand zur gefasten Unterkante des Stegs'),
    ('sr_schr_loch',    '3.5 mm',  'mm', 'Durchgangsloch der Schraube (Bohrer 3,5): in der vorderen Lage rund, in der hinteren quadratisch (Brückenschichten)'),
    ('sr_senk_d',       '6 mm',    'mm', 'Senkung 90° in der vorderen Lage, Ø oben (Kopf Ø 5,5 sitzt eine Schicht tiefer); gedruckt in Stufen von sr_schicht. Seit Rev. 39 davor eine Bohrung mit diesem Ø von der Vorderseite bis sr_senk_x'),
    ('sr_mu_sw',        '5.5 mm',  'mm', 'Mutter M3 DIN 934 aus Polyamid: Schlüsselweite'),
    ('sr_mu_m',         '2.4 mm',  'mm', 'Mutter hoch'),
    ('sr_mu_s',         '5.8 mm',  'mm', 'Tasche für die Mutter in der Rückseite der hinteren Lage: Schlüsselweite mit 0,15 mm Spiel je Seite'),
    ('sr_mu_t',         '4 mm',    'mm', 'Tasche tief (von der Rückseite): die Mutter liegt am Grund, die Schraubenspitze endet in der Tasche'),
    # Bohrlehre (Rev. 38): bohrt das Schraubenloch in schon gedruckte vordere Ecken (Rev. 37)
    ('sr_lehre_d',      '8 mm',    'mm', 'Bohrlehre: Platte dick, führt den Bohrer'),
    ('sr_lehre_h',      '7.2 mm',  'mm', 'Bohrlehre: Platte hoch (quer zum Schenkel), frei von der Feder auf dem Kanalgrund'),
    ('sr_lehre_rand',   '6 mm',    'mm', 'Bohrlehre: Platte so weit über die Mitte der Zapfen hinaus'),
    ('sr_lehre_zapfen', '4 mm',    'mm', 'Bohrlehre: Zapfen Ø sr_stift_d so lang, stecken in den Löchern der Steckstifte'),
    ('sr_abd_d',        '1.2 mm',  'mm', 'Abdeckstreifen der Seitenschenkel dick (Rev. 34), liegt außen auf dem Kanal'),
    ('sr_abd_rippe',    '0.5 mm',  'mm', 'Abdeckstreifen: Rippe greift so tief in den Kanal und richtet ihn aus'),
    ('sr_abd_spiel',    '0.3 mm',  'mm', 'Abdeckstreifen: Rippe je Seite so viel schmaler als der Kanal'),
    ('sr_abd_luft',     '1.5 mm',  'mm', 'Abdeckstreifen: Enden so weit über dem Boden bzw. unter dem Oberholm'),
    ('sr_abd_ende',     '3 mm',    'mm', 'Abdeckstreifen auf der Seite der Spulenenden: endet so weit unter ihnen'),
    # Schrauben an den Seiten (Rev. 42, Wunsch des Entwicklers 18.12.2026: alle vier Seiten
    # verschraubt): quer durch beide Rippen über dem Abdeckstreifen, dazwischen ein Klotz
    ('sr_klotz_l',      '12 mm',   'mm', 'Klotz zwischen den Rippen an der Seitenschraube: lang (z)'),
    ('sr_klotz_luft',   '0.2 mm',  'mm', 'Klotz: so viel Luft über dem Abdeckstreifen (Silikon)'),
    ('sr_klotz_wand',   '1.2 mm',  'mm', 'Klotz: Wand unter dem Schraubenloch, zum Abdeckstreifen (legt mit sr_rippe die Lage der Seitenschraube fest, Bohrung Ø sr_senk_d bleibt 1,6 mm in der Rippe)'),
    ('sr_klotz_spiel',  '0.1 mm',  'mm', 'Klotz: je Seite so viel schmaler als der Schlitz zwischen den Rippen (x)'),
    # Lichtschranken A (Eingang) und B (Napf), Sender und Empfänger außen
    ('ls_abst',   '100 mm', 'mm', 'Lichtschranke B vor dem Heckbrett'),
    ('ls_a_x',    '175 mm', 'mm', 'Lichtschranke A hinter dem Stirnbrett, startet die Videoaufnahme (docs/10)'),
    ('ls_z',      '100 mm', 'mm', 'Lichtschranken A und B über Boden'),
    ('ls_loch',   '9 mm',   'mm', 'Bohrung für die M8-Fassung (Zuschnitt-Shop bohrt nur ganze mm)'),
    ('ls_rohr_d', '5 mm',   'mm', 'Lichtkanal Ø im Röhrchen (Abdeckung der Lichtschranke, ab Rev. 15)'),
    ('ls_rohr_l', '17 mm',  'mm', 'Röhrchen Länge: Lichtkanal und Bauteil, das Bauteil sitzt am äußeren Ende (bis Rev. 41 30 mm; seit Rev. 42 17, die Wand liegt 13 mm weiter außen, die Abdeckungen stehen weiter nur 6 mm über das Holz)'),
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
    ('geh_l',           '90 mm',   'mm', 'Elektronikgehäuse längs (x): liegt am Stirnbrett an, endet vor der zweiten Lochspalte im Dach'),
    ('geh_b',           '250 mm',  'mm', 'Elektronikgehäuse quer (y), passt auf den A1'),
    ('geh_h',           '130 mm',  'mm', 'Elektronikgehäuse hoch, ohne Deckel'),
    ('geh_luft',        '55 mm',   'mm', 'Gehäuseboden über dem Dach: Luft über den Lüftungslöchern, darunter Magnethalter und Kamerahaube'),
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
    ('fuss_x0',         '20 mm',   'mm', 'Füße vorn (x), hinter der vorderen Lücke der Dachleisten (Rev. 26)'),
    ('fuss_steg',       '10 mm',   'mm', 'Fuß: Boden unter dem Schraubenkopf (Spax durch Fuß und Dachleiste in den Oberholm)'),
    ('fuss_senk',       '10 mm',   'mm', 'Fuß: Senkung für Schraubenkopf und Bit'),
    ('fuss_unter',      '25 mm',   'mm', 'Fuß: Arm reicht so weit unter das Gehäuse (Rev. 23: die Oberholme liegen neben dem Gehäuse)'),
    ('fuss_arm',        '15 mm',   'mm', 'Fuß: Arm unter dem Gehäuse hoch, schwebt über den Dachlöchern'),
    ('spax_l_fuss',     '40 mm',   'mm', 'Spax-Länge Fuß durch die Dachleiste in den Oberholm (ersetzt dort deren Schraube; seit Rev. 42 40 statt 45 mm, Holz 18 mm)'),
    ('stirn_schraube_z', '25 mm',  'mm', 'Schrauben Gehäuse ins Stirnbrett: so weit unter der Gehäuseoberkante'),
    ('spax_l_stirn',    '16 mm',   'mm', 'Spax-Länge Gehäuse ins Stirnbrett: Die Spitze bleibt vor der Vorderseite, dort läuft die Tür'),
    # Klappe des Akkufachs: Scharnier vorn, geöffnet lehnt sie am Stirnbrett. Griff hinten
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
    # Kamerahaube unter dem Gehäuse (Rev. 18, damals für die Arducam B0423; seit Rev. 40
    # Kameramodul OV7670 bzw. OV7725 ohne FIFO mit Stiftleiste 2 x 9, docs/15; IR-LEDs
    # 940 nm). Kameramaße sind Platzhalter, bis das Modul gemessen ist.
    ('kam_x0',          '1 mm',    'mm', 'Kamerahaube vorn (x), hinter dem Stirnbrett'),
    ('kam_x1',          '72 mm',   'mm', 'Kamerahaube hinten (x); die Dachlöcher unter ihr entfallen'),
    ('kam_y1',          '-26 mm',  'mm', 'Kamerahaube zur Mitte hin (y), neben dem Magnethalter'),
    ('kam_fach',        '42 mm',   'mm', 'Kamerafach quer: Platine und Luft (bis Rev. 39 Spalt für das Flachbandkabel der B0423)'),
    ('ir_fach',         '10 mm',   'mm', 'IR-Fach quer, je eins links und rechts der Kamera'),
    ('kam_wand',        '2 mm',    'mm', 'Wände der Kamerahaube, bis aufs Dach: keine Spiegelung der IR-LEDs'),
    ('kam_deckel',      '8 mm',    'mm', 'Kopfplatte der Kamerahaube (Gewindeeinsätze M3)'),
    ('kam_dicht',       '2 mm',    'mm', 'Spalt Kamerahaube–Dach für Moosgummi gegen Streulicht'),
    ('kam_neigung',     '45 deg',  'deg', 'Kamera und IR-Strahler nach hinten geneigt (0 = senkrecht nach unten); Lage beim Skriptlauf fest'),
    ('kam_ox',          '41 mm',   'mm', 'Mitte der Objektivfront (x): weiter vorn sieht die Kamera weiter nach hinten'),
    ('kam_luft',        '1 mm',    'mm', 'tiefste Stelle von Kamera und IR-Strahlern über dem Dach'),
    ('kam_pl',          '35 mm',   'mm', 'Kamera: Platine in der Neigungsebene, Stiftleiste an der oberen Kante (OV7670 ohne FIFO, ca. 35 x 34; Platzhalter, messen)'),
    ('kam_pb',          '35 mm',   'mm', 'Kamera: Platine quer (Platzhalter, messen)'),
    ('kam_pd',          '3 mm',    'mm', 'Kamera: Platine mit Bauteilen (Platzhalter)'),
    ('kam_ob',          '14 mm',   'mm', 'Kamera: Objektivhalter M12, Kantenlänge (Platzhalter)'),
    ('kam_oh',          '25 mm',   'mm', 'Kamera: Gesamthöhe Platine und Objektiv (NoIR M12 1,7–1,8 mm; Platzhalter)'),
    ('kam_stift_ein',   '7 mm',    'mm', 'Kamera: Stiftleiste 2 x 9 beginnt so weit innerhalb der Platinenkante (Rev. 40, angenommen: Stifte in der Platinenebene)'),
    ('kam_stift_t',     '24 mm',   'mm', 'Kamera: Dupont-Stecker mit Kabelbogen ragen so weit über die Platinenkante (Rev. 40)'),
    ('kam_stift_b',     '24 mm',   'mm', 'Kamera: Stecker der Stiftleiste quer (9 x 2,54 mm und Gehäuse)'),
    ('kam_stift_h',     '9 mm',    'mm', 'Kamera: Raum der Stecker senkrecht zur Platine, von der Vorderseite der Platine bis zur Halteplatte'),
    ('kam_halter_abst', '3 mm',    'mm', 'Halteplatte hinter der Platine (M2-Abstandshülsen)'),
    ('kam_halter_d',    '3 mm',    'mm', 'Halteplatte dick'),
    ('kam_rippe',       '2 mm',    'mm', 'Rippe hinter der Halteplatte der Kamera, in der Mitte (Rev. 40, Druck ohne Stützen)'),
    ('ir_l',            '14 mm',   'mm', 'IR-Strahler: Platine mit zwei 5-mm-LEDs in der Neigungsebene (Platzhalter)'),
    ('ir_b',            '8 mm',    'mm', 'IR-Strahler: Platine quer (Platzhalter)'),
    ('ir_d',            '10.5 mm', 'mm', 'IR-Strahler: Platine mit LEDs hoch, TSAL6400 8,7 mm (Platzhalter)'),
    # Lesemodul im Elektronikfach (Rev. 23), Typ und Maße noch offen
    ('mod_l',           '36 mm',   'mm', 'Lesemodul lang (Platzhalter, Typ unbekannt; WL-134 35 x 36)'),
    ('mod_b',           '36 mm',   'mm', 'Lesemodul breit (Platzhalter)'),
    ('mod_h',           '12 mm',   'mm', 'Lesemodul hoch (Platzhalter)'),
    ('mod_bolzen',      '18 mm',   'mm', 'Lesemodul liegt auf Abstandsbolzen so weit über dem Gehäuseboden, über den Muttern der Kabelverschraubungen'),
    ('mod_y',           '4 mm',    'mm', 'Lesemodul Mitte (y), neben der Trennwand (Lage wie Rev. 23–26)'),
    # Türschranke T und Kabelkanäle
    ('ls_t_x',          '25 mm',   'mm', 'Türschranke T hinter dem Stirnbrett (docs/10: 3–5 cm hinter der geschlossenen Tür)'),
    ('ls_t_z',          '80 mm',   'mm', 'Türschranke T über Boden (docs/10: 5–10 cm)'),
    ('kanal_b',         '15 mm',   'mm', 'Kabelkanal hoch (selbstklebend, außen an den Oberholmen; bestellt 15 x 15 mm, 16.12.2026; höchstens ca. 17, der Oberholm ist 19 hoch)'),
    ('kanal_t',         '15 mm',   'mm', 'Kabelkanal tief (bestellt 15 x 15 mm, 16.12.2026; bis dahin Platzhalter 12)'),
    # Abdeckungen der Lichtschranken: Luft zur Seitenwand und Klemmung mit Moosgummi
    ('sh_spalt',        '1.5 mm',  'mm', 'Abdeckung Lichtschranke: Luft zur Seitenwand, mehr als ihr Spiel in der Nut (Rev. 24)'),
    ('sh_klemm',        '1 mm',    'mm', 'Abdeckung Lichtschranke: Luft an den Strebenenden für Moosgummi'),
    ('lsh_b',           '24 mm',   'mm', 'Abdeckung Lichtschranke: Gehäuse um das Röhrchen, breit und hoch'),
    ('lsh_hinten',      '4 mm',    'mm', 'Abdeckung Lichtschranke: Raum hinter dem Bauteil für Beinchen und Kabel'),
    ('lsh_wand',        '3 mm',    'mm', 'Abdeckung Lichtschranke: Rückwand (seit Rev. 43 mit Öffnung über Fassung und Beinchenraum)'),
    ('lsh_spiel',       '0.4 mm',  'mm', 'Abdeckung Lichtschranke: Bauteil in der Fassung (Montagespiel)'),
    ('lsh_strebe_b',    '10 mm',   'mm', 'Abdeckung Lichtschranke: Strebe breit'),
    ('lsh_kabel',       '4 mm',    'mm', 'Abdeckung Lichtschranke: Kabelnut breit und tief'),
    # Testbox für den Vortest (Rev. 40, TESTBOX): sitzt statt des Elektronikgehäuses auf
    # dessen Füßen, bis die Steuerplatine da ist. Kaufteilmaße: gemessen, wo es dabei steht,
    # sonst Händlerangaben oder Platzhalter (messen, bevor gedruckt wird)
    ('tb_platte_l',     '92 mm',   'mm', 'Testbox: Akkuplatte NP-F lang (gemessen 27.11.2026), liegt längs (x) an der Trennwand'),
    ('tb_platte_h',     '52 mm',   'mm', 'Testbox: Akkuplatte breit, steht hochkant (gemessen 27.11.2026)'),
    ('tb_platte_d',     '23 mm',   'mm', 'Testbox: Akkuplatte dick ohne Akku (gemessen 27.11.2026)'),
    ('tb_stapel',       '71 mm',   'mm', 'Testbox: Akkuplatte mit NP-F750 dick (gemessen 27.11.2026)'),
    ('tb_platte_z',     '12 mm',   'mm', 'Testbox: Akkuplatte steht so weit über dem Boden auf zwei Stützen an den Enden'),
    ('tb_stuetze',      '8 mm',    'mm', 'Testbox: Stützen unter der Akkuplatte, längs'),
    ('tb_m6_loch',      '6.6 mm',  'mm', 'Testbox: Durchgang M6 in der Trennwand, Akkuplatte mit M6 x 10 und Scheibe'),
    ('tb_usb',          '50 mm',   'mm', 'Testbox: Platz für gerade USB-Stecker mit Kabelbogen an beiden Enden der Akkuplatte (Platzhalter)'),
    ('tb_8v',           '35 mm',   'mm', 'Testbox: Platz für den Stecker 8 V oben auf der Akkuplatte, besser gewinkelt (Platzhalter)'),
    ('tb_durchlass_l',  '28 mm',   'mm', 'Testbox: Kabeldurchlässe vorn und hinten in der Trennwand, lang (x)'),
    ('tb_durchlass_h',  '72 mm',   'mm', 'Testbox: Kabeldurchlässe in der Trennwand, hoch, ab 8 mm über dem Boden'),
    ('tb_steck_l',      '165.5 mm', 'mm', 'Testbox: Steckbrett 830 Kontakte lang (Händler ca. 165 x 55 x 10, messen)'),
    ('tb_steck_b',      '55 mm',   'mm', 'Testbox: Steckbrett breit'),
    ('tb_steck_h',      '9.5 mm',  'mm', 'Testbox: Steckbrett hoch'),
    ('tb_steck_y0',     '-40 mm',  'mm', 'Testbox: Steckbrett rechte Kante (y), längs (x) mittig'),
    ('tb_schiene',      '5 mm',    'mm', 'Testbox: Steckbrett liegt auf zwei Schienen so hoch, darunter Schraubenköpfe und IR-Leitung'),
    ('tb_schiene_b',    '3 mm',    'mm', 'Testbox: Schienen unter dem Steckbrett breit'),
    ('tb_esp_l',        '63.3 mm', 'mm', 'Testbox: Waveshare ESP32-S3-DEV-KIT-N8R8 lang (Händlerangabe 63,3 x 25,4)'),
    ('tb_esp_b',        '25.4 mm', 'mm', 'Testbox: ESP32-S3-DEV-KIT breit'),
    ('tb_esp_h',        '8 mm',    'mm', 'Testbox: ESP32-S3-DEV-KIT über dem Steckbrett, mit Leisten und Bauteilen (Platzhalter)'),
    ('tb_esp_x0',       '22 mm',   'mm', 'Testbox: ESP32-S3-DEV-KIT vorn (x), USB-C hinten'),
    ('tb_hat_l',        '65 mm',   'mm', 'Testbox: A7670E Cat-1/GNSS HAT lang (Größe Pi Zero, Händlerangabe)'),
    ('tb_hat_b',        '30.5 mm', 'mm', 'Testbox: A7670E-HAT breit (Händlerangabe)'),
    ('tb_hat_h',        '8 mm',    'mm', 'Testbox: A7670E-HAT Bauteile über der Platine (Platzhalter)'),
    ('tb_hat_leiste',   '8.5 mm',  'mm', 'Testbox: A7670E-HAT 40-polige Buchsenleiste unter der Platine (Platzhalter)'),
    ('tb_hat_bolzen',   '14 mm',   'mm', 'Testbox: Säulen unter dem HAT, die Buchsenleiste bleibt über den Schraubenköpfen im Boden'),
    ('tb_hat_loch',     '2.2 mm',  'mm', 'Testbox: Bohrung der Säulen für Schrauben M2,5 (Lochbild Pi Zero 58 x 23)'),
    ('tb_hat_x0',       '120 mm',  'mm', 'Testbox: A7670E-HAT vorn (x), USB-C zeigt nach vorn'),
    ('tb_hat_y0',       '-120 mm', 'mm', 'Testbox: A7670E-HAT rechte Kante (y)'),
    ('tb_zc',           '33 mm',   'mm', 'Testbox: Lesemodul ZC-134 (Bauart WL-134) lang und breit (gemessen 24.11.2026)'),
    ('tb_zc_h',         '12 mm',   'mm', 'Testbox: ZC-134 hoch mit Bauteilen (gemessen 24.11.2026)'),
    ('tb_zc_x0',        '42 mm',   'mm', 'Testbox: ZC-134 vorn (x), nah an der Verschraubung der Napfspule'),
    ('tb_zc_y0',        '-109 mm', 'mm', 'Testbox: ZC-134 rechte Kante (y)'),
    ('tb_zc_auflage',   '2 mm',    'mm', 'Testbox: ZC-134 liegt auf vier Eckauflagen so hoch, Lötstellen darunter frei'),
    ('tb_zc_rand',      '6 mm',    'mm', 'Testbox: Rahmen um das ZC-134 hoch, Wand 1,6 mm, 0,3 mm Luft je Seite'),
    ('tb_mutter',       '20 mm',   'mm', 'Testbox: Gegenmutter der Kabelverschraubung M12 über Eck (Platzhalter)'),
    ('tb_mutter_d',     '6 mm',    'mm', 'Testbox: Gegenmutter dick (Platzhalter)'),
    ('tb_gnss',         '25 mm',   'mm', 'Testbox: GNSS-Antenne (liegt dem HAT bei) Kantenlänge, mit Klebepad unter dem Deckel (Platzhalter)'),
    ('tb_gnss_h',       '8 mm',    'mm', 'Testbox: GNSS-Antenne hoch (Platzhalter)'),
]

# Mit TESTBOX gelten für das Gehäuse diese Werte statt der Werte oben (Ausdruck,
# Kommentar). Alles andere (Füße, Klappe, Kamerahaube, Bohrlehre) leitet sich davon ab.
TESTBOX_WERTE = {
    'geh_l':    ('200 mm', 'Testbox längs (x): Akkuplatte 92 mm längs mit geraden USB-Steckern an beiden Enden, ganzes Steckbrett (Rev. 40)'),
    'geh_h':    ('105 mm', 'Testbox hoch ohne Deckel: Akkuplatte auf Stützen, darüber der Stecker 8 V (Rev. 40)'),
    'geh_wand': ('2.4 mm', 'Wand- und Bodenstärke der Testbox, 6 Linien zu 0,4 mm (Rev. 40)'),
    'trenn_d':  ('5 mm',   'Trennwand der Testbox, trägt Deckel und Klappe je zur Hälfte (Rev. 40)'),
    'geh_luft': ('58 mm',  'Boden der Testbox über dem Dach (Rev. 42 58 statt 55 mm: unter ihrer Rückseite liegt das Feld der breiteren Napfspule sonst knapp über 5 %)'),
}
if TESTBOX:
    PARAMETER = [(e[0],) + TESTBOX_WERTE[e[0]][:1] + (e[2], TESTBOX_WERTE[e[0]][1]) if e[0] in TESTBOX_WERTE
                 else e for e in PARAMETER]

# Abgeleitete Größen – nicht direkt ändern, sie folgen den Parametern oben.
ABGELEITET = [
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
    ('halter_z0',        'dach_nut_z1 + halter_luft',       'Unterseite Magnethalter (z), über dem ganz angehobenen Dach; gleiche Lage wie Rev. 25, die Tür bleibt gleich hoch'),
    ('stift_z',          'halter_z0 + halter_boden + mag_h / 2', 'Riegelachse (z), über dem Dach'),
    ('loch_h',           'stift_z - tuer_offen_unten',      'Riegelloch über der Türunterkante'),
    ('anschlag_z',       'schlitz_unten + daempf_d',        'Türunterkante bei geschlossener Tür, auf dem unbelasteten Dämpfer (z)'),
    ('tuer_h',           'stift_z - stift_d / 2 - sperr_spalt - anschlag_z',
                         'Türhöhe: zu (auf dem Anschlag) liegt die Oberkante sperr_spalt unter dem Stift'),
    ('portal_h',         'tuer_offen_unten + tuer_h + portal_reserve', 'Oberkante Stirnbrett und Führung (z)'),
    ('pg_aussen',        'innen_b / 2 + pg_d',              'Außenseite Seitenwand (y)'),
    ('nut_y0',           'innen_b / 2 - nut_spiel / 2',     'Nut für die Seitenwand, innen (y)'),
    ('nut_y1',           'pg_aussen + nut_spiel / 2',       'Nut für die Seitenwand, außen (y)'),
    ('aussen_y',         'pg_aussen + holz_ueber',          'Außenseite Boden, Stirnbrett, Heckbrett, Oberholme (y)'),
    ('boden_schraube_y', 'aussen_y - boden_schraube_rand',  'Bodenschrauben (y), außen neben der Seitenwandnut'),
    ('holm_y0',          'aussen_y - holm_b',               'Innenkante Oberholm (y)'),
    ('holm_z0',          'innen_h - holm_h',                'Unterseite Oberholm (z)'),
    ('sw_rand',          'nut_t - nut_luft',                'so tief steckt das Polycarbonat in der Nut'),
    ('sw_z1',            'holm_z0 + sw_rand',               'Oberkante Seitenwand (z), in der Nut des Oberholms'),
    ('dach_y',           'aussen_y - dach_einzug',          'halbe Dachbreite (y)'),
    ('dach_x1',          'innen_l + sw_rand',               'Hinterkante Dach (x), in der Nut des Heckbretts'),
    ('dl_y0',            'dach_y - dl_ueber',               'Dachleiste innen (|y|), ihre Lippe liegt über dem Dach'),
    ('dl_z1',            'innen_h + dl_h',                  'Oberseite Dachleisten (z)'),
    ('dl_falz_y',        'dach_y + nut_luft',               'Falz in der Dachleiste bis hier (|y|): Luft am Grund wie in den Nuten'),
    ('dl_schraube_y',    '(nut_y1 + aussen_y) / 2',         'Schrauben der Dachleisten (|y|): mitten zwischen der Seitenwandnut unten im Oberholm und der Außenkante (bis Rev. 41 mitten neben dem Falz; die Nut liegt seit Rev. 42 darunter)'),
    ('dl_l',             '(innen_l - {} * dl_luecke) / {}'.format(DACHLEISTE_TEILE + 1, DACHLEISTE_TEILE),
                         'Länge einer Dachleiste (x)'),
    ('schlitz_y',        'tuer_b / 2 + tuer_seitenluft',    'Schlitzgrund in der Führungsschiene (y)'),
    ('fuehr_y0',         'tuer_b / 2 - fuehr_ueberlapp',    'Innenkante Führungsschiene (y)'),
    ('schraube_y',       '151 mm',                          'Schrauben der Führungsschienen (y): die lange trifft den Oberholm zwischen Innenkante und Seitenwandnut (bis Rev. 41 auf dessen Mitte, (holm_y0 + nut_y0) / 2 = 151; seit Rev. 42 fest, damit die Führungen gleich bleiben)'),
    ('fuehr_y1',         'schraube_y + fuehr_rand',         'Außenkante Führungsschiene (y)'),
    ('mag_x0',           'halter_d + mag_luft',             'Magnet vorn (x), hinter dem Stirnbrett'),
    ('halter_x1',        'mag_x0 + mag_l + halter_hinten',  'Hinterkante Magnethalter (x)'),
    ('halter_y',         'mag_b / 2 + halter_rand',         'halbe Breite Magnethalter (y)'),
    ('halter_schraube_y', 'mag_b / 2 + halter_rand / 2',    'Schrauben Magnethalter ins Stirnbrett (y)'),
    ('stift_spitze',     'tuer_x0 - stift_vor + riegel_zug', 'Stiftspitze (x), folgt riegel_zug'),
    ('stift_hinten',     'mag_x0 + mag_l / 2 + riegel_zug', 'Stiftende im Magneten (x), folgt riegel_zug'),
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
    ('geh_x1',      'geh_l',                        'Rückseite Elektronikgehäuse (x), vorn liegt es am Stirnbrett'),
    ('geh_y',       'geh_b / 2',                    'halbe Breite Elektronikgehäuse (y)'),
    ('geh_z0',      'dach_oben + geh_luft',         'Unterseite Elektronikgehäuse (z)'),
    ('geh_z1',      'geh_z0 + geh_h',               'Oberkante Elektronikgehäuse ohne Deckel (z)'),
    ('geh_boden_z', 'geh_z0 + geh_wand',            'Boden innen im Elektronikgehäuse (z)'),
    ('elek_y1',     'trenn_y - trenn_d / 2',        'Elektronikfach innen links (y), an der Trennwand'),
    ('akku_y0',     'trenn_y + trenn_d / 2',        'Akkufach innen rechts (y), an der Trennwand'),
    ('fuss_x1',     'geh_x1 - fuss_x0',             'Füße hinten (x)'),
    ('fuss_y0',     'dl_y0 + 1 mm',                 'Fuß innen (|y|): steht auf der Dachleiste (Rev. 26)'),
    ('fuss_y1',     'aussen_y - 1 mm',              'Fuß außen (|y|), vor der Außenkante'),
    ('fuss_ya',     'geh_y - fuss_unter',           'Arm des Fußes innen (|y|), unter dem Gehäuse'),
    ('fuss_ey',     'geh_y - fuss_unter / 2',       'Gewindeeinsätze M4 in den Armen der Füße (|y|), unter dem Gehäuseboden'),
    ('sch_x',       'sch_d / 2',                    'Scharnierachse der Klappe (x), über der Vorderwand'),
    ('sch_z',       'geh_z1 + deckel_d - sch_d / 2', 'Scharnierachse der Klappe (z): Gelenkaugen oben bündig mit der Klappe, die Klappe liegt beim Druck mit der Oberseite auf dem Bett (Rev. 40, bis Rev. 39 mitten in der Klappe)'),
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
    # Napfspule im Wickelrahmen (Rev. 30). Der Kanal ist nach außen offen: an den Seiten
    # nach außen, unten nach unten, oben nach oben. Unten liegt der Rahmen auf dem Grund
    # der Spulennut oben im Boden, oben steckt er in den Spulennuten in der Unterseite der
    # Oberholme. Beide Nuten gehen unter bzw. über den Seitenwandnuten durch, so tief,
    # dass der Rahmen 2 * sr_luft (unten) bzw. sr_luft (oben) vom Grund der
    # Seitenwandnut wegbleibt: Die Seitenwände lassen sich durch ihn hindurchschieben.
    ('sr_d',        'sr_grund + ns_w + sr_sil',     'Wickelrahmen: Stärke quer zur Kastenwand'),
    ('bn_x0',       'ns_x - bn_b / 2',              'Spulennuten vorn (x), mittig um die Spule'),
    ('bn_x1',       'ns_x + bn_b / 2',              'Spulennuten hinten (x)'),
    ('sr_x0',       'bn_x0 + sr_spiel',             'Wickelrahmen vorn (x), alle Schenkel, sr_spiel hinter der Vorderkante der Spulennut'),
    ('sr_x1',       'bn_x1 - sr_spiel',             'Wickelrahmen hinten (x), alle Schenkel und der Steg (seit Rev. 36, bis Rev. 35 in den Nuten 5,4 mm stark, am Steg und an den Seiten 12 mm)'),
    ('sr_wx0',      'ns_x - ns_t / 2 - sr_wand',    'Abdeckstreifen vorn (x): auf der Kanalwand vor dem Kanal'),
    ('sr_wx1',      'ns_x + ns_t / 2 + sr_wand',    'Abdeckstreifen hinten (x): auf der Kanalwand hinter dem Kanal'),
    ('sr_rx1',      'sr_wx0 - sr_abd_spiel',        'Rippe der vorderen Lage hinten (x): vor dem Abdeckstreifen, sr_abd_spiel Luft'),
    ('sr_rx2',      'sr_wx1 + sr_abd_spiel',        'Rippe der hinteren Lage vorn (x, Rev. 37): hinter dem Abdeckstreifen, sr_abd_spiel Luft'),
    ('sr_kx0',      'ns_x - ns_t / 2',              'Wickelkanal vorn (x)'),
    ('sr_kx1',      'ns_x + ns_t / 2',              'Wickelkanal hinten (x), zugleich Trennfläche der beiden Lagen des Rahmens'),
    ('bn_t',        'nut_t + sr_d + 2 * sr_luft',   'Spulennuten tief (Boden von oben, Oberholme von unten): unter bzw. über der Seitenwandnut Platz für den Rahmen'),
    ('sr_iy',       'nut_y1 + sr_luft + nut_tol + sr_breiter / 2', 'Wickelrahmen innen an den Seiten (|y|): in der Vertiefung, neben der Seitenwandnut (seit Rev. 42 nut_tol weiter außen, sr_breiter / 2 für Versuche)'),
    ('sr_y',        'sr_iy + sr_d',                 'Wickelrahmen außen (|y|)'),
    ('sr_ry',       'sr_y + sr_rippe',              'Rippe an den Seitenschenkeln außen (|y|), in der Vertiefung (Rev. 36)'),
    ('bn_y',        'sr_y + sr_luft',               'Spulennuten in voller Breite bis hier (|y|), dahinter das runde Ende (Fräser)'),
    ('sr_fy',       'nut_y0 - sr_luft - nut_tol',   'Füllstücke in der Bodennut und unter den Oberholmen bis hier (|y|), vor der Seitenwandnut (seit Rev. 42 nut_tol mehr Abstand)'),
    ('sr_hy',       'holm_y0 - sr_luft',            'Steg unter dem Dach bis hier (|y|), vor den Oberholmen'),
    ('sr_z0',       '-bn_t',                        'Unterkante Wickelrahmen (z): liegt auf dem Grund der Spulennut im Boden'),
    ('sr_ui',       'sr_z0 + sr_d',                 'Wickelrahmen unten, Innenseite (z): unter dem Grund der Seitenwandnut'),
    ('sr_oi',       'holm_z0 + nut_t + sr_luft',    'Wickelrahmen oben, Innenseite (z): über dem Grund der Seitenwandnut im Oberholm'),
    ('sr_z1',       'sr_oi + sr_d',                 'Oberkante Wickelrahmen in den Oberholmen (z), sr_luft unter dem Nutgrund'),
    ('sr_z2',       'innen_h',                      'Oberkante Steg (z): so hoch wie die Oberholme, darauf Dichtband unter dem Dach'),
    ('sr_fz0',      '-sr_luft',                     'Füllstück in der Bodennut oben (z), knapp unter der Bodenoberseite'),
    ('sr_fz1',      'holm_z0 + sr_luft',            'Füllstück unter dem Oberholm unten (z), knapp über seiner Unterseite'),
    ('sr_zm',       '(sr_z0 + sr_z1) / 2',          'Stoß der Rahmenecken an den Seiten (z)'),
    ('sr_sz0',      'sr_fz1',                       'Unterkante des Stegs zwischen den Oberholmen (z): seit Rev. 37 so tief wie die Füllstücke unter den Oberholmen (bis Rev. 36 sr_oi)'),
    ('nw_yi',       'sr_iy + sr_grund',             'Wicklung innen (|y|)'),
    ('nw_ya',       'nw_yi + ns_w',                 'Wicklung außen (|y|)'),
    ('nw_oi',       'sr_oi + sr_grund',             'Wicklung oben, Unterseite (z)'),
    ('nw_oa',       'nw_oi + ns_w',                 'Wicklung oben, Oberseite (z)'),
    ('nw_ui',       'sr_ui - sr_grund',             'Wicklung unten, Oberseite (z)'),
    ('nw_ua',       'nw_ui - ns_w',                 'Wicklung unten, Unterseite (z)'),
    ('sr_stift_zu', '(nw_ui + sr_fz0) / 2',         'Steckstifte unten (z): Mitte der Fläche, an der die Lagen über dem Kanalgrund aneinanderliegen'),
    ('sr_stift_zo', '(sr_sz0 + nw_oi) / 2',         'Steckstifte oben (z): Mitte der Fläche unter dem Kanalgrund'),
    ('sr_stift_dl', 'sr_stift_d + 2 * sr_stift_spiel', 'Loch für die Steckstifte, Ø'),
    ('sr_schr_y',   '2 * sr_stift_a',               'Schrauben oben und unten (|y|, Rev. 38): mittig zwischen den beiden Stiften neben dem Stoß der vorderen Lage, unten links (+), oben rechts (-)'),
    ('sr_ju',       'sr_hinten_l - sr_versatz_ou - sr_ry', 'Stoß der vorderen Lage unten (y): rechts der Mitte (Rev. 41 11,5 mm, seit Rev. 42 aus sr_hinten_l, bis Rev. 40 in der Mitte), damit die lange hintere Ecke unten rechts sr_hinten_l lang bleibt und auf den A1 passt (Stifte, Schraube und hinterer Stoß folgen)'),
    ('sr_jo',       '-sr_ju',                       'Stoß der vorderen Lage oben (y): ebenso links der Mitte (lange hintere Ecke oben links)'),
    ('sr_schr_sy',  'sr_y + sr_abd_d + sr_klotz_luft + sr_klotz_wand + sr_schr_loch / 2', 'Schrauben an den Seiten (|y|, Rev. 42): in den Rippen über dem Abdeckstreifen und dem Klotz'),
    ('sr_klotz_y0', 'sr_y + sr_abd_d + sr_klotz_luft', 'Klotz an der Seitenschraube unten (|y|): über dem Abdeckstreifen'),
    ('sr_mu_x0',    'sr_x1 - sr_mu_t',              'Grund der Mutterntasche (x), dort liegt die Mutter an'),
    ('sr_kopf_x',   'sr_mu_x0 + sr_mu_m + sr_schr_ueber - sr_schr_l', 'Oberseite des Schraubenkopfs (x, Rev. 39): Spitze sr_schr_ueber über der Mutter; M3 x 16 eine Schicht unter der Vorderseite, M3 x 12 4,2 mm'),
    ('sr_senk_x',   'sr_kopf_x - sr_schicht',       'Beginn der Senkung (x, Ø sr_senk_d), davor die Bohrung Ø sr_senk_d ab der Vorderseite (Rev. 39)'),
    ('sr_ende_z',   'holm_z0 - sr_ende_ab',         'Spulenenden (z): verlassen den Kanal am rechten Schenkel, unter dem Oberholm'),
    ('sr_nut_b',    'sr_feder_b + 2 * sr_feder_spiel', 'Nut in der Vorderseite der hinteren Lage breit, endet bündig am Kanalgrund'),
    ('sr_nut_t',    'sr_feder_h + 0.2 mm',          'Nut in der hinteren Lage tief: 0,2 mm Luft über der Feder für Epoxid'),
    ('sr_abd_z0',   'sr_abd_luft',                  'Abdeckstreifen unten (z), über dem Boden'),
    ('sr_abd_z1',   'holm_z0 - sr_abd_luft',        'Abdeckstreifen oben (z), unter dem Oberholm'),
    ('sr_abd_ze',   'sr_ende_z - sr_abd_ende',      'Abdeckstreifen oben auf der Seite der Spulenenden (z), unter ihrer Austrittsstelle'),
    ('sr_kz0',      'sr_luft',                      'Klebezunge an den Seitenschenkeln unten (z), über dem Boden (Rev. 35)'),
    ('sr_kz1',      'holm_z0 - sr_luft',            'Klebezunge an den Seitenschenkeln oben (z), unter dem Oberholm (Rev. 35)'),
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
# Schraubdome des Deckels (Mitten), je 0,5 mm in die Wände eingebunden
DOM_X = ('geh_wand + dom_a / 2 - 0.5 mm', 'geh_x1 - geh_wand - dom_a / 2 + 0.5 mm')
DOM_Y = ('-geh_y + geh_wand + dom_a / 2 - 0.5 mm', 'elek_y1 - dom_a / 2 + 0.5 mm')
# Kabelverschraubungen M12 im Boden des Elektronikfachs (Name, x, y)
GEH_BODEN_LOECHER = [('Verschraubung_Magnet', '25 mm', '0 mm'),
                     ('Verschraubung_links', '60 mm', 'elek_y1 - 9 mm'),
                     ('Druckausgleich', '75 mm', '10 mm')]
# Kabelverschraubung M12 in der rechten Stirnseite (x, z)
GEH_SEITE_LOCH = ('55 mm', 'geh_boden_z + 16 mm')
# Kabelverschraubung M12 für die Zuleitung der Napfspule, auch rechts (Rev. 28)
GEH_SPULE_LOCH = ('25 mm', 'geh_boden_z + 16 mm')
# Schrauben von innen ins Stirnbrett (y), Höhe geh_z1 - stirn_schraube_z
STIRN_SCHRAUBEN_Y = ('-100 mm', '20 mm')
# Gewindeeinsätze M4 in den Füßen (x), quer bei ±fuss_ey
FUSS_EINSATZ_X = ('fuss_x0 + 10 mm', 'fuss_x1 - 13 mm')
# Gewindeeinsätze M3 in der Kopfplatte der Kamerahaube (x, y)
KAM_EINSATZ = (('kam_x0 + 6 mm', 'ir_y_r'), ('kam_x1 - 6 mm', 'ir_y_l'))
# Testbox (Rev. 40): weitere Schraubdome des Deckels, an der rechten Wand und an der
# Trennwand (deren Mitte trägt den Kopf der M6 der Akkuplatte)
TB_DOM_EXTRA = (('geh_x1 / 2', DOM_Y[0]), ('60 mm', DOM_Y[1]), ('geh_x1 - 60 mm', DOM_Y[1]))
# Testbox: Kabelverschraubungen M12 im Boden des Elektronikfachs (Name, x, y), neben dem
# Steckbrett an der Trennwand. Rechts bleiben Napfspule und rechte Kabel wie im Gehäuse
TB_BODEN_LOECHER = [('Verschraubung_links', '30 mm', '(tb_steck_y0 + tb_steck_b + elek_y1) / 2'),
                    ('Druckausgleich', 'geh_x1 - 40 mm', '(tb_steck_y0 + tb_steck_b + elek_y1) / 2')]
# Testbox: Kabeldurchlässe in der Trennwand (x vorn), je tb_durchlass_l lang
TB_DURCHLASS_X = ('12 mm', 'geh_x1 - 12 mm - tb_durchlass_l')
# Testbox: Mitte der Akkuplatte (z) und Steckbrett vorn (x)
TB_PLATTE_Z = 'geh_boden_z + tb_platte_z + tb_platte_h / 2'
TB_STECK_X0 = '(geh_x1 - tb_steck_l) / 2'
# Testbox: Säulen des HAT relativ zu seiner Ecke (Lochbild Pi Zero 58 x 23)
TB_HAT_LOECHER = (('3.5 mm', '3.5 mm'), ('61.5 mm', '3.5 mm'), ('3.5 mm', '26.5 mm'), ('61.5 mm', '26.5 mm'))
# Bildfeld der Kamera (Rev. 40): OV7670 (1/6 Zoll, 640 x 480 Pixel à 3,6 µm, also
# 2,30 x 1,73 mm) mit NoIR-Objektiv M12 1,8 mm, die lange Bildseite längs der Falle
# angenommen: 2 atan(1,15 / 1,8) = 65°, quer 2 atan(0,865 / 1,8) = 51°. Gerechnet, nicht
# gemessen; hängt am Objektiv. Bis Rev. 39 Arducam B0423 (80° x 45°).
KAMERA_BILDFELD = 65          # Grad in der Neigungsebene (längs der Falle)
KAMERA_QUER = 51              # Grad quer zur Falle

NEU = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
DAZU = adsk.fusion.FeatureOperations.JoinFeatureOperation
WEG = adsk.fusion.FeatureOperations.CutFeatureOperation

# Material je Körper. Dichten und Suchnamen stehen in MATERIALIEN (Standardblock).
# Holz (seit Rev. 42 Birke-Multiplex) und Polycarbonat entstehen wie PLA/PETG als Kopie von ABS mit eigener Dichte.
MATERIAL_GRUPPEN = [
    ('Birke-Multiplex', ['Boden', 'Stirnbrett', 'Heckbrett',
                      'Oberholm_links', 'Oberholm_rechts'] + alle_dachleisten()),
    ('Polycarbonat', ['Dach', 'Seitenwand_links', 'Seitenwand_rechts', 'Tuer', 'Tuer_hinten']),
    ('PETG',         ['Magnethalter', 'REF_LS_A_links', 'REF_LS_A_rechts',
                      'REF_LS_B_links', 'REF_LS_B_rechts', 'REF_LS_T_links', 'REF_LS_T_rechts']),
    ('Steel',        ['Riegelstift', 'REF_Hubmagnet', 'Steckbolzen_links', 'Steckbolzen_rechts',
                      'Scharnierstift']),
    ('ABS Plastic',  ['REF_Napf']),
    ('Copper',       ['REF_Napfspule']),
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
                    ('Wickelrahmen_', 'PETG'), ('Abdeckung_LS_', 'PETG'),
                    ('Bohrlehre_Wickelrahmen', 'PETG'),         # mit der hinteren Lage gedruckt
                    ('Schraube_Wickelrahmen_', 'ABS Plastic'),  # Polyamid, nur als Platzhalter-Material
                    ('Mutter_Wickelrahmen_', 'ABS Plastic'),
                    ('REF_', 'ABS Plastic'),
                    ('Daempfer_', 'ABS Plastic')]     # Moosgummi, nur als Platzhalter-Material
# Holzoptik für die Holzplatten: erste Bibliotheks-Appearance, deren Name
# einen dieser Begriffe enthält. Nichts gefunden = Optik bleibt, kein Fehler.
# Seit Rev. 42 Birke-Multiplex zuerst (bis Rev. 41 Spanplatte).
HOLZ_OPTIK = ['Birch', 'Birke', 'Plywood', 'Sperrholz', 'Maple', 'Ahorn', 'Particle', 'Chipboard',
              'OSB', 'Pine', 'Oak', 'Wood', 'Eiche', 'Kiefer', 'Holz']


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
    'Birke-Multiplex': (0.70, []),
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


# --- Teile des Modells (je Teil eine Komponente, siehe GRUPPEN) ---------------

def geruest_bauen(b):
    """Holzgerüst (seit Rev. 42 Birke-Multiplex) mit eingenutetem Polycarbonat.
    Boden, Stirnbrett, Heckbrett und Oberholme stehen holz_ueber über die
    Seitenwände (Rev. 23 für die Nut der Eingangsspule, seit Rev. 28 Platz für
    die Abdeckungen der Lichtschranken und Kabel). Die Seitenwände stecken ringsum in Nuten:
    unten im Boden, vorn im Stirnbrett, hinten im Heckbrett, oben im Oberholm.
    Das Dach (um dach_einzug eingerückt) steckt ebenso ringsum in Nuten: vorn
    und hinten im Stirn- und Heckbrett, an den Längsseiten zwischen Oberholm
    und Dachleiste (Falz in ihrer Unterseite, Rev. 26). Es schwebt mittig,
    oben und unten mit Dichtband, ohne Schrauben. Die Dachleisten sind je
    Seite geteilt, an den Lücken läuft Regenwasser ab. Stirn- und Heckbrett sind gleich: Öffnung
    unten, oben führen sie die angehobene Tür. Alle Nuten liegen in
    Plattenflächen, keine in einer Plattenkante."""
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
    # Spulennuten (Rev. 30): oben quer im Boden und von unten quer in den Oberholmen, darin
    # der Wickelrahmen der Napfspule. Sie gehen unter bzw. über den Seitenwandnuten durch
    # und enden außen rund (Fräser am Anschlag, gestoppt). In den Oberholmen sind sie zur
    # Innenkante offen. Seit Rev. 36 bn_b breit aus mehreren Gängen mit dem Fräser
    # bn_fraeser nebeneinander, jeder Gang endet rund (bn_gaenge()).
    b.quader('Spulennut_Boden', 'bn_x0', 'bn_x1', '-bn_y', 'bn_y', '-bn_t', '1 mm', WEG, 'Boden')
    for k, x in enumerate(bn_gaenge(b)):
        for seite, y in (('links', 'bn_y'), ('rechts', '-bn_y')):
            b.zylinder('Spulennut_Boden_Ende_{}_{}'.format(seite, k + 1), x, y, 'bn_fraeser', '-bn_t', '1 mm',
                       WEG, 'Boden')
    for seite, y0, y1 in seiten('holm_y0 - 1 mm', 'bn_y'):
        holm = 'Oberholm_' + seite
        b.quader('Spulennut_' + holm, 'bn_x0', 'bn_x1', y0, y1, 'holm_z0 - 1 mm', 'holm_z0 + bn_t', WEG, holm)
        for k, x in enumerate(bn_gaenge(b)):
            b.zylinder('Spulennut_{}_Ende_{}'.format(holm, k + 1), x, 'bn_y' if seite == 'links' else '-bn_y',
                       'bn_fraeser', 'holm_z0 - 1 mm', 'holm_z0 + bn_t', WEG, holm)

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
    der Bolzen über der geschlossenen Tür (verriegelt, wie vorn der
    Riegelstift), bei steck_offen_z unter der angehobenen Tür (hält sie offen,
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


def riegel_bauen(b):
    """Magnethalter auf dem Dach hinter dem Stirnbrett, Bohrung durch das
    Stirnbrett, Hubmagnet (Platzhalter) und Riegelstift in der Stellung
    `riegel_zug`. Nach vorn ragt nur die Stiftspitze vor die Tür."""
    b.zylinder_achse('Stirnbrett_Riegelbohrung', 'x', {'y': '0 mm', 'z': 'stift_z'},
                     'stift_d + 0.5 mm', '-span_d - 1 mm', '1 mm', WEG, 'Stirnbrett')
    b.quader('Magnethalter', '0 mm', 'halter_d', '-halter_y', 'halter_y',
             'halter_z0', 'stift_z + mag_h / 2 + halter_oben', NEU, 'Magnethalter')
    b.quader('Magnethalter_Boden', 'halter_d', 'halter_x1', '-halter_y', 'halter_y',
             'halter_z0', 'halter_z0 + halter_boden', DAZU, 'Magnethalter')
    b.zylinder_achse('Magnethalter_Stiftfuehrung', 'x', {'y': '0 mm', 'z': 'stift_z'},
                     'stift_d + spiel_gleit', '-1 mm', 'halter_d + 1 mm', WEG, 'Magnethalter')
    # Schrauben von hinten durch die Halterwand ins Stirnbrett, neben dem Magneten
    for seite, y in (('links', 'halter_schraube_y'), ('rechts', '-halter_schraube_y')):
        b.zylinder_achse('Schraube_Magnethalter_' + seite, 'x', {'y': y, 'z': 'stift_z'},
                         'schraube_loch', '-1 mm', 'halter_d + 1 mm', WEG, 'Magnethalter')
    b.quader('REF_Hubmagnet', 'mag_x0', 'mag_x0 + mag_l', '-mag_b / 2', 'mag_b / 2',
             'stift_z - mag_h / 2', 'stift_z + mag_h / 2', NEU, 'REF_Hubmagnet')
    b.zylinder_achse('Riegelstift', 'x', {'y': '0 mm', 'z': 'stift_z'}, 'stift_d',
                     'stift_spitze', 'stift_hinten', NEU, 'Riegelstift')


def lueft_raster(b):
    """Lage der Lüftungslöcher in cm: (Spalten x, Dachreihen y)."""
    s = b.wert('lueft_raster')
    xs = raster(s, b.wert('innen_l') - s, s)
    ym = b.wert('lueft_y')
    ys = raster(-ym, ym, b.wert('lueft_raster_quer')) if ym > 0 else []
    return xs, ys


def unter_kamerahaube(b, x, y):
    """Liegt das Dachloch bei (x, y) in cm unter der Kamerahaube oder näher als
    1 mm an ihr?"""
    r = b.wert('lueft_d / 2 + 1 mm')
    return (x + r > b.wert('kam_x0') and x - r < b.wert('kam_x1') and
            y + r > b.wert('kam_y0') and y - r < b.wert('kam_y1'))


def dach_ausnahmen(b):
    """Dachlöcher des Rasters, die entfallen (x, y in cm): die unter der
    Kamerahaube. Dort wären sie zugedeckt (Rev. 18)."""
    xs, ys = lueft_raster(b)
    return [(x, y) for y in ys for x in xs if unter_kamerahaube(b, x, y)]


def dachloecher(b):
    """Lüftungslöcher im Dach (x, y in cm): das Raster ohne die Löcher unter der
    Kamerahaube. Eine Quelle für Modell, Bericht und Zuschnitt."""
    xs, ys = lueft_raster(b)
    return [(x, y) for y in ys for x in xs if not unter_kamerahaube(b, x, y)]


def lueftung_bauen(b):
    """Lüftungslöcher nur im Polycarbonat: zwei Reihen in jeder Seitenwand
    (unten und knapp unter den Oberholmen) und ein Feld im Dach zwischen den
    Oberholmen, ohne die Löcher unter der Kamerahaube. Gibt (Löcher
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
    s['fuehrung_holm_z'] = holm
    s['fuehrung_abschnitte'] = []
    for k in range(n):
        z0, z1 = w(grenzen[k]), w(grenzen[k + 1])
        zs = [z for z in verteilt(z0 + r, z1 - r, abst)
              if not (nut0 <= z <= nut1) and abs(z - holm) >= 1.5]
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
    # Seitenwandnut (Lage seit Rev. 23), Loch im Boden und Vorbohrung mittig in der
    # Kante. Hinten an der gleichen Stelle.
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


# Napfspule (Rev. 29/30): Wickelrahmen aus vier Ecken (Name, Seite +1 links / -1
# rechts, oben/unten). Stöße oben und unten in der Mitte, an den Seiten bei sr_zm.
SR_ECKEN = [('oben_links', 1, 'oben'), ('oben_rechts', -1, 'oben'),
            ('unten_links', 1, 'unten'), ('unten_rechts', -1, 'unten')]
# Zwei Lagen (Rev. 32), geteilt an der Rückseite des Kanals (sr_kx1): vorn Kanalgrund,
# vordere Kanalwand und Füllstücke mit einer Feder auf dem Kanalgrund, hinten die
# hintere Kanalwand mit dem Steg und der Nut für die Feder. Beim Druck liegt die vordere
# mit der Vorderseite, die hintere (seit Rev. 37) mit der Rückseite auf dem Bett, nichts
# hängt über. Die Stöße der hinteren Lage
# liegen sr_versatz daneben (Windrad): oben nach rechts, unten nach links, links
# höher, rechts tiefer. Jede hintere Ecke überbrückt einen Stoß der vorderen, die
# Feder läuft unter den Stößen der hinteren durch.
SR_LAGEN = ('vorn', 'hinten')
SR_BOGEN = 8                  # Feder und Nut um die Ecke: Bogen aus so vielen Strecken
# Spulenenden: Sie verlassen den Kanal am Schenkel dieser Seite (-1 = rechts, dort
# liegt das Elektronikfach) bei sr_ende_z nach außen, unter dem Oberholm durch
NS_ENDEN_SEITE = -1
# Wicklung (Startwerte aus sim/napfspule.py, mit dem LCR-Meter auf ca. 570 µH abgleichen)
NS_WINDUNGEN = 23
NS_DRAHT_MM = 0.4             # Kupferlackdraht, blank
NS_DRAHT_LACK_MM = 0.44       # mit Lack (Grad 1)


def bn_gaenge(b):
    """Mitten der Fräsgänge einer Spulennut (x) als Ausdrücke, vorn zuerst
    (Rev. 36): so viele Gänge mit dem Fräser bn_fraeser, dass sie bn_b füllen,
    gleichmäßig verteilt, der erste an der Vorderkante, der letzte an der
    Hinterkante. Bis Rev. 35 ein Gang mit 6 mm in der Mitte (ns_x)."""
    n = int(math.ceil(b.wert('bn_b') / b.wert('bn_fraeser') - 1e-6))
    if n <= 1:
        return ['ns_x']
    return ['bn_x0 + bn_fraeser / 2 + {} * (bn_b - bn_fraeser) / {}'.format(k, n - 1) for k in range(n)]


def sr_stoss(vz, lage, hinten):
    """Stöße einer Rahmenecke als Ausdrücke: (y des Stoßes oben bzw. unten, z
    des Stoßes an der Seite). Vordere Lage in der Mitte bzw. bei sr_zm,
    hintere daneben (Rev. 32): an den Seiten um sr_versatz, oben und unten
    seit Rev. 38 um sr_versatz_ou (bis Rev. 37 auch sr_versatz). Oben und unten
    liegt der Stoß der vorderen Lage bei sr_jo bzw. sr_ju (um sr_breiter / 2
    neben der Mitte, 17.12.2026; seit Rev. 41 11,5 mm, bis Rev. 40 in der Mitte)."""
    if not hinten:
        return 'sr_jo' if lage == 'oben' else 'sr_ju', 'sr_zm'
    return ('sr_jo - sr_versatz_ou' if lage == 'oben' else 'sr_ju + sr_versatz_ou',
            'sr_zm + sr_versatz' if vz > 0 else 'sr_zm - sr_versatz')


def sr_bis(vz, stoss, grenze):
    """y vom Stoß bis |y| = grenze auf der Seite vz (+1 links, -1 rechts) als
    (y0, y1), klein vor groß."""
    return (stoss, grenze) if vz > 0 else ('-({})'.format(grenze), stoss)


def sr_bereich(vz, lage, hinten=False):
    """y- und z-Bereich einer Rahmenecke der vorderen bzw. hinteren Lage als
    Ausdrücke, klein vor groß. Die oberen Ecken reichen am Steg bis sr_z2."""
    jy, jz = sr_stoss(vz, lage, hinten)
    z = (jz, 'sr_z2') if lage == 'oben' else ('sr_z0', jz)
    return sr_bis(vz, jy, 'sr_y'), z


def sr_abd_oben(vz):
    """Oberkante des Abdeckstreifens auf der Seite vz (Rev. 34): auf der Seite
    der Spulenenden unter ihrer Austrittsstelle, sonst unter dem Oberholm."""
    return 'sr_abd_ze' if vz == NS_ENDEN_SEITE else 'sr_abd_z1'


def sr_quer(vz, innen, aussen):
    """|y| von `innen` bis `aussen` auf der Seite vz (+1 links, -1 rechts) als
    (y0, y1), klein vor groß."""
    if vz > 0:
        return innen, aussen
    return '-({})'.format(aussen), '-({})'.format(innen)


def sr_feder(b, vz, lage, hinten):
    """Feder auf der vorderen Lage (hinten=False) bzw. Nut in der hinteren
    (hinten=True) einer Rahmenecke (Rev. 32): zwei gerade Stücke vom Stoß der
    Lage bis zum Beginn der Rundung, als (y0, y1, z0, z1) in Ausdrücken, und
    das Stück um die Ecke als Vieleck (Punkte y, z in cm). Die Nut endet bündig
    am Kanalgrund, die Feder sitzt mit sr_feder_spiel mittig darin."""
    w = b.wert
    # Abstand vom Kanalgrund nach innen: außen, innen
    a, i = ('0 mm', 'sr_nut_b') if hinten else ('sr_feder_spiel', 'sr_feder_spiel + sr_feder_b')
    jy, jz = sr_stoss(vz, lage, hinten)
    oben = lage == 'oben'
    seite = sr_quer(vz, 'nw_yi - ({})'.format(i), 'nw_yi - ({})'.format(a))
    seite += (jz, 'nw_oi - sr_radius') if oben else ('nw_ui + sr_radius', jz)
    quer = sr_bis(vz, jy, 'nw_yi - sr_radius')
    quer += (('nw_oi - ({})'.format(i), 'nw_oi - ({})'.format(a)) if oben else
             ('nw_ui + ({})'.format(a), 'nw_ui + ({})'.format(i)))
    sz = 1 if oben else -1
    cy, cz = vz * w('nw_yi - sr_radius'), w('nw_oi - sr_radius' if oben else 'nw_ui + sr_radius')
    ra, ri = w('sr_radius - ({})'.format(a)), w('sr_radius - ({})'.format(i))
    winkel = [math.pi / 2 * k / SR_BOGEN for k in range(SR_BOGEN + 1)]
    bogen = ([{'y': cy + vz * ra * math.cos(t), 'z': cz + sz * ra * math.sin(t)} for t in winkel] +
             [{'y': cy + vz * ri * math.cos(t), 'z': cz + sz * ri * math.sin(t)} for t in reversed(winkel)])
    return [seite, quer], bogen


def sr_baender(lage_x, art):
    """Querschnitt einer Lage des Wickelrahmens an einem Stoß (Rev. 37) als
    Bänder (u0, u1, x0, x1) in Ausdrücken: quer zum Schenkel von u0 bis u1 ist
    die Lage von x0 bis x1 voll. u ist |y| an den Seiten ('seite'), sonst z
    ('unten', 'oben'). Der Kanal liegt zwischen den Bändern bzw. hinter ihnen,
    dort ist nichts."""
    if lage_x == 'vorn':
        return {'seite': [('sr_iy', 'nw_yi', 'sr_x0', 'sr_x1'), ('nw_yi', 'sr_y', 'sr_x0', 'sr_kx0'),
                          ('sr_y', 'sr_ry', 'sr_x0', 'sr_rx1')],
                'unten': [('sr_z0', 'nw_ui', 'sr_x0', 'sr_kx0'), ('nw_ui', 'sr_fz0', 'sr_x0', 'sr_kx1')],
                'oben': [('sr_sz0', 'nw_oi', 'sr_x0', 'sr_kx1'), ('nw_oi', 'sr_z2', 'sr_x0', 'sr_kx0')]}[art]
    return {'seite': [('nw_yi + sr_kl_spiel', 'sr_y', 'sr_kx1', 'sr_x1'), ('sr_y', 'sr_ry', 'sr_rx2', 'sr_x1')],
            'unten': [('sr_z0', 'sr_fz0', 'sr_kx1', 'sr_x1')],
            'oben': [('sr_sz0', 'sr_z2', 'sr_kx1', 'sr_x1')]}[art]


def sr_schwalben():
    """Die acht Stöße mit Schwalbenschwanz (Rev. 37): (Lage, Art, vz, Ecke mit
    dem Zapfen, Ecke mit der Aufnahme, Lage des Stoßes als Ausdruck). Oben und
    unten trägt die linke Ecke den Zapfen, er zeigt nach rechts (vz = 1, -y);
    nur am oberen Stoß der hinteren Lage seit Rev. 38 die rechte, er zeigt nach
    links (vz = -1, +y): Sonst wäre die linke Ecke dort sr_sw_l länger und
    passte nicht mehr auf den A1. An den Seiten trägt die obere Ecke den
    Zapfen, er zeigt nach unten (-z), vz ist dort die Seite."""
    out = []
    for lage_x in SR_LAGEN:
        hinten = lage_x == 'hinten'
        for lage in ('unten', 'oben'):
            stoss = sr_stoss(1, lage, hinten)[0]
            if hinten and lage == 'oben':
                out.append((lage_x, lage, -1, lage + '_rechts', lage + '_links', stoss))
            else:
                out.append((lage_x, lage, 1, lage + '_links', lage + '_rechts', stoss))
        for seite, vz in (('links', 1), ('rechts', -1)):
            out.append((lage_x, 'seite', vz, 'oben_' + seite, 'unten_' + seite, sr_stoss(vz, 'oben', hinten)[1]))
    return out


def sr_schwalbe_form(b, art, vz, stoss, baender, aufnahme):
    """Umriss eines Schwalbenschwanzes in der Rahmenebene (Punkte y, z in cm).
    Zapfen (aufnahme=False): Hals sr_sw_b0 am Stoß, Kopf sr_sw_b1 nach sr_sw_l,
    beginnt 0,5 mm in der eigenen Ecke. Aufnahme: um sr_sw_spiel größer, beginnt
    1 mm vor dem Stoß (dort ist die Nachbarecke nicht). Mitte quer zum Schenkel
    in der Mitte der Bänder. Oben und unten zeigt der Zapfen nach -vz * y."""
    w = b.wert
    l, b0, b1 = w('sr_sw_l'), w('sr_sw_b0'), w('sr_sw_b1')
    uc = (w(baender[0][0]) + w(baender[-1][1])) / 2
    steig = (b1 - b0) / 2 / l

    def hw(t):
        return b0 / 2 + steig * t

    if aufnahme:
        s = w('sr_sw_spiel')
        so = s * math.sqrt(1 + steig ** 2)          # Flanken um s versetzt
        t0, t1 = -0.1, l + s
        tu = [(t0, uc - hw(t0) - so), (t1, uc - hw(t1) - so), (t1, uc + hw(t1) + so), (t0, uc + hw(t0) + so)]
    else:
        t0 = -0.05
        tu = [(t0, uc - hw(t0)), (l, uc - hw(l)), (l, uc + hw(l)), (t0, uc + hw(t0))]
    j = w(stoss)
    if art == 'seite':
        return [{'y': vz * u, 'z': j - t} for t, u in tu], tu
    return [{'y': j - vz * t, 'z': u} for t, u in tu], tu


def sr_schwalbe_wand(b):
    """Dünnste Wand neben einer Schwalbenschwanz-Aufnahme (mm): quer zum
    Schenkel vom Rand der Aufnahme am Kopf bis zum Rand der Lage."""
    w = b.wert
    wand = []
    for lage_x, art, vz, mit, ohne, stoss in sr_schwalben():
        baender = sr_baender(lage_x, art)
        _, tu = sr_schwalbe_form(b, art, vz, stoss, baender, True)
        u = [p[1] for p in tu]
        wand += [min(u) - w(baender[0][0]), w(baender[-1][1]) - max(u)]
    return 10 * min(wand)


def sr_abschneiden(tu, u0, u1):
    """Vieleck (t, u) auf u0 <= u <= u1 beschneiden (Sutherland-Hodgman)."""
    def schnitt(poly, innen, grenze):
        out = []
        for k in range(len(poly)):
            p, q = poly[k - 1], poly[k]
            pi, qi = innen(p), innen(q)
            if qi:
                if not pi:
                    out.append(grenze(p, q))
                out.append(q)
            elif pi:
                out.append(grenze(p, q))
        return out

    def auf(u):
        return lambda p, q: (p[0] + (q[0] - p[0]) * (u - p[1]) / (q[1] - p[1]), u)

    poly = schnitt(tu, lambda p: p[1] >= u0 - 1e-9, auf(u0))
    poly = schnitt(poly, lambda p: p[1] <= u1 + 1e-9, auf(u1)) if poly else []
    # Doppelte Punkte weg (Fusion bricht bei Linien der Länge 0 ab)
    out = []
    for p in poly:
        if not out or abs(p[0] - out[-1][0]) + abs(p[1] - out[-1][1]) > 1e-6:
            out.append(p)
    if len(out) > 1 and abs(out[0][0] - out[-1][0]) + abs(out[0][1] - out[-1][1]) <= 1e-6:
        out.pop()
    return out


def sr_stifte(b):
    """Steckstifte zwischen den Lagen (Rev. 37): (Name, y, z als Ausdrücke,
    vordere Ecke, hintere Ecke). Je einer sr_stift_a links und rechts neben
    dem Stoß der vorderen Lage, ein dritter auf der Seite der Schraube, sodass
    sie mittig zwischen zwei Stiften sitzt (Rev. 38, die Lagen sind seit Rev. 37
    gleich, bis dahin hieß das sr_versatz + sr_stift_a), dazu je einer außen
    an den Ecken. Seit Rev. 38 liegen die beiden Stifte neben der Schraube in
    der Überlappung: Die hintere Ecke über dem vorderen Stoß sitzt mit drei
    Stiften und der Schraube fest. Unten zwischen den Seitenwänden, oben unter
    dem Steg bzw. den Oberholmen."""
    w = b.wert
    out = []
    for lage, z, ys in (('unten', 'sr_stift_zu', ['-sr_stift_e', 'sr_ju - sr_stift_a', 'sr_ju + sr_stift_a',
                                                   'sr_ju + sr_schr_y + sr_stift_a', 'sr_stift_e']),
                        ('oben', 'sr_stift_zo', ['-sr_stift_e', 'sr_jo - (sr_schr_y + sr_stift_a)', 'sr_jo - sr_stift_a',
                                                 'sr_jo + sr_stift_a', 'sr_stift_e'])):
        jv, jh = w(sr_stoss(1, lage, False)[0]), w(sr_stoss(1, lage, True)[0])
        for k, y in enumerate(ys):
            wy = w(y)
            out.append(('Wickelrahmen_Stift_{}_{}'.format(lage, k + 1), y, z,
                        'Wickelrahmen_vorn_{}_{}'.format(lage, 'links' if wy > jv else 'rechts'),
                        'Wickelrahmen_hinten_{}_{}'.format(lage, 'links' if wy > jh else 'rechts')))
    return out


def sr_schrauben(b):
    """Schrauben an den Stößen (Rev. 38): (Lage, y, z als Ausdrücke, vordere
    Ecke, hintere Ecke). Oben und unten mittig zwischen den beiden Stiften
    neben dem Stoß der vorderen Lage, in der Überlappung mit der hinteren
    Ecke, die ihn überbrückt, seit Rev. 39 sr_schr_dz neben der Höhe der
    Stifte zum Kanal hin (unten tiefer, oben höher). Seit Rev. 42 auch an den
    Seiten ('links', 'rechts'): durch beide Rippen über dem Abdeckstreifen
    (|y| = sr_schr_sy), mittig zwischen dem Stoß der vorderen und dem der
    hinteren Lage; im Schlitz zwischen den Rippen sitzt ein Klotz
    (sr_klotz()). Die Reihenfolge bleibt: unten zuerst (Bohrlehre)."""
    w = b.wert
    out = []
    for lage, y, z in (('unten', 'sr_ju + sr_schr_y', 'sr_stift_zu - sr_schr_dz'),
                       ('oben', 'sr_jo - sr_schr_y', 'sr_stift_zo + sr_schr_dz')):
        wy = w(y)
        jv, jh = w(sr_stoss(1, lage, False)[0]), w(sr_stoss(1, lage, True)[0])
        out.append((lage, y, z, 'Wickelrahmen_vorn_{}_{}'.format(lage, 'links' if wy > jv else 'rechts'),
                    'Wickelrahmen_hinten_{}_{}'.format(lage, 'links' if wy > jh else 'rechts')))
    for seite, vz in (('links', 1), ('rechts', -1)):
        y = 'sr_schr_sy' if vz > 0 else '-sr_schr_sy'
        z = 'sr_zm {} sr_versatz / 2'.format('+' if vz > 0 else '-')
        wz = w(z)
        jv, jh = w(sr_stoss(vz, 'unten', False)[1]), w(sr_stoss(vz, 'unten', True)[1])
        out.append((seite, y, z, 'Wickelrahmen_vorn_{}_{}'.format('oben' if wz > jv else 'unten', seite),
                    'Wickelrahmen_hinten_{}_{}'.format('oben' if wz > jh else 'unten', seite)))
    return out


def sr_seitlich(lage):
    """True für die Schrauben an den Seitenschenkeln (Rev. 42)."""
    return lage in ('links', 'rechts')


def sr_klotz(b, lage, y, z):
    """Klotz im Schlitz zwischen den Rippen unter einer Seitenschraube
    (Rev. 42) als (x0, x1, y0, y1, z0, z1) in Ausdrücken: von Rippe zu Rippe
    (je Seite sr_klotz_spiel Luft), quer von sr_klotz_y0 (sr_klotz_luft über
    dem Abdeckstreifen) bis zur Außenkante der Rippen, sr_klotz_l lang."""
    vz = 1 if lage == 'links' else -1
    y0, y1 = sr_quer(vz, 'sr_klotz_y0', 'sr_ry')
    return ('sr_rx1 + sr_klotz_spiel', 'sr_rx2 - sr_klotz_spiel', y0, y1,
            '({}) - sr_klotz_l / 2'.format(z), '({}) + sr_klotz_l / 2'.format(z))


def sr_sechskant(b, y, z, sw, seitlich=False):
    """Sechskant um (y, z) (Ausdrücke) mit der Schlüsselweite sw (Ausdruck),
    Flächen quer zu z (oben und unten), Ecken in y; seitlich=True (Rev. 42,
    Seitenschenkel) um 90° gedreht: Flächen quer zu y, Ecken in z, so bleibt
    in der schmalen Rippe mehr Wand. Punkte in cm."""
    w = b.wert
    r, cy, cz = w(sw) / math.sqrt(3), w(y), w(z)
    a0 = 90 if seitlich else 0
    return [{'y': cy + r * math.cos(math.radians(a0 + 60 * k)), 'z': cz + r * math.sin(math.radians(a0 + 60 * k))}
            for k in range(6)]


def sr_senkung_stufen(b, kopf=False):
    """Stufen der Senkung (kopf=False) bzw. des Senkkopfs (kopf=True) als
    Liste (k, Ø als Ausdruck): Stufe k reicht von sr_senk_x + k * sr_schicht
    bis sr_senk_x + (k + 1) * sr_schicht, der Ø nimmt je Schicht um
    2 * sr_schicht ab (45°). Die Senkung endet am Durchgangsloch, der Kopf
    (0,1 mm kleiner, oben bei sr_kopf_x) am Schaft. Bis Rev. 38 war
    sr_senk_x = sr_x0, seit Rev. 39 liegt davor eine Bohrung Ø sr_senk_d."""
    w = b.wert
    out, k = [], 1 if kopf else 0
    grenze = w('sr_schr_d') if kopf else w('sr_schr_loch')
    while True:
        d = 'sr_senk_d - {} * sr_schicht{}'.format(2 * k, ' - 0.1 mm' if kopf else '')
        if w(d) <= grenze + EPS:
            return out
        out.append((k, d))
        k += 1


def sr_achtkant(b, y, z):
    """Achtkant des Steckstifts um (y, z) (Ausdrücke), Ecken auf Ø sr_stift_d,
    Flächen quer zu y und z: liegt beim Druck flach auf einer Fläche."""
    w = b.wert
    r, cy, cz = w('sr_stift_d') / 2, w(y), w(z)
    return [{'y': cy + r * math.cos(math.radians(22.5 + 45 * k)),
             'z': cz + r * math.sin(math.radians(22.5 + 45 * k))} for k in range(8)]


def sr_ecken():
    """Mitten der Rundungen am Kanalgrund (y, z) als Ausdrücke, je Rahmenecke."""
    return {name: ('nw_yi - sr_radius' if vz > 0 else '-(nw_yi - sr_radius)',
                   'nw_oi - sr_radius' if lage == 'oben' else 'nw_ui + sr_radius')
            for name, vz, lage in SR_ECKEN}


def wickelrahmen_bauen(b):
    """Napfspule im Wickelrahmen (Konzept des Entwicklers 04.12.2026, Rev. 29;
    Lage seit Rev. 30, Vorgabe des Entwicklers: unten in einer Nut oben im
    Boden, oben in Nuten in den Oberholmen). Die Spule wird in den engen
    gedruckten Rahmen gewickelt, mit Silikon vergossen und als fertige Spule
    eingebaut. Sie verformt sich nicht.

    Der Kanal (ns_t breit) ist nach außen offen, sein Grund ist an den Ecken
    gerundet (sr_radius). Gewickelt wird auf dem Wickelbrett, das die
    Schenkel von innen stützt; die Wicklung liegt am Kanalgrund, darüber
    sr_sil Silikon (neutral vernetzend). Die Schenkel und der Steg zwischen
    den Oberholmen sind sr_x1 - sr_x0 lang (x), so breit wie die Spulennut
    weniger sr_spiel je Seite (seit Rev. 36). Am Steg geht der
    Kanal bis zu seiner Oberkante (Silikon bis oben), seine Unterkanten sind
    vorn und hinten gefast. Füllstücke schließen die Bodennut
    zwischen den Seitenwänden bis knapp unter die Oberfläche und den Schlitz
    unter den Oberholmen bis knapp über ihre Unterseite: Die Katze sieht nur
    glatte Flächen.

    Ab Rev. 32 zwei Lagen mit je vier Ecken (PETG oder ASA), geteilt an der
    Rückseite des Kanals: vorn Kanalgrund, vordere Kanalwand und Füllstücke
    (Wickelrahmen_vorn_*, oben eine Feder auf dem Kanalgrund), hinten die
    hintere Kanalwand mit dem Steg (Wickelrahmen_hinten_*, unten die Nut für
    die Feder). Beim Druck liegt die vordere Lage mit der Vorderseite, die
    hintere mit der Rückseite auf dem Bett (bis Rev. 36 auch mit der
    Vorderseite), ohne Überhang und ohne Stützen. Die Stöße der hinteren Lage
    liegen sr_versatz neben denen der vorderen; verklebt wird auf dem
    Wickelbrett.

    Ab Rev. 35 läuft der Kanalgrund der vorderen Lage an den Seitenschenkeln in
    der Vertiefung hinter dem Kanal als Klebezunge bis sr_x1 weiter, die
    hintere Lage liegt dort mit sr_kl_spiel Klebespalt außen an ihr (bis Rev.
    36 auch unter dem Steg). So überbrückt jede Ecke den Stoß der anderen Lage
    mit einer breiten Klebefläche.

    Ab Rev. 36 ist der Rahmen überall so breit wie die Spulennut (bn_b, drei
    Gänge mit dem 6-mm-Fräser), der Kanal liegt in der Mitte. Bis Rev. 35 war
    er in den Nuten nur 5,4 mm stark und dort als offenes C fast ohne
    Verdrehsteifigkeit: Er wackelte. Dazu an den Seitenschenkeln der vorderen
    Lage eine Rippe vor dem Kanal (sr_rippe), sie steift den Rahmen in seiner
    Ebene aus. Rechnung: sim/wickelrahmen.py.

    Ab Rev. 37 Steckverbindungen, der Kleber kommt dazu: An jedem Stoß ein
    Schwalbenschwanz in der Rahmenebene durch die ganze Lage (sr_schwalben,
    beim Druck senkrecht), die Ecken einer Lage werden von oben ineinander
    gesetzt. Zehn lose Steckstifte (sr_stifte) verbinden oben und unten die
    beiden Lagen. Dafür reicht der Steg so tief wie die Füllstücke unter den
    Oberholmen (sr_sz0), und die hintere Lage hat an den Seiten auch eine
    Rippe (hinter dem Abdeckstreifen).

    Zusammenbau: Rahmen in die Bodennut stellen, Seitenwände von hinten durch
    den Rahmen in ihre Nuten schieben, Oberholme von oben aufsetzen (ihre
    Spulennuten nehmen den oberen Schenkel auf), Dach von hinten über den Steg
    schieben. Kein Metall, kein Lüftungsloch zugedeckt.

    Ab Rev. 38 je Stoß oben und unten eine Senkschraube M3 aus Polyamid mit
    Mutter quer durch beide Lagen (sr_schrauben): Die Hälften klappten sonst
    um die Stöße auf. Die Stöße der hinteren Lage liegen dort sr_versatz_ou
    neben denen der vorderen, die Schraube sitzt mittig zwischen zwei
    Stiften in der Überlappung."""
    w = b.wert

    def trifft(y, z, by, bz):
        """Berührt der Quader (y, z als Ausdrücke) den Bereich der Ecke?"""
        return (w(y[0]) < w(by[1]) - EPS and w(y[1]) > w(by[0]) + EPS and
                w(z[0]) < w(bz[1]) - EPS and w(z[1]) > w(bz[0]) + EPS)

    def weg(name, x, y, z, teil, by, bz):
        if trifft(y, z, by, bz):
            b.quader(name, x[0], x[1], y[0], y[1], z[0], z[1], WEG, teil)

    kanal = ('sr_kx0', 'sr_kx1')
    ecken = sr_ecken()
    for lage_x in SR_LAGEN:
        hinten = lage_x == 'hinten'
        xa, xb = ('sr_kx1', 'sr_x1') if hinten else ('sr_x0', 'sr_kx1')
        for name, vz, lage in SR_ECKEN:
            t = 'Wickelrahmen_{}_{}'.format(lage_x, name)
            by, bz = sr_bereich(vz, lage, hinten)
            jy, jz = sr_stoss(vz, lage, hinten)
            oben = lage == 'oben'
            b.quader(t, xa, xb, by[0], by[1], bz[0], bz[1], NEU, t)
            if not hinten:
                # Kanal: alles außerhalb des Kanalgrunds (Wicklung innen) weg, an der Ecke
                # gerundet. Am Steg geht er bis zu dessen Oberkante
                weg(t + '_Kanal_links', kanal, ('nw_yi', 'sr_y + 1 mm'), ('sr_z0 - 1 mm', 'sr_z2 + 1 mm'), t, by, bz)
                weg(t + '_Kanal_rechts', kanal, ('-sr_y - 1 mm', '-nw_yi'), ('sr_z0 - 1 mm', 'sr_z2 + 1 mm'), t, by, bz)
                weg(t + '_Kanal_oben', kanal, ('-sr_y - 1 mm', 'sr_y + 1 mm'), ('nw_oi', 'sr_z2 + 1 mm'), t, by, bz)
                weg(t + '_Kanal_unten', kanal, ('-sr_y - 1 mm', 'sr_y + 1 mm'), ('sr_z0 - 1 mm', 'nw_ui'), t, by, bz)
                cy, cz = ecken[name]
                y = (cy, 'nw_yi') if vz > 0 else ('-nw_yi', cy)
                z = (cz, 'nw_oi') if oben else ('nw_ui', cz)
                b.quader(t + '_Kanal_Ecke', kanal[0], kanal[1], y[0], y[1], z[0], z[1], WEG, t)
                b.zylinder_achse(t + '_Rundung', 'x', {'y': cy, 'z': cz}, '2 * sr_radius', kanal[0], kanal[1],
                                 DAZU, t)
            # Öffnung für den Kasten
            b.quader(t + '_Oeffnung', 'sr_x0 - 1 mm', 'sr_x1 + 1 mm', '-sr_iy', 'sr_iy', 'sr_ui', 'sr_oi', WEG, t)
            if oben:
                # Neben dem Steg: über den Oberholmen nichts
                ya = sr_quer(vz, 'sr_hy', 'sr_y + 1 mm')
                b.quader(t + '_ueber_Holm', 'sr_x0 - 1 mm', 'sr_x1 + 1 mm', ya[0], ya[1], 'sr_z1', 'sr_z2 + 1 mm',
                         WEG, t)
                # Füllstück: schließt den Schlitz unter dem Oberholm bis knapp über seine Unterseite.
                # Seit Rev. 37 reicht der Steg zwischen den Oberholmen ebenso tief (sr_sz0): Die
                # Lagen liegen oben wie unten flächig aneinander, dort sitzen die Steckstifte
                yf = sr_bis(vz, jy, 'sr_fy')
                b.quader(t + '_Fuellung', xa, xb, yf[0], yf[1], 'sr_sz0', 'sr_oi + sr_grund / 2', DAZU, t)
                # Unterkante des Stegs gefast, vorn an der vorderen, hinten an der hinteren Lage
                # (beide liegen beim Druck auf dem Bett)
                ys = sr_bis(vz, jy, 'sr_hy')
                z0, f, e = w('sr_sz0'), w('sr_steg_fase'), 0.1
                if hinten:
                    x1 = w('sr_x1')
                    ecke = [{'x': x1 + e, 'z': z0 - e}, {'x': x1 - f - e, 'z': z0 - e}, {'x': x1 + e, 'z': z0 + f + e}]
                else:
                    x0 = w('sr_x0')
                    ecke = [{'x': x0 - e, 'z': z0 - e}, {'x': x0 + f + e, 'z': z0 - e}, {'x': x0 - e, 'z': z0 + f + e}]
                b.prisma(t + '_Fase', 'y', ecke, ys[0], ys[1], WEG, t)
            else:
                # Füllstück: schließt die Bodennut zwischen den Seitenwänden bis knapp unter die Oberfläche
                yf = sr_bis(vz, jy, 'sr_fy')
                b.quader(t + '_Fuellung', xa, xb, yf[0], yf[1], 'sr_ui - sr_grund / 2', 'sr_fz0', DAZU, t)
            # Füllstück außen (Rev. 41): Seit der Rahmen breiter ist (sr_breiter), liegt zwischen
            # Seitenwandnut und Seitenschenkel ein Stück Spulennut frei (bei 23 mm ca. 12 mm lang).
            # Es wird so hoch gefüllt wie innen, sonst stünde unten Wasser darin. Die Seitenwand
            # geht weiter frei vorbei (sr_luft neben ihrer Nut)
            if w('sr_iy - nut_y1 - sr_luft') > 0.05:
                yq = sr_quer(vz, 'nut_y1 + sr_luft', 'sr_iy + 0.1 mm')
                zf = ('sr_sz0', 'sr_oi + sr_grund / 2') if oben else ('sr_ui - sr_grund / 2', 'sr_fz0')
                b.quader(t + '_Fuellung_aussen', xa, xb, yq[0], yq[1], zf[0], zf[1], DAZU, t)
            # Klebefalz an den Seitenschenkeln in der Vertiefung (Rev. 35): Der Kanalgrund der
            # vorderen Lage läuft hinter dem Kanal als Klebezunge weiter bis sr_x1, die hintere
            # Lage liegt dort außen an der Zunge (Klebespalt sr_kl_spiel)
            kz = (jz, 'sr_kz1') if oben else ('sr_kz0', jz)
            if hinten:
                y = sr_quer(vz, 'sr_iy - 1 mm', 'nw_yi + sr_kl_spiel')
                b.quader(t + '_Falz_Seite', 'sr_kx1 - 1 mm', 'sr_x1 + 1 mm', y[0], y[1], kz[0], kz[1], WEG, t)
            else:
                y = sr_quer(vz, 'sr_iy', 'nw_yi')
                b.quader(t + '_Zunge_Seite', 'sr_kx1', 'sr_x1', y[0], y[1], kz[0], kz[1], DAZU, t)
            # Rippe: über die Außenseite hinaus in die Vertiefung, steift den Rahmen in seiner
            # Ebene aus und trägt den Schwalbenschwanz am Stoß. Vorn (Rev. 36) vor dem
            # Abdeckstreifen, hinten (Rev. 37) dahinter; beide liegen beim Druck auf dem Bett.
            # Äußere Ecken gefast (Hand, Oberholm)
            rx = ('sr_rx2', 'sr_x1') if hinten else ('sr_x0', 'sr_rx1')
            y = sr_quer(vz, 'sr_y - 0.5 mm', 'sr_ry')
            b.quader(t + '_Rippe', rx[0], rx[1], y[0], y[1], kz[0], kz[1], DAZU, t)
            ya, f, e = vz * w('sr_ry'), w('sr_rippe_fase'), 0.1
            za, sz = (w('sr_kz1'), -1) if oben else (w('sr_kz0'), 1)
            b.prisma(t + '_Rippe_Fase', 'x', [{'y': ya + vz * e, 'z': za - sz * e},
                                               {'y': ya - vz * f - vz * e, 'z': za - sz * e},
                                               {'y': ya + vz * e, 'z': za + sz * (f + e)}],
                     rx[0] + ' - 1 mm', rx[1] + ' + 1 mm', WEG, t)
            # Feder (vorn, oben auf dem Kanalgrund) bzw. Nut (hinten, in der Vorderseite), um die Ecke herum.
            # In der Klebezunge geht die Feder auf, dort ist die hintere Lage ausgespart
            gerade, bogen = sr_feder(b, vz, lage, hinten)
            if hinten:
                fx, op, teil = ('sr_kx1 - 1 mm', 'sr_kx1 + sr_nut_t'), WEG, '_Nut'
            else:
                fx, op, teil = ('sr_kx1', 'sr_kx1 + sr_feder_h'), DAZU, '_Feder'
            for k, (y0, y1, z0, z1) in enumerate(gerade):
                b.quader('{}{}_{}'.format(t, teil, k + 1), fx[0], fx[1], y0, y1, z0, z1, op, t)
            b.prisma(t + teil + '_Ecke', 'x', bogen, fx[0], fx[1], op, t)

    # Steckverbindungen (Rev. 37), wenn alle Ecken fertig sind: Schwalbenschwanz an jedem
    # Stoß, durch die ganze Lage. Der Zapfen besteht aus einem Prisma je Band des
    # Querschnitts (nichts im Kanal), die Aufnahme geht durch alles
    for lage_x, art, vz, mit, ohne, stoss in sr_schwalben():
        t_mit = 'Wickelrahmen_{}_{}'.format(lage_x, mit)
        t_ohne = 'Wickelrahmen_{}_{}'.format(lage_x, ohne)
        baender = sr_baender(lage_x, art)
        xa = 'sr_x0 - 1 mm' if lage_x == 'vorn' else 'sr_kx1 - 1 mm'
        form, _ = sr_schwalbe_form(b, art, vz, stoss, baender, True)
        b.prisma(t_ohne + '_Aufnahme', 'x', form, xa, 'sr_x1 + 1 mm', WEG, t_ohne)
        _, tu = sr_schwalbe_form(b, art, vz, stoss, baender, False)
        for k, (u0, u1, x0, x1) in enumerate(baender):
            teil = sr_abschneiden(tu, w(u0), w(u1))
            if len(teil) < 3:
                continue
            pkt = [{'y': vz * u, 'z': w(stoss) - t} if art == 'seite' else {'y': w(stoss) - vz * t, 'z': u}
                   for t, u in teil]
            b.prisma('{}_Zapfen_{}'.format(t_mit, k + 1), 'x', pkt, x0, x1, DAZU, t_mit)
        if lage_x == 'hinten' and art != 'seite':
            # Die Nut für die Feder läuft durch den Zapfen
            z = ('nw_ui', 'nw_ui + sr_nut_b') if art == 'unten' else ('nw_oi - sr_nut_b', 'nw_oi')
            y = (('({}) - sr_sw_l - 1 mm'.format(stoss), '({}) + 1 mm'.format(stoss)) if vz > 0 else
                 ('({}) - 1 mm'.format(stoss), '({}) + sr_sw_l + 1 mm'.format(stoss)))
            b.quader(t_mit + '_Zapfen_Nut', 'sr_kx1 - 1 mm', 'sr_kx1 + sr_nut_t', y[0], y[1], z[0], z[1], WEG, t_mit)
    # Steckstifte: Loch halb in der vorderen, halb in der hinteren Lage, der Stift ist ein
    # eigenes Teil (Achtkant, liegend gedruckt)
    for name, y, z, vorn, hinten_teil in sr_stifte(b):
        mitte = {'y': y, 'z': z}
        b.zylinder_achse(name + '_Loch', 'x', mitte, 'sr_stift_dl', 'sr_kx1 - sr_stift_l / 2 - sr_stift_luft',
                         'sr_kx1 + 1 mm', WEG, vorn)
        b.zylinder_achse(name + '_Loch', 'x', mitte, 'sr_stift_dl', 'sr_kx1 - 1 mm',
                         'sr_kx1 + sr_stift_l / 2 + sr_stift_luft', WEG, hinten_teil)
        b.prisma(name, 'x', sr_achtkant(b, y, z), 'sr_kx1 - sr_stift_l / 2', 'sr_kx1 + sr_stift_l / 2', NEU, name)

    # Verschraubung der Stöße oben und unten (Rev. 38): Schwalbenschwänze und Stifte halten
    # in Richtung der Spulenachse nur durch Reibung, oben und unten klappten die beiden
    # Rahmenhälften deshalb wie ein Buch auf. Je Stoß eine Senkschraube aus Polyamid quer
    # durch beide Lagen: vorn rund mit Senkung 90° (Stufen von sr_schicht, liegt beim Druck
    # auf dem Bett), hinten eine Tasche für die Mutter in der Rückseite (liegt beim Druck auf
    # dem Bett), darüber zwei Brückenschichten (erst ein Schlitz, dann ein Quadrat in
    # Lochbreite) und das Loch quadratisch bis zur Vorderseite der Lage
    # Seit Rev. 42 auch an den Seiten: durch die Rippen über dem Abdeckstreifen, dazwischen ein
    # Klotz im Schlitz (eigenes Druckteil), der Sechskant der Tasche gedreht (Flächen quer zu y)
    for lage, y, z, vorn, hinten_teil in sr_schrauben(b):
        mitte, n, seitlich = {'y': y, 'z': z}, '_Schraube_' + lage, sr_seitlich(lage)
        b.zylinder_achse(vorn + n + '_Loch', 'x', mitte, 'sr_schr_loch', 'sr_x0 - 1 mm', 'sr_kx1 + 1 mm', WEG, vorn)
        for k, d in sr_senkung_stufen(b):
            # Stufe 0 reicht von der Vorderseite: Bohrung Ø sr_senk_d bis zur Senkung (Rev. 39)
            a0 = 'sr_x0 - 1 mm' if k == 0 else 'sr_senk_x + {} * sr_schicht'.format(k)
            b.zylinder_achse('{}{}_Senkung_{}'.format(vorn, n, k + 1), 'x', mitte, d, a0,
                             'sr_senk_x + {} * sr_schicht'.format(k + 1), WEG, vorn)
        h = 'sr_schr_loch / 2'
        b.prisma(hinten_teil + n + '_Mutter', 'x', sr_sechskant(b, y, z, 'sr_mu_s', seitlich), 'sr_mu_x0',
                 'sr_x1 + 1 mm', WEG, hinten_teil)
        schlitz = sr_abschneiden([(p['z'], p['y']) for p in sr_sechskant(b, y, z, 'sr_mu_s', seitlich)],
                                 b.wert('({}) - {}'.format(y, h)), b.wert('({}) + {}'.format(y, h)))
        b.prisma(hinten_teil + n + '_Bruecke', 'x', [{'y': u, 'z': t} for t, u in schlitz],
                 'sr_mu_x0 - sr_schicht', 'sr_mu_x0', WEG, hinten_teil)
        b.quader(hinten_teil + n + '_Loch', 'sr_kx1 - 1 mm', 'sr_mu_x0 - sr_schicht',
                 '({}) - {}'.format(y, h), '({}) + {}'.format(y, h), '({}) - {}'.format(z, h), '({}) + {}'.format(z, h),
                 WEG, hinten_teil)
        # Kaufteile: Schraube (Kopf bei sr_kopf_x) und Mutter am Grund der Tasche
        t = 'Schraube_Wickelrahmen_' + lage
        b.zylinder_achse(t, 'x', mitte, 'sr_schr_d', 'sr_kopf_x', 'sr_kopf_x + sr_schr_l', NEU, t)
        for k, d in sr_senkung_stufen(b, kopf=True):
            b.zylinder_achse('{}_Kopf_{}'.format(t, k), 'x', mitte, d, 'sr_senk_x + {} * sr_schicht'.format(k),
                             'sr_senk_x + {} * sr_schicht'.format(k + 1), DAZU, t)
        t = 'Mutter_Wickelrahmen_' + lage
        b.prisma(t, 'x', sr_sechskant(b, y, z, 'sr_mu_sw', seitlich), 'sr_mu_x0', 'sr_mu_x0 + sr_mu_m', NEU, t)
        b.zylinder_achse(t + '_Gewinde', 'x', mitte, 'sr_schr_d', 'sr_mu_x0 - 1 mm', 'sr_mu_x0 + sr_mu_m + 1 mm',
                         WEG, t)
        if seitlich:
            # Klotz (Rev. 42): füllt den Schlitz zwischen den Rippen, damit die Schraube sie nicht
            # zusammenzieht; kommt erst nach Wickeln, Silikon und Abdeckstreifen hinein
            t = 'Wickelrahmen_Klotz_' + lage
            b.quader(t, *sr_klotz(b, lage, y, z), NEU, t)
            b.zylinder_achse(t + '_Loch', 'x', mitte, 'sr_schr_loch', 'sr_rx1', 'sr_rx2', WEG, t)

    # Abdeckstreifen der Seitenschenkel (Rev. 34): außen auf dem Kanal, die Rippe greift
    # in den Kanal. Auf der Seite der Spulenenden endet er unter ihrer Austrittsstelle
    for seite, vz in (('links', 1), ('rechts', -1)):
        t = 'Wickelrahmen_Abdeckung_' + seite
        z1 = sr_abd_oben(vz)
        y = sr_quer(vz, 'sr_y', 'sr_y + sr_abd_d')
        b.quader(t, 'sr_wx0', 'sr_wx1', y[0], y[1], 'sr_abd_z0', z1, NEU, t)
        y = sr_quer(vz, 'sr_y - sr_abd_rippe', 'sr_y')
        b.quader(t + '_Rippe', 'sr_kx0 + sr_abd_spiel', 'sr_kx1 - sr_abd_spiel', y[0], y[1], 'sr_abd_z0', z1,
                 DAZU, t)

    # Wicklung als Platzhalter (Kupfer), am Grund des Kanals
    b.quader('REF_Napfspule', 'sr_kx0', 'sr_kx1', '-nw_ya', 'nw_ya', 'nw_ua', 'nw_oa', NEU, 'REF_Napfspule')
    b.quader('REF_Napfspule_Oeffnung', 'sr_kx0 - 1 mm', 'sr_kx1 + 1 mm', '-nw_yi', 'nw_yi', 'nw_ui', 'nw_oi',
             WEG, 'REF_Napfspule')


def bohrlehre_wickelrahmen(b):
    """Bohrlehre für die Schraubenlöcher (Rev. 38) in schon gedruckten
    vorderen Ecken (Rev. 37): Platte mit zwei Zapfen, die in die Löcher der
    beiden Stifte neben der Schraube greifen, und dem Führungsloch dazwischen.
    Sie liegt auf der Rückseite der vorderen Ecke (an der die hintere Lage
    anliegt), gebohrt wird mit 3,5 mm durch die ganze Ecke, die Senkung vorn
    von Hand (seit Rev. 39 erst Ø sr_senk_d bis sr_senk_x aufbohren). Symmetrisch:
    dieselbe Lehre unten (unten links) und oben (oben rechts, um 180° gedreht);
    die Führung liegt sr_schr_dz neben der Mitte der Platte, gedreht zeigt sie
    zur anderen Seite, wie die Schrauben (Rev. 39). Im Modell in Arbeitslage am unteren Stoß,
    ausgeblendet. Gedruckt mit der Oberseite auf dem Bett, Zapfen oben."""
    t = 'Bohrlehre_Wickelrahmen'
    _, y, zs, _, _ = sr_schrauben(b)[0]
    z = 'sr_stift_zu'                   # Platte und Zapfen auf Höhe der Stifte (Rev. 39)
    ly, lz = 'sr_stift_a + sr_lehre_rand', 'sr_lehre_h / 2'
    b.quader(t, 'sr_kx1', 'sr_kx1 + sr_lehre_d', '({}) - ({})'.format(y, ly), '({}) + ({})'.format(y, ly),
             '({}) - {}'.format(z, lz), '({}) + {}'.format(z, lz), NEU, t)
    for k, vz in enumerate(('-', '+')):
        b.zylinder_achse('{}_Zapfen_{}'.format(t, k + 1), 'x', {'y': '({}) {} sr_stift_a'.format(y, vz), 'z': z},
                         'sr_stift_d', 'sr_kx1 - sr_lehre_zapfen', 'sr_kx1', DAZU, t)
    b.zylinder_achse(t + '_Fuehrung', 'x', {'y': y, 'z': zs}, 'sr_schr_loch', 'sr_kx1 - 1 mm',
                     'sr_kx1 + sr_lehre_d + 1 mm', WEG, t)
    b.koerper(t).isLightBulbOn = False


def bohrlehre_magnethalter(app, design, b):
    """Lochbild des Magnethalters an der Rückseite des Stirnbretts (2 Schrauben
    + Mitte Riegelstift) als dünne Platte mit dem Umriss der Halterwand, unten
    bis aufs Dach verlängert: Die Lehre steht auf dem Dach (die Halterwand
    endet höher, über dem ganz angehobenen Dach). Ausgeblendet."""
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
        kreise.addByCenterRadius(s(y, z), b.wert('schraube_loch') / 2)
    kreise.addByCenterRadius(s(0, z), 0.15)    # Ø 3 mm: Mitte Riegelstift anzeichnen
    hy = b.wert('halter_y')
    sk.sketchCurves.sketchLines.addTwoPointRectangle(
        s(-hy, b.wert('dach_oben')), s(hy, b.wert('stift_z + mag_h / 2 + halter_oben')))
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
    """Schrauben der Dachleisten unter den Gehäusefüßen in cm, je Seite. Sie
    werden durch längere ersetzt, die auch den Fuß halten."""
    x0, x1 = b.wert('fuss_x0'), b.wert('fuss_x1')
    return {seite: [(x, y) for x, y in schraubbild(b)['dachleiste'] if x0 < x < x1 and y * vz > 0]
            for seite, vz in (('links', 1), ('rechts', -1))}


def auflage_flaechen(b):
    """Grundflächen der Teile, die direkt auf dem Dach liegen: (Name, x0, x1,
    y0, y1) in cm. Sie dürfen kein Lüftungsloch zudecken. Die Gehäusefüße
    stehen seit Rev. 26 auf den Dachleisten, deren Lippe liegt auf dem Dach."""
    w = b.wert
    lippen = [(n.format(seite), w(x0), w(x1), *sorted((vz * w('dl_y0'), vz * w('dach_y'))))
              for seite, vz in (('links', 1), ('rechts', -1)) for n, x0, x1 in dachleisten()]
    return lippen + [('Kamerahaube', w('kam_x0'), w('kam_x1'), w('kam_y0'), w('kam_y1'))]


def kamera_lage(b):
    """Geneigte Kamera, Halteplatten und IR-Strahler in der Ebene x-z (cm).
    Kamera und Strahler sind um kam_neigung nach hinten geneigt. Ihre tiefste
    Stelle liegt kam_luft über dem Dach, die Objektiv- bzw. LED-Front bei
    kam_ox. Eine Quelle für Modell und Bericht."""
    w = b.wert
    th = b.winkel('kam_neigung')
    a = (math.sin(th), -math.cos(th))       # Blickrichtung: schräg nach hinten unten
    e = (math.cos(th), math.sin(th))        # entlang der Platine, nach hinten oben

    def ecken(s0, s1, t0, t1, ox, oz):
        return [{'x': ox + s * e[0] + t * a[0], 'z': oz + s * e[1] + t * a[1]}
                for s, t in ((s0, t0), (s1, t0), (s1, t1), (s0, t1))]

    def tiefste(s0, s1, t0, t1):
        return min(s * e[1] + t * a[1] for s in (s0, s1) for t in (t0, t1))

    boden = w('dach_oben + kam_luft')
    h0, h1 = -w('kam_halter_abst + kam_halter_d'), -w('kam_halter_abst')
    pl, pd, ob, oh = w('kam_pl'), w('kam_pd'), w('kam_ob'), w('kam_oh')
    se, st = w('kam_stift_ein'), w('kam_stift_t')
    # Kamera, Ursprung = Mitte der Platinenrückseite. Auf der Platine Objektivhalter
    # und Objektiv. An der oberen Kante (+e) die Stiftleiste 2 x 9 mit den
    # Dupont-Steckern (Rev. 40), hinter der Platine oder in ihrer Ebene, bis
    # kam_stift_h tief: Die Halteplatte endet unter ihr.
    bloecke = [(-pl / 2, pl / 2, 0, pd), (-ob / 2, ob / 2, pd, oh)]
    ox = w('kam_ox') - oh * a[0]
    oz = boden - min(tiefste(*k) for k in bloecke)
    lage = {'platine': ecken(-pl / 2, pl / 2, 0, pd, ox, oz),
            'objektiv': ecken(-ob / 2, ob / 2, pd - 0.05, oh, ox, oz),
            'halter': ecken(-pl / 2, pl / 2 - se - 0.1, h0, h1, ox, oz),
            'stecker': [{'x': ox + s * e[0] + t * a[0], 'z': oz + s * e[1] + t * a[1]}
                        for s, t in ((pl / 2 - se, pd - w('kam_stift_h')), (pl / 2 + st, pd - w('kam_stift_h')),
                                     (pl / 2 + st, pd), (pl / 2, pd), (pl / 2, 0), (pl / 2 - se, 0))],
            'linse': (ox + oh * a[0], oz + oh * a[1]),
            'neigung': th}
    # Rippe hinter der Halteplatte (Rev. 40): von ihrer Rückseite bis an Kopfplatte und
    # Vorderwand, je 0,5 mm hinein
    hp = lage['halter']
    zk = w('geh_z0 - kam_deckel') + 0.05
    xv = w('kam_x0 + kam_wand') - 0.05
    lage['rippe'] = [hp[0], hp[1], {'x': hp[1]['x'], 'z': zk}, {'x': xv, 'z': zk}, {'x': xv, 'z': hp[0]['z']}]
    # IR-Strahler, gleich geneigt
    il, idk = w('ir_l'), w('ir_d')
    ix = w('kam_ox') - idk * a[0]
    iz = boden - tiefste(-il / 2, il / 2, 0, idk)
    lage['ir'] = ecken(-il / 2, il / 2, 0, idk, ix, iz)
    lage['ir_halter'] = ecken(-il / 2 - 0.1, il / 2 + 0.1, h0, h1, ix, iz)
    return lage


def dom_lagen():
    """Mitten der Schraubdome des Deckels (x, y) als Ausdrücke: die vier Ecken des
    Elektronikfachs, in der Testbox (Rev. 40) dazu TB_DOM_EXTRA."""
    lagen = [(x, y) for x in DOM_X for y in DOM_Y]
    return lagen + (list(TB_DOM_EXTRA) if TESTBOX else [])


def gehaeuse_schale(b):
    """Schale des Gehäuses mit Trennwand und den Schraubdomen des Deckels."""
    geh = 'Gehaeuse_Elektronik'
    b.quader(geh, '0 mm', 'geh_x1', '-geh_y', 'geh_y', 'geh_z0', 'geh_z1', NEU, geh)
    b.quader(geh + '_Innenraum', 'geh_wand', 'geh_x1 - geh_wand', '-geh_y + geh_wand',
             'geh_y - geh_wand', 'geh_boden_z', 'geh_z1 + 1 mm', WEG, geh)
    b.quader(geh + '_Trennwand', '0 mm', 'geh_x1', 'elek_y1', 'akku_y0', 'geh_z0', 'geh_z1', DAZU, geh)
    # Schraubdome für den Deckel in den Ecken des Elektronikfachs
    for k, (x, y) in enumerate(dom_lagen()):
        b.quader('Dom_{}'.format(k + 1), '({}) - dom_a / 2'.format(x), '({}) + dom_a / 2'.format(x),
                 '({}) - dom_a / 2'.format(y), '({}) + dom_a / 2'.format(y),
                 'geh_boden_z - 0.5 mm', 'geh_z1', DAZU, geh)
        b.zylinder('Dom_Einsatz_{}'.format(k + 1), x, y, 'm3_einsatz',
                   'geh_z1 - m3_tief', 'geh_z1 + 1 mm', WEG, geh)


def magnet_saeule(b):
    """Säule mit Magnettasche an der Rückwand des Akkufachs, Gegenstück in der Klappe."""
    geh = 'Gehaeuse_Elektronik'
    b.quader('Magnetsaeule', 'geh_x1 - geh_wand - 10 mm', 'geh_x1 - geh_wand + 0.5 mm',
             'magnet_y - 6 mm', 'magnet_y + 6 mm', 'geh_boden_z - 0.5 mm', 'geh_z1', DAZU, geh)
    b.zylinder('Magnettasche_Gehaeuse', 'geh_x1 - geh_wand - 5 mm', 'magnet_y', 'magnet_d',
               'geh_z1 - magnet_t', 'geh_z1 + 1 mm', WEG, geh)


def stirnbrett_schrauben(b):
    """Zwei Schrauben von innen ins Stirnbrett (Bohrlehre_Gehaeuse)."""
    for k, y in enumerate(STIRN_SCHRAUBEN_Y):
        b.zylinder_achse('Schraube_Stirnbrett_{}'.format(k + 1), 'x',
                         {'y': y, 'z': 'geh_z1 - stirn_schraube_z'}, 'schraube_loch',
                         '-1 mm', 'geh_wand + 1 mm', WEG, 'Gehaeuse_Elektronik')


def deckel_bauen(b, bedienung=True):
    """Deckel des Elektronikfachs, mit Taster und Kippschalter (bedienung)."""
    deckel = 'Deckel_Elektronik'
    oben = ('geh_z1 - 1 mm', 'geh_z1 + deckel_d + 1 mm')
    b.quader(deckel, '0 mm', 'geh_x1', '-geh_y', 'trenn_y - deckel_spalt / 2',
             'geh_z1', 'geh_z1 + deckel_d', NEU, deckel)
    for k, (x, y) in enumerate(dom_lagen()):
        b.zylinder('Deckel_Schraube_{}'.format(k + 1), x, y, 'm3_loch', oben[0], oben[1], WEG, deckel)
    if bedienung:
        b.zylinder('Deckel_Taster', 'bedien_x', 'taster_y', 'taster_loch', oben[0], oben[1], WEG, deckel)
        b.zylinder('Deckel_Kippschalter', 'bedien_x', 'kipp_y', 'kipp_loch', oben[0], oben[1], WEG, deckel)


def scharnier_stuetze(b):
    """Stütze unter den Gelenkaugen am Gehäuse (Rev. 40), Vieleck x-z in cm: von der
    Vorderwand unter 45° bis an das Auge, damit es beim Druck nicht in der Luft beginnt
    (das Auge ragt über die Vorderwand nach innen)."""
    w = b.wert
    r, cx, cz, xw = w('sch_d') / 2, w('sch_x'), w('sch_z'), w('geh_wand')
    xt, zt = cx + r * math.sqrt(0.5), cz - r * math.sqrt(0.5)
    zw = zt - (xt - xw)
    return [{'x': xw - 0.05, 'z': zw - 0.05}, {'x': xt, 'z': zt}, {'x': cx, 'z': cz},
            {'x': xw - 0.05, 'z': cz}]


def klappe_bauen(b):
    """Klappe des Akkufachs mit Scharnier vorn und Regenschürze links. Die Klappe wird
    mit der Oberseite auf dem Bett gedruckt (Rev. 40), die Gelenkaugen am Gehäuse
    stützt je ein Keil unter 45° (scharnier_stuetze)."""
    geh, klappe = 'Gehaeuse_Elektronik', 'Klappe_Akkufach'
    # Vorn endet die Platte an der Scharnierachse, davor rundet das Gelenkauge die Kante
    # (Rev. 40): Mit der Achse an der Unterseite schwenkt sonst die Kante ins Stirnbrett
    b.quader(klappe, 'sch_x', 'geh_x1 + klappe_griff', 'trenn_y + deckel_spalt / 2', 'geh_y + geh_wand',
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
    stuetze = scharnier_stuetze(b)
    for k, (y0, y1, a0, a1) in enumerate(augen):
        b.zylinder_achse('Scharnier_Gehaeuse_{}'.format(k + 1), 'y', achse, 'sch_d', y0, y1, DAZU, geh)
        b.prisma('Scharnier_Gehaeuse_Stuetze_{}'.format(k + 1), 'y', stuetze, y0, y1, DAZU, geh)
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


def fuesse_bauen(b):
    """Füße auf den Dachleisten, mit einem Arm unter dem Gehäuseboden. Die
    Schraube der Dachleiste darunter wird durch eine längere ersetzt, die
    durch den Fuß geht. Das Gehäuse ist mit M4 auf die Arme geschraubt."""
    geh = 'Gehaeuse_Elektronik'
    unten = ('geh_z0 - 1 mm', 'geh_boden_z + 1 mm')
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


def gehaeuse_bauen(b):
    """Elektronikgehäuse vorn auf dem Dach, direkt hinter dem Stirnbrett (docs/07,
    Elektronik auf dem Dach). Links das Akkufach mit Klappe: Scharnier vorn,
    geöffnet lehnt die Klappe am Stirnbrett, ein Magnet hält sie zu. Rechts das
    Elektronikfach mit verschraubtem Deckel, darauf Taster und Kippschalter.
    Das Gehäuse steht auf zwei Füßen, geh_luft über dem Dach: Die
    Lüftungslöcher bleiben frei, darunter sitzen Magnethalter und Kamerahaube.
    Die Füße stehen über den Oberholmen neben dem Gehäuse (die Falle ist ab
    Rev. 23 breiter als das Gehäuse) und greifen mit einem Arm unter seinen
    Boden. Sie sind durch vorhandene Dachlöcher in die Oberholme geschraubt,
    das Gehäuse zusätzlich ins Stirnbrett. Mit TESTBOX (Rev. 40) baut
    testbox_bauen() an derselben Stelle die Testbox für den Vortest."""
    if TESTBOX:
        testbox_bauen(b)
        return
    geh = 'Gehaeuse_Elektronik'
    gehaeuse_schale(b)
    magnet_saeule(b)
    # Kabel: Verschraubungen im Boden und in der rechten Stirnseite, Akkuleitung
    # durch die Trennwand, Ablauf im Akkufach
    unten = ('geh_z0 - 1 mm', 'geh_boden_z + 1 mm')
    for name, x, y in GEH_BODEN_LOECHER:
        b.zylinder(name, x, y, 'verschr_loch', unten[0], unten[1], WEG, geh)
    b.zylinder_achse('Verschraubung_rechts', 'y', {'x': GEH_SEITE_LOCH[0], 'z': GEH_SEITE_LOCH[1]},
                     'verschr_loch', '-geh_y - 1 mm', '-geh_y + geh_wand + 1 mm', WEG, geh)
    b.zylinder_achse('Durchfuehrung_Akkuleitung', 'y', {'x': 'geh_x1 / 2', 'z': 'geh_boden_z + 6 mm'},
                     '8 mm', 'elek_y1 - 1 mm', 'akku_y0 + 1 mm', WEG, geh)
    b.zylinder('Ablauf_Akkufach', 'geh_x1 / 2 - 5 mm', '(akku_y0 + fuss_ya) / 2', '5 mm',
               unten[0], unten[1], WEG, geh)
    stirnbrett_schrauben(b)
    deckel_bauen(b)
    klappe_bauen(b)
    fuesse_bauen(b)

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


def testbox_bauen(b):
    """Testbox für den Vortest (Rev. 40, TESTBOX), bis die Steuerplatine da ist: an der
    Stelle des Elektronikgehäuses, auf denselben Füßen, mit derselben Klappe und
    Kamerahaube, aber 200 statt 90 mm tief (TESTBOX_WERTE).
    Links das Akkufach: Die gemessene Akkuplatte NP-F steht längs (x) hochkant an der
    Trennwand auf zwei Stützen, mit M6 x 10 durch die Trennwand geschraubt, der Akku
    schiebt längs auf. An ihren Enden Platz für gerade USB-Stecker, oben für den
    Stecker 8 V; die Kabel gehen vorn und hinten durch Durchlässe in der Trennwand.
    Rechts das Elektronikfach: ein ganzes Steckbrett (830 Kontakte) auf zwei Schienen
    längs an der Trennwand mit dem ESP32-S3-DEV-KIT, dahinter das A7670E-HAT auf vier
    Säulen, vorn das Lesemodul ZC-134 in einem Rahmen nah an der Verschraubung der
    Napfspule, FPC-Antenne an der Rückwand, GNSS-Antenne unter dem Deckel. Deckel ohne
    Bedienelemente, sieben Schrauben M3."""
    geh = 'Gehaeuse_Elektronik'
    gehaeuse_schale(b)
    magnet_saeule(b)
    unten = ('geh_z0 - 1 mm', 'geh_boden_z + 1 mm')
    # Kabelverschraubungen M12: rechts Napfspule und rechte Lichtschranken (wie im
    # Gehäuse), im Boden linke Lichtschranken und Druckausgleich. Ablauf im Akkufach
    for name, x, y in TB_BODEN_LOECHER:
        b.zylinder(name, x, y, 'verschr_loch', unten[0], unten[1], WEG, geh)
    for name, (x, z) in (('Verschraubung_Spule', GEH_SPULE_LOCH), ('Verschraubung_rechts', GEH_SEITE_LOCH)):
        b.zylinder_achse(name, 'y', {'x': x, 'z': z}, 'verschr_loch', '-geh_y - 1 mm',
                         '-geh_y + geh_wand + 1 mm', WEG, geh)
    b.zylinder('Ablauf_Akkufach', 'geh_x1 / 2 - 5 mm', '(akku_y0 + fuss_ya) / 2', '5 mm',
               unten[0], unten[1], WEG, geh)
    # oben spitz unter 45°, damit beim Druck keine Brücke entsteht
    for k, x in enumerate(TB_DURCHLASS_X):
        x0, x1 = b.wert(x), b.wert('{} + tb_durchlass_l'.format(x))
        z0, z1 = b.wert('geh_boden_z + 8 mm'), b.wert('geh_boden_z + 8 mm + tb_durchlass_h')
        spitze = [{'x': x0, 'z': z0}, {'x': x1, 'z': z0}, {'x': x1, 'z': z1},
                  {'x': (x0 + x1) / 2, 'z': z1 + (x1 - x0) / 2}, {'x': x0, 'z': z1}]
        b.prisma('Durchlass_Trennwand_{}'.format(k + 1), 'y', spitze, 'elek_y1 - 1 mm', 'akku_y0 + 1 mm',
                 WEG, geh)
    # Akkuplatte: zwei Stützen unter ihren Enden, M6 durch die Trennwand in ihre Mitte
    px0, px1 = 'geh_x1 / 2 - tb_platte_l / 2', 'geh_x1 / 2 + tb_platte_l / 2'
    for k, x in enumerate((px0 + ' + 2 mm', px1 + ' - 2 mm - tb_stuetze')):
        b.quader('Stuetze_Akkuplatte_{}'.format(k + 1), x, x + ' + tb_stuetze', 'akku_y0 - 0.5 mm',
                 'akku_y0 + 12 mm', 'geh_boden_z - 0.5 mm', 'geh_boden_z + tb_platte_z', DAZU, geh)
    b.zylinder_achse('Loch_M6_Akkuplatte', 'y', {'x': 'geh_x1 / 2', 'z': TB_PLATTE_Z}, 'tb_m6_loch',
                     'elek_y1 - 1 mm', 'akku_y0 + 1 mm', WEG, geh)
    # Steckbrett auf zwei Schienen
    sy = (('tb_steck_y0', 'tb_steck_y0 + tb_schiene_b'),
          ('tb_steck_y0 + tb_steck_b - tb_schiene_b', 'tb_steck_y0 + tb_steck_b'))
    for k, (y0, y1) in enumerate(sy):
        b.quader('Schiene_Steckbrett_{}'.format(k + 1), TB_STECK_X0, TB_STECK_X0 + ' + tb_steck_l', y0, y1,
                 'geh_boden_z - 0.5 mm', 'geh_boden_z + tb_schiene', DAZU, geh)
    # Säulen für das HAT (Lochbild Pi Zero 58 x 23, 3,5 mm vom Rand)
    for k, (dx, dy) in enumerate(TB_HAT_LOECHER):
        x, y = 'tb_hat_x0 + {}'.format(dx), 'tb_hat_y0 + {}'.format(dy)
        b.zylinder('Saeule_HAT_{}'.format(k + 1), x, y, '6 mm', 'geh_boden_z - 0.5 mm',
                   'geh_boden_z + tb_hat_bolzen', DAZU, geh)
        b.zylinder('Saeule_HAT_Loch_{}'.format(k + 1), x, y, 'tb_hat_loch', 'geh_boden_z + 2 mm',
                   'geh_boden_z + tb_hat_bolzen + 1 mm', WEG, geh)
    # Rahmen für das ZC-134 mit Eckauflagen und Durchlässen für die Kabel in der Mitte jeder Seite
    zx0, zx1 = 'tb_zc_x0', 'tb_zc_x0 + tb_zc'
    zy0, zy1 = 'tb_zc_y0', 'tb_zc_y0 + tb_zc'
    b.quader('Rahmen_ZC134', zx0 + ' - 1.9 mm', zx1 + ' + 1.9 mm', zy0 + ' - 1.9 mm', zy1 + ' + 1.9 mm',
             'geh_boden_z - 0.5 mm', 'geh_boden_z + tb_zc_rand', DAZU, geh)
    b.quader('Rahmen_ZC134_innen', zx0 + ' - 0.3 mm', zx1 + ' + 0.3 mm', zy0 + ' - 0.3 mm', zy1 + ' + 0.3 mm',
             'geh_boden_z', 'geh_boden_z + tb_zc_rand + 1 mm', WEG, geh)
    for k, (x, y) in enumerate((x, y) for x in (zx0, zx1 + ' - 4 mm') for y in (zy0, zy1 + ' - 4 mm')):
        b.quader('Auflage_ZC134_{}'.format(k + 1), x + ' - 0.5 mm', x + ' + 4 mm', y + ' - 0.5 mm',
                 y + ' + 4 mm', 'geh_boden_z - 0.5 mm', 'geh_boden_z + tb_zc_auflage', DAZU, geh)
    mx, my = 'tb_zc_x0 + tb_zc / 2', 'tb_zc_y0 + tb_zc / 2'
    for k, (x0, x1, y0, y1) in enumerate(((mx + ' - 6 mm', mx + ' + 6 mm', zy0 + ' - 2.5 mm', zy0 + ' + 1 mm'),
                                          (mx + ' - 6 mm', mx + ' + 6 mm', zy1 + ' - 1 mm', zy1 + ' + 2.5 mm'),
                                          (zx0 + ' - 2.5 mm', zx0 + ' + 1 mm', my + ' - 6 mm', my + ' + 6 mm'),
                                          (zx1 + ' - 1 mm', zx1 + ' + 2.5 mm', my + ' - 6 mm', my + ' + 6 mm'))):
        b.quader('Rahmen_ZC134_Durchlass_{}'.format(k + 1), x0, x1, y0, y1, 'geh_boden_z',
                 'geh_boden_z + tb_zc_rand + 1 mm', WEG, geh)
    stirnbrett_schrauben(b)
    deckel_bauen(b, bedienung=False)
    klappe_bauen(b)
    fuesse_bauen(b)
    testbox_platzhalter(b)


def testbox_platzhalter(b):
    """Platzhalter der Testbox: Kaufteile, Stecker mit Kabelbogen, Gegenmuttern und
    Schraubenköpfe im Innenraum, damit pruefen.py Überschneidungen findet."""
    def ref(name, x0, x1, y0, y1, z0, z1):
        b.quader(name, x0, x1, y0, y1, z0, z1, NEU, name)

    bz = 'geh_boden_z'
    pz0, pz1 = bz + ' + tb_platte_z', bz + ' + tb_platte_z + tb_platte_h'
    px0, px1 = 'geh_x1 / 2 - tb_platte_l / 2', 'geh_x1 / 2 + tb_platte_l / 2'
    py0, py1 = 'akku_y0', 'akku_y0 + tb_platte_d'
    ref('REF_Akkuplatte', px0, px1, py0, py1, pz0, pz1)
    ref('REF_Akku_NPF', 'geh_x1 / 2 - akku_l / 2', 'geh_x1 / 2 + akku_l / 2', py1, 'akku_y0 + tb_stapel',
        TB_PLATTE_Z + ' - akku_b / 2', TB_PLATTE_Z + ' + akku_b / 2')
    sy0, sy1, sz0, sz1 = py0 + ' + 0.5 mm', py1 + ' - 0.5 mm', pz0 + ' + 4 mm', pz1 + ' - 4 mm'
    ref('REF_Stecker_USB_vorn', px0 + ' - tb_usb', px0, sy0, sy1, sz0, sz1)
    ref('REF_Stecker_USB_hinten', px1, px1 + ' + tb_usb', sy0, sy1, sz0, sz1)
    ref('REF_Stecker_8V', px0 + ' + 4 mm', px1 + ' - 4 mm', sy0, sy1, pz1, pz1 + ' + tb_8v')
    ref('REF_Kopf_M6', 'geh_x1 / 2 - 6 mm', 'geh_x1 / 2 + 6 mm', 'elek_y1 - 7.6 mm', 'elek_y1',
        TB_PLATTE_Z + ' - 6 mm', TB_PLATTE_Z + ' + 6 mm')
    # Steckbrett mit ESP32-S3-DEV-KIT über der Mittelrinne, USB-C-Kabel liegt hinten auf
    oben = bz + ' + tb_schiene + tb_steck_h'
    my = 'tb_steck_y0 + tb_steck_b / 2'
    ref('REF_Steckbrett', TB_STECK_X0, TB_STECK_X0 + ' + tb_steck_l', 'tb_steck_y0',
        'tb_steck_y0 + tb_steck_b', bz + ' + tb_schiene', oben)
    ref('REF_ESP32_DevKit', 'tb_esp_x0', 'tb_esp_x0 + tb_esp_l', my + ' - tb_esp_b / 2', my + ' + tb_esp_b / 2',
        oben, oben + ' + tb_esp_h')
    ref('REF_Stecker_ESP32', 'tb_esp_x0 + tb_esp_l', 'tb_esp_x0 + tb_esp_l + 45 mm', my + ' - 6 mm',
        my + ' + 6 mm', oben + ' + 1 mm', oben + ' + 10 mm')
    # A7670E-HAT: Platine mit Bauteilen, darunter die Buchsenleiste zur Mitte hin, USB-C vorn
    hz = bz + ' + tb_hat_bolzen'
    hx1, hy1 = 'tb_hat_x0 + tb_hat_l', 'tb_hat_y0 + tb_hat_b'
    ref('REF_HAT_A7670E', 'tb_hat_x0', hx1, 'tb_hat_y0', hy1, hz, hz + ' + 1.6 mm + tb_hat_h')
    b.quader('REF_HAT_A7670E_Leiste', 'tb_hat_x0 + 7 mm', 'tb_hat_x0 + 58 mm', hy1 + ' - 6 mm',
             hy1 + ' - 0.5 mm', hz + ' - tb_hat_leiste', hz, DAZU, 'REF_HAT_A7670E')
    hm = 'tb_hat_y0 + tb_hat_b / 2'
    ref('REF_Stecker_HAT', 'tb_hat_x0 - 43 mm', 'tb_hat_x0', hm + ' - 6 mm', hm + ' + 6 mm', hz, hz + ' + 10 mm')
    # Lesemodul ZC-134, Antennen und Gegenmuttern der Verschraubungen
    ref('REF_ZC134', 'tb_zc_x0', 'tb_zc_x0 + tb_zc', 'tb_zc_y0', 'tb_zc_y0 + tb_zc',
        bz + ' + tb_zc_auflage', bz + ' + tb_zc_auflage + tb_zc_h')
    ref('REF_LTE_FPC', 'geh_x1 - geh_wand - 1 mm', 'geh_x1 - geh_wand', '-geh_y + geh_wand + 15 mm',
        '-geh_y + geh_wand + 15 mm + lte_l', 'geh_z1 - 35 mm', 'geh_z1 - 35 mm + lte_b')
    ref('REF_GNSS_Antenne', '20 mm', '20 mm + tb_gnss', '-geh_y + geh_wand + 10 mm',
        '-geh_y + geh_wand + 10 mm + tb_gnss', 'geh_z1 - 1 mm - tb_gnss_h', 'geh_z1 - 1 mm')
    for name, x, y in TB_BODEN_LOECHER:
        n = 'REF_Mutter_' + name.replace('Verschraubung_', '')
        b.zylinder(n, x, y, 'tb_mutter', bz, bz + ' + tb_mutter_d', NEU, n)
    for name, (x, z) in (('Spule', GEH_SPULE_LOCH), ('rechts', GEH_SEITE_LOCH)):
        n = 'REF_Mutter_' + name
        b.zylinder_achse(n, 'y', {'x': x, 'z': z}, 'tb_mutter', '-geh_y + geh_wand',
                         '-geh_y + geh_wand + tb_mutter_d', NEU, n)
    # Köpfe der Schrauben durch den Boden (Füße M4, Kamerahaube M3) und ins Stirnbrett
    for seite, vz in (('links', ''), ('rechts', '-')):
        for k, x in enumerate(FUSS_EINSATZ_X):
            n = 'REF_Kopf_Fuss_{}_{}'.format(seite, k + 1)
            b.zylinder(n, x, vz + 'fuss_ey', '8 mm', bz, bz + ' + 3.1 mm', NEU, n)
    for k, (x, y) in enumerate(KAM_EINSATZ):
        n = 'REF_Kopf_Kamerahaube_{}'.format(k + 1)
        b.zylinder(n, x, y, '6 mm', bz, bz + ' + 3 mm', NEU, n)
    for k, y in enumerate(STIRN_SCHRAUBEN_Y):
        n = 'REF_Kopf_Stirnbrett_{}'.format(k + 1)
        b.zylinder_achse(n, 'x', {'y': y, 'z': 'geh_z1 - stirn_schraube_z'}, '8 mm', 'geh_wand',
                         'geh_wand + 3 mm', NEU, n)


def kamera_schlitz(b):
    """x-Bereich (cm) des Schlitzes für die Kamerakabel (Rev. 40): wo die Stecker der
    Stiftleiste über die Unterseite der Kopfplatte der Kamerahaube ragen, je Seite
    1,5 mm Luft. Ragen sie nicht hinein, über ihrem oberen Ende."""
    lage = kamera_lage(b)
    zk = b.wert('geh_z0 - kam_deckel')
    pts = lage['stecker']
    xs = [p['x'] for p in pts if p['z'] >= zk]
    for p, q in zip(pts, pts[1:] + pts[:1]):
        if (p['z'] - zk) * (q['z'] - zk) < 0:
            xs.append(p['x'] + (zk - p['z']) / (q['z'] - p['z']) * (q['x'] - p['x']))
    if not xs:
        oben = max(p['z'] for p in pts)
        xs = [p['x'] for p in pts if p['z'] >= oben - 0.6]
    return min(xs) - 0.15, max(xs) + 0.15


def kamera_bauen(b):
    """Kamerahaube unter dem Gehäuse, hinter dem Stirnbrett neben dem
    Magnethalter: in der Mitte das Kamerafach, links und rechts je ein IR-Fach.
    Die Dachlöcher unter der Haube entfallen (dachloecher). Die Wände gehen bis
    aufs Dach (Moosgummi), damit sich die IR-LEDs nicht im Dach spiegeln.
    Kamera (seit Rev. 40 Modul OV7670/OV7725 mit Stiftleiste 2 x 9 an der oberen
    Kante, bis Rev. 39 Arducam B0423) und IR-Strahler sind um kam_neigung nach
    hinten geneigt und blicken schräg durch das Dach in die Falle. Die Dupont-
    Kabel gehen durch einen Schlitz in Kopfplatte und Gehäuseboden. Die Haube
    ist von innen an den Gehäuseboden geschraubt."""
    haube, geh = 'Kamerahaube', 'Gehaeuse_Elektronik'
    b.quader(haube, 'kam_x0', 'kam_x1', 'kam_y0', 'kam_y1', 'kam_z0', 'geh_z0', NEU, haube)
    faecher = (('IR_rechts', 'kam_y0 + kam_wand', 'kam_y0 + kam_wand + ir_fach', 'ir_halter'),
               ('Kamera', 'kam_fy0', 'kam_fy1', 'halter'),
               ('IR_links', 'kam_y1 - kam_wand - ir_fach', 'kam_y1 - kam_wand', 'ir_halter'))
    for fach, y0, y1, _ in faecher:
        b.quader('Kamerahaube_Fach_' + fach, 'kam_x0 + kam_wand', 'kam_x1 - kam_wand', y0, y1,
                 'kam_z0 - 1 mm', 'geh_z0 - kam_deckel', WEG, haube)
    # Geneigte Halteplatten, seitlich an beiden Fachwänden angebunden (bis Rev. 39 im
    # Kamerafach mit einem Spalt an der linken Wand für das Flachbandkabel der B0423).
    # Die Halteplatte der Kamera endet unter der Stiftleiste, eine Rippe in der Mitte
    # verbindet sie mit Kopfplatte und Vorderwand (Rev. 40): Die Haube liegt beim Druck
    # mit der Kopfplatte auf dem Bett, die Platte beginnt dann nicht frei in der Luft.
    lage = kamera_lage(b)
    for fach, y0, y1, teil in faecher:
        b.prisma('Kamerahaube_Halter_' + fach, 'y', lage[teil], '({}) - 0.5 mm'.format(y0),
                 '({}) + 0.5 mm'.format(y1), DAZU, haube)
    b.prisma('Kamerahaube_Rippe', 'y', lage['rippe'], 'kam_cy - kam_rippe / 2', 'kam_cy + kam_rippe / 2',
             DAZU, haube)
    # Kamera und IR-Strahler (Platzhalter)
    b.prisma('REF_Kamera', 'y', lage['platine'], 'kam_cy - kam_pb / 2', 'kam_cy + kam_pb / 2',
             NEU, 'REF_Kamera')
    b.prisma('REF_Kamera_Objektiv', 'y', lage['objektiv'], 'kam_cy - kam_ob / 2',
             'kam_cy + kam_ob / 2', DAZU, 'REF_Kamera')
    for seite, y in (('rechts', 'ir_y_r'), ('links', 'ir_y_l')):
        name = 'REF_IR_LED_' + seite
        b.prisma(name, 'y', lage['ir'], '{} - ir_b / 2'.format(y), '{} + ir_b / 2'.format(y), NEU, name)
    # Stecker auf der Stiftleiste (Platzhalter, Rev. 40). Schlitz für die Dupont-Kabel
    # durch Kopfplatte und Gehäuseboden, so weit, wie die Stecker hineinragen
    b.prisma('REF_Kamera_Stecker', 'y', lage['stecker'], 'kam_cy - kam_stift_b / 2',
             'kam_cy + kam_stift_b / 2', NEU, 'REF_Kamera_Stecker')
    z0, z1 = 'geh_z0 - kam_deckel - 1 mm', 'geh_boden_z + 1 mm'
    sx0, sx1 = kamera_schlitz(b)
    b.quader('Schlitz_Kamerakabel', mm_text(sx0), mm_text(sx1), 'kam_cy - kam_stift_b / 2 - 1 mm',
             'kam_cy + kam_stift_b / 2 + 1 mm', z0, z1, WEG, [haube, geh])
    # Löcher für die IR-Leitungen durch Kopfplatte und Gehäuseboden
    for seite, y in (('rechts', 'ir_y_r'), ('links', 'ir_y_l')):
        b.zylinder('Loch_IR_' + seite, 'kam_ox - 4 mm', y, '4 mm', z0, z1, WEG, [haube, geh])
    # Verschraubung mit dem Gehäuseboden: Gewindeeinsätze M3 in der Kopfplatte
    for k, (x, y) in enumerate(KAM_EINSATZ):
        b.zylinder('Kamerahaube_Einsatz_{}'.format(k + 1), x, y, 'm3_einsatz',
                   'geh_z0 - m3_tief', 'geh_z0 + 1 mm', WEG, haube)
        b.zylinder('Loch_Kamerahaube_{}'.format(k + 1), x, y, 'm3_loch',
                   'geh_z0 - 1 mm', 'geh_boden_z + 1 mm', WEG, geh)


def lesemodul_bauen(b):
    """Lesemodul (Platzhalter, Typ und Maße offen; mit der Steuerplatine sitzt der
    Leser auf der Platine) im Elektronikfach auf Abstandsbolzen, vorn neben der
    Trennwand (Rev. 23). Die Zuleitung der Napfspule (Rev. 28) kommt im rechten
    Kabelkanal vom Wickelrahmen nach vorn und durch eine eigene
    Kabelverschraubung M12 in der rechten Stirnseite ins Gehäuse. Die Testbox
    (TESTBOX) baut Verschraubung und ZC-134 selbst."""
    if TESTBOX:
        return
    geh = 'Gehaeuse_Elektronik'
    b.zylinder_achse('Verschraubung_Spule', 'y', {'x': GEH_SPULE_LOCH[0], 'z': GEH_SPULE_LOCH[1]},
                     'verschr_loch', '-geh_y - 1 mm', '-geh_y + geh_wand + 1 mm', WEG, geh)
    z0 = 'geh_boden_z + mod_bolzen'
    b.quader('REF_Lesemodul', 'geh_wand + 9 mm', 'geh_wand + 9 mm + mod_l',
             'mod_y - mod_b / 2', 'mod_y + mod_b / 2', z0, z0 + ' + mod_h', NEU, 'REF_Lesemodul')


def kabelkanal_bauen(b):
    """Kabelkanäle (Kaufteil, selbstklebend) außen an den Oberholmen, vom
    Elektronikgehäuse bis hinter die Lichtschranke B. Links und rechts sind nur
    über das Gehäuse verbunden: keine Leiterschleife um den Kasten (docs/10).
    Seit Rev. 30 wieder durchgehend: Der Wickelrahmen der Napfspule liegt
    innen in der Vertiefung. Auf der Seite der Spulenenden (NS_ENDEN_SEITE)
    kommen sie unter dem Oberholm aus der Vertiefung und von unten durch eine
    Kerbe in den Kanal."""
    unten = 'holm_z0 + (holm_h - kanal_b) / 2'
    for seite, y0, y1 in seiten('aussen_y', 'aussen_y + kanal_t'):
        name = 'REF_Kabelkanal_' + seite
        b.quader(name, 'fuss_x0', 'ls_x + 20 mm', y0, y1, unten, 'holm_z0 + (holm_h + kanal_b) / 2', NEU, name)
        if (seite == 'links') == (NS_ENDEN_SEITE > 0):
            b.quader(name + '_Kerbe', 'ns_x - 5 mm', 'ns_x + 5 mm', y0, y1, unten + ' - 1 mm',
                     unten + ' + 1.5 mm', WEG, name)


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
    Strebe nach oben zum Kabelkanal. Seit Rev. 43 ist der Raum hinter der
    Fassung nach außen offen: Dort wird das Bauteil eingesetzt, danach wird
    der Raum mit schwarzem, neutral vernetzendem Silikon gefüllt."""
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
            # Raum für Beinchen und Lötstellen, seit Rev. 43 durch die Rückwand nach außen offen:
            # dort wird das Bauteil eingesetzt, danach mit schwarzem Silikon (neutral) gefüllt
            y0, y1 = yb('lsh_y_e - 0.5 mm', 'lsh_y1 + 1 mm')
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
             'der Seitenwand brauchen keine Fassung. Bauteil von außen durch die Öffnung {:.0f} × {:.0f} mm in '
             'der Rückwand in die Fassung Ø {:.1f} (Rev. 43), Raum danach mit schwarzem, neutral vernetzendem Silikon füllen und vor dem Einbau aushärten lassen. Kabel '
             'durch den Kanal zur Wand und in der Nut der Strebe zum Kabelkanal'.format(
                 ueber, mm('ls_rohr_l'), mm('ls_loch'), 8, mm('lsh_kabel + 9 mm'), mm('ls_bauteil_d + lsh_spiel')))
    h.append('{}Druckteile Lichtschranken (PETG schwarz): größtes Maß {:.0f} mm, liegend auf der Wandseite '
             'drucken'.format(ok(groesst <= BAURAUM_MM - 6), groesst))
    return h


def bohrlehre_gehaeuse(app, design, b):
    """Lochbild der zwei Schrauben, mit denen das Elektronikgehäuse ins
    Stirnbrett geschraubt wird, zum Anzeichnen an der Rückseite des Stirnbretts.
    Oberkante bündig mit der Oberkante des Stirnbretts, rechte Kante bündig mit
    seiner rechten Seite. Ausgeblendet."""
    komp = b.teil('Bohrlehre_Gehaeuse')
    ebenen = komp.constructionPlanes
    e_in = ebenen.createInput()
    e_in.setByOffset(komp.yZConstructionPlane, VI('-160 mm'))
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
    ys = [b.wert(y) for y in STIRN_SCHRAUBEN_Y]
    kreise = sk.sketchCurves.sketchCircles
    for y in ys:
        kreise.addByCenterRadius(s(y, z), b.wert('schraube_loch') / 2)
    sk.sketchCurves.sketchLines.addTwoPointRectangle(
        s(-b.wert('aussen_y'), z - 1.5), s(max(ys) + 1.5, b.wert('portal_h')))
    prof = max((sk.profiles.item(i) for i in range(sk.profiles.count)),
               key=lambda p: p.areaProperties().area)
    ext = komp.features.extrudeFeatures.addSimple(prof, VI('3 mm'), NEU)
    lehre = ext.bodies.item(0)
    lehre.name = 'Bohrlehre_Gehaeuse'
    material_zuweisen(app, design, lehre, 'PLA')
    lehre.isLightBulbOn = False
    return lehre


def druckteile_elektronik(b):
    """Druckmaße der neuen Druckteile (Name, L, B, H in mm) für den Bauraum-Check. Seit Rev. 40 enden
    die Gelenkaugen oben bündig mit Deckel und Klappe (sch_z)."""
    mm = b.mm
    return [('Gehaeuse_Elektronik', mm('geh_l'), mm('geh_b'), mm('geh_h + deckel_d')),
            ('Deckel_Elektronik', mm('geh_l'), mm('geh_y + trenn_y'), mm('deckel_d')),
            ('Klappe_Akkufach', mm('geh_l + klappe_griff'), mm('geh_y + geh_wand - trenn_y'),
             mm('klappe_schuerze + deckel_d')),
            ('Fuss_Gehaeuse', mm('fuss_x1 - fuss_x0'), mm('fuss_y1 - fuss_ya'), mm('geh_z0 - dl_z1')),
            ('Kamerahaube', mm('kam_x1 - kam_x0'), mm('kam_y1 - kam_y0'), mm('geh_z0 - kam_z0'))]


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
    h.append('{}Dachleisten (Birke-Multiplex {:.0f} mm): je Seite {} Stück {:.1f} x {:.0f} mm, Lücken {:.0f} mm vorn, '
             'dazwischen und hinten. Dort läuft Regenwasser über die Dachkante auf den Oberholm und nach außen ab, '
             'sonst stünde das Dach als Wanne zwischen Leisten, Stirn- und Heckbrett'.format(
                 ok(mm('dl_luecke') >= 10 and mm('dl_l') <= 2440), mm('dl_h'), DACHLEISTE_TEILE, mm('dl_l'),
                 mm('aussen_y - dl_y0'), mm('dl_luecke')))
    halter, haube = mm('halter_z0 - dach_nut_z1'), mm('kam_z0 - dach_nut_z1')
    h.append('{}Über dem ganz angehobenen Dach: Magnethalter {:.1f} mm Luft, Kamerahaube {:.1f} mm (Moosgummi '
             'dazwischen). Magnethalter und Riegel liegen wie in Rev. 25, die Tür bleibt {:.0f} mm hoch'.format(
                 ok(halter >= 0.5 and haube > 0), halter, haube, mm('tuer_h')))
    return h


def hinweise_testbox(b):
    """Bericht zur Testbox (Rev. 40, TESTBOX): Akkufach, Stecker, Elektronikfach, Kabel."""
    mm = b.mm
    ok = lambda bedingung: '' if bedingung else '! '
    h = []
    ax, ay, az = mm('geh_x1 - 2 * geh_wand'), mm('geh_y - geh_wand - akku_y0'), mm('geh_z1 - geh_boden_z')
    px0, px1 = mm('geh_x1 / 2 - tb_platte_l / 2'), mm('geh_x1 / 2 + tb_platte_l / 2')
    daneben = mm('geh_y - geh_wand - akku_y0 - tb_stapel')
    darueber = mm('geh_z1') - mm(TB_PLATTE_Z + ' + akku_b / 2')
    gewinde = 10 - mm('trenn_d') - 1.6
    h.append('{}Akkufach innen {:.0f} x {:.0f} x {:.0f} mm: Akkuplatte {:.0f} x {:.0f} x {:.0f} mm (gemessen) längs '
             'hochkant an der Trennwand, auf zwei Stützen {:.0f} mm über dem Boden, mit M6 x 10 und Scheibe durch die '
             'Trennwand ({:.1f} mm im Gewinde; Gewindetiefe messen, ab 7 mm M6 x 12). Der NP-F750 (Stapel {:.0f} mm, '
             'gemessen) schiebt längs auf; daneben {:.1f} mm, darüber {:.0f} mm zum Greifen. Klappe, Scharnier und '
             'Magnet wie am Gehäuse, Ablauf Ø 5 im Boden'.format(
                 ok(daneben >= 5 and darueber >= mm('akku_griff') and gewinde >= 3), ax, ay, az,
                 mm('tb_platte_l'), mm('tb_platte_h'), mm('tb_platte_d'), mm('tb_platte_z'), gewinde,
                 mm('tb_stapel'), daneben, darueber))
    vorn, hinten = px0 - mm('geh_wand'), mm('geh_x1 - geh_wand') - px1
    oben_8v = mm('geh_z1') - mm('geh_boden_z + tb_platte_z + tb_platte_h')
    h.append('{}Stecker an der Akkuplatte (Lage der Buchsen messen): an den Enden vorn {:.0f} und hinten {:.0f} mm '
             'für gerade USB-Stecker mit Kabelbogen (gebraucht {:.0f}), oben {:.0f} mm für den Stecker 8 V (gebraucht '
             '{:.0f}, gewinkelt besser), unten {:.0f} mm (zweiter 8-V-Ausgang nur gewinkelt). Kabel ins '
             'Elektronikfach durch zwei Durchlässe {:.0f} x {:.0f} mm (oben spitz, ohne Brücke beim Druck) vorn '
             'und hinten in der Trennwand'.format(
                 ok(vorn >= mm('tb_usb') and hinten >= mm('tb_usb') and oben_8v >= mm('tb_8v')), vorn, hinten,
                 mm('tb_usb'), oben_8v, mm('tb_8v'), mm('tb_platte_z'), mm('tb_durchlass_l'),
                 mm('tb_durchlass_h')))
    ey = mm('elek_y1 + geh_y - geh_wand')
    leiste = mm('tb_hat_bolzen - tb_hat_leiste') - 3.1
    steck_x0 = mm(TB_STECK_X0)
    h.append('{}Elektronikfach innen {:.0f} x {:.0f} x {:.0f} mm: Steckbrett {:.1f} x {:.0f} mm längs an der '
             'Trennwand auf zwei Schienen {:.0f} mm hoch (darunter Schraubenköpfe der Kamerahaube und die Leitung '
             'des linken IR-Strahlers), je {:.1f} mm zu den Wänden; darauf das ESP32-S3-DEV-KIT über der Mittelrinne, '
             'USB-C nach hinten (das Kabel liegt auf dem Steckbrett). Dahinter das A7670E-HAT auf vier Säulen {:.0f} '
             'mm (Schrauben M2,5, Buchsenleiste {:.1f} mm über den Köpfen M4 der Füße), USB-C nach vorn. Vorn das '
             'ZC-134 in einem Rahmen auf Eckauflagen {:.0f} mm. FPC-Antenne innen an der Rückwand, GNSS-Antenne '
             'unter dem Deckel. Deckel ohne Bedienelemente, {} x M3 in Gewindeeinsätze'.format(
                 ok(leiste >= 1 and steck_x0 - mm('geh_wand') >= 3), ax, ey, az, mm('tb_steck_l'), mm('tb_steck_b'),
                 mm('tb_schiene'), steck_x0 - mm('geh_wand'), mm('tb_hat_bolzen'), leiste, mm('tb_zc_auflage'),
                 len(dom_lagen())))
    zs = mm(GEH_SPULE_LOCH[1])
    v = mm('verschr_loch / 2')
    zc = abs(mm('tb_zc_x0 + tb_zc / 2') - mm(GEH_SPULE_LOCH[0])) + mm('tb_zc_y0 + tb_zc / 2 + geh_y')
    h.append('{}Kabel: Verschraubungen M12 in der rechten Stirnseite für die Zuleitung der Napfspule (x = {:.0f} mm, '
             'bis zum ZC-134 ca. {:.0f} mm) und die rechten Lichtschranken (x = {:.0f} mm), im Boden für die linken '
             'Lichtschranken und den Druckausgleich. Strom aus der Akkuplatte: ESP32 über USB-C, HAT über USB-A '
             '(mindestens 2 A), ZC-134 über 8 V (laut Händler 5–9 V, kein Wandler). Die Firmware für diesen Aufbau '
             'gibt es noch nicht'.format(
                 ok(mm('geh_boden_z') + 3 <= zs - v and zs + v <= mm('geh_z1') - 3),
                 mm(GEH_SPULE_LOCH[0]), zc, mm(GEH_SEITE_LOCH[0])))
    return h


def hinweise_elektronik(b):
    """Bericht zur Elektronik (Rev. 12). Nutzt nur Parameter und Lagen, läuft
    also auch ohne Fusion."""
    mm, w = b.mm, b.wert
    ok = lambda bedingung: '' if bedingung else '! '
    h = []
    oben = mm('geh_z1 + deckel_d')
    h.append('{}{} {:.0f} x {:.0f} x {:.0f} mm vorn auf dem Dach, auf zwei Füßen {:.0f} mm über '
             'dem Dach. Oberkante mit Deckel {:.0f} mm über dem Boden, {:.0f} mm unter der Oberkante des '
             'Stirnbretts: von vorn nicht zu sehen'.format(
                 ok(oben + 2 <= mm('portal_h')),
                 'Testbox für den Vortest (Rev. 40, TESTBOX), statt des Elektronikgehäuses,' if TESTBOX
                 else 'Elektronikgehäuse', mm('geh_l'), mm('geh_b'), mm('geh_h'), mm('geh_luft'),
                 oben, mm('portal_h') - oben))
    xs, _ = lueft_raster(b)
    dach, weg = dachloecher(b), dach_ausnahmen(b)
    r = w('lueft_d') / 2
    halter_oben = mm('stift_z + mag_h / 2 + halter_oben')
    kam_rand = [mm(n) for n in ('kam_x0', 'kam_x1', 'kam_y0', 'kam_y1')]
    loch_frei = min(abstand_rechteck(x * 10, y * 10, *kam_rand) for x, y in dach) - r * 10
    h.append('{}Unter dem Gehäuse: Magnethalter {:.0f} mm unter dem Gehäuseboden, Kamerahaube {:.0f} mm neben '
             'dem Magnethalter. Unter der Haube entfallen {} Dachlöcher ({}), {:.0f} mm Luft zum nächsten'.format(
                 ok(mm('geh_z0') - halter_oben >= 10 and mm('-kam_y1 - halter_y') >= 3 and loch_frei >= 1),
                 mm('geh_z0') - halter_oben, mm('-kam_y1 - halter_y'), len(weg),
                 ', '.join('x {:.0f} / y {:.0f}'.format(x * 10, y * 10) for x, y in weg) or 'keins',
                 loch_frei))
    zu = sorted({name for name, x0, x1, y0, y1 in auflage_flaechen(b) for x, y in dach
                 if x + r > x0 and x - r < x1 and y + r > y0 and y - r < y1})
    unter = sum(1 for x, y in dach if x - r < w('geh_x1') and abs(y) - r < w('geh_y'))
    h.append('{}Dachlöcher: {}; {} liegen unter dem Gehäuse mit {:.0f} mm Luft darüber'.format(
        ok(not zu), 'keins zugedeckt' if not zu else 'ZUGEDECKT von ' + ', '.join(zu), unter, mm('geh_luft')))
    if TESTBOX:
        h += hinweise_testbox(b)
    else:
        # Akkufach und Elektronikfach
        ax, ay, az = mm('geh_x1 - 2 * geh_wand'), mm('geh_y - geh_wand - akku_y0'), mm('geh_z1 - geh_boden_z')
        quer = mm('platte_d + akku_h')
        ueber = az - mm('platte_z + 2 mm + akku_l')
        h.append('{}Akkufach innen {:.0f} x {:.0f} x {:.0f} mm: Akkuplatte {:.0f} x {:.0f} x {:.0f} an der Trennwand, '
                 'NP-F-Akku bis {:.1f} mm dick senkrecht eingeschoben, darüber {:.0f} mm und daneben je {:.0f} mm '
                 'zum Greifen. Ablauf Ø 5 im Boden'.format(
                     ok(quer + 3 <= ay and ueber >= mm('akku_griff') and mm('platte_b') + 10 <= ax),
                     ax, ay, az, mm('platte_b'), mm('platte_l'), mm('platte_d'), mm('akku_h'), ueber,
                     (ax - mm('akku_b')) / 2))
        h.append('Elektronikfach innen {:.0f} x {:.0f} x {:.0f} mm: HAT und Pi nebeneinander auf {:.0f} mm Bolzen, '
                 'darüber in {:.0f} mm die Lochrasterplatine mit ESP32-Board, Wandler und Funkempfänger, '
                 'LTE-Antenne innen an der Rückwand. Deckel mit 4 x M3 in Gewindeeinsätze'.format(
                     ax, mm('elek_y1 + geh_y - geh_wand'), az, mm('bolzen_h'), mm('raster_z')))
        h.append('Bedienung auf dem Deckel: Taster mit Leuchtring Ø {:.0f} und Kippschalter AUTO/FUNK Ø {:.1f}. '
                 'Daneben die Klappe des Akkufachs: Scharnier vorn, offen lehnt sie am Stirnbrett, ein Magnet 6 x 3 '
                 'hält sie zu. Scharnierstift Ø {:.0f} x {:.0f}'.format(
                     mm('taster_loch'), mm('kipp_loch'), mm('sch_stift'), mm('geh_y - akku_y0 - 1 mm')))
    # Befestigung
    fs = fuss_schrauben(b)
    tief = mm('spax_l_fuss - fuss_steg - dl_h')
    xe = sorted({round(x * 10) for x, _ in fs['links'] + fs['rechts']})
    senk = mm('fuss_senk / 2')
    fuss_rand = min(min(abs(y) * 10 - senk - mm('fuss_y0'), mm('fuss_y1') - abs(y) * 10 - senk)
                    for _, y in fs['links'] + fs['rechts']) if fs['links'] and fs['rechts'] else -1
    unter = mm('geh_z0 - fuss_arm - dach_oben')
    h.append('{}Füße L-förmig: Sie stehen auf den Dachleisten ({:.0f} bis {:.0f} mm neben der '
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
    h.append('{}Gehäuse zusätzlich mit 2 Spax 4 x {:.0f} von innen ins Stirnbrett: {:.0f} mm tief, Spitze {:.0f} mm '
             'vor der Vorderseite, an der die Tür läuft (Bohrlehre_Gehaeuse)'.format(
                 ok(mm('span_d') - tief_s >= 3), mm('spax_l_stirn'), tief_s, mm('span_d') - tief_s))
    # Kamera
    lage = kamera_lage(b)
    lx, lz = lage['linse'][0] * 10, lage['linse'][1] * 10
    hoehe = lz - mm('dach_oben')
    grenze = math.degrees(math.atan2(mm('kam_x1 - kam_wand') - lx, hoehe))
    th = math.degrees(lage['neigung'])
    ab, bis = max(0.0, th - KAMERA_BILDFELD / 2.0), min(grenze, th + KAMERA_BILDFELD / 2.0)
    kopf = math.degrees(math.atan2(mm('napf_x') - lx, lz - 100))
    teile = lage['platine'] + lage['objektiv'] + lage['halter'] + lage['ir'] + lage['ir_halter']
    drin = all(w('kam_x0') <= p['x'] <= w('kam_x1 - kam_wand') and
               w('dach_oben') < p['z'] <= w('geh_z0 - kam_deckel') for p in teile)
    sx0, sx1 = kamera_schlitz(b)
    zk = w('geh_z0 - kam_deckel')
    stecker_ok = all(w('kam_x0 + kam_wand') <= p['x'] <= w('kam_x1 - kam_wand') and p['z'] <= w('geh_boden_z')
                     and (p['z'] <= zk or sx0 <= p['x'] <= sx1) for p in lage['stecker'])
    quer_ok = (mm('kam_pb') + 2 <= mm('kam_fach') and mm('kam_stift_b') + 2 <= mm('kam_fach') and
               mm('kam_ob') <= mm('kam_fach') and mm('ir_b') <= mm('ir_fach'))
    h.append('{}Kamera OV7670 bzw. OV7725 ohne FIFO (Modul mit Stiftleiste 2 x 9 an der oberen Kante, Platzhalter '
             '{:.0f} x {:.0f} mm, Objektiv {:.0f} mm hoch) im Fach {:.0f} mm breit. Die Dupont-Stecker ragen {:.0f} mm '
             'über die Platine, die Halteplatte endet unter der Stiftleiste (von Wand zu Wand, Rippe zur '
             'Kopfplatte), die Kabel gehen durch einen Schlitz '
             '{:.1f} x {:.0f} mm in Kopfplatte und Gehäuseboden. IR-Strahler {:.0f} mm breit in Fächern von {:.0f} mm. '
             'Kamerahaube {:.0f} x {:.0f} x {:.0f} mm'.format(
                 ok(quer_ok and stecker_ok), mm('kam_pl'), mm('kam_pb'), mm('kam_oh'), mm('kam_fach'),
                 mm('kam_stift_t'), (sx1 - sx0) * 10, mm('kam_stift_b + 2 mm'), mm('ir_b'),
                 mm('ir_fach'), mm('kam_x1 - kam_x0'), mm('kam_y1 - kam_y0'), mm('geh_z0 - kam_z0')))
    h.append('{}Kamera {:.0f}° nach hinten geneigt, Objektiv {:.1f} mm über dem Dach bei x = {:.0f} mm. Sicht '
             'durch das Dach von {:.0f}° bis {:.0f}° gegen die Senkrechte (Bildfeld {}°, Haubenwand {:.0f}°): '
             'Boden von ca. {:.0f} bis {:.0f} mm, Kopf der Katze am Napf bei {:.0f}°{}'.format(
                 ok(drin), th, hoehe, lx, ab, bis, KAMERA_BILDFELD, grenze,
                 lx + lz * math.tan(math.radians(ab)), min(lx + lz * math.tan(math.radians(bis)), mm('innen_l')),
                 kopf, '' if kopf <= bis else ' – außerhalb'))
    a_winkel = math.degrees(math.atan2(mm('ls_a_x') - lx, lz - mm('ls_z')))

    def quer(x, z):
        """Breite des Bildfelds quer zur Falle an der Stelle (x, z) in mm."""
        tiefe = (x - lx) * math.sin(lage['neigung']) - (z - lz) * math.cos(lage['neigung'])
        return 2 * tiefe * math.tan(math.radians(KAMERA_QUER / 2.0))

    h.append('{}Lichtschranke A startet die Videoaufnahme: ihre Stelle liegt bei {:.0f}° im Bildfeld der '
             'Kamera. Quer ({}°) sieht sie dort ca. {:.0f} von {:.0f} mm Breite, am Boden {:.0f} mm'.format(
                 ok(ab <= a_winkel <= bis), a_winkel, KAMERA_QUER, min(quer(mm('ls_a_x'), mm('ls_z')), mm('innen_b')),
                 mm('innen_b'), min(quer(mm('ls_a_x'), 0.0), mm('innen_b'))))
    if not TESTBOX:
        # Lesemodul im Elektronikfach (Rev. 23), Zuleitung der Napfspule (Rev. 28)
        zs = mm(GEH_SPULE_LOCH[1])
        v = mm('verschr_loch / 2')
        abst_v = abs(mm(GEH_SEITE_LOCH[0]) - mm(GEH_SPULE_LOCH[0])) - 2 * v
        im_fach = (mm('mod_y + mod_b / 2') <= mm('elek_y1') - mm('dom_a') - 0.5
                   and mm('geh_boden_z') + 3 <= zs - v and zs + v <= mm('geh_z1') - 3
                   and mm(GEH_SPULE_LOCH[0]) - v >= mm('geh_wand + dom_a') + 1)
        h.append('{}Lesemodul (Platzhalter {:.0f} x {:.0f} x {:.0f} mm, Typ offen; mit der Steuerplatine liest die '
                 'Platine selbst) im Elektronikfach auf {:.0f} mm Bolzen, vorn neben der Trennwand. Die Zuleitung der '
                 'Napfspule kommt im rechten Kabelkanal und durch eine eigene Kabelverschraubung M12 in der rechten '
                 'Stirnseite (x = {:.0f} mm, {:.0f} mm neben der Verschraubung der rechten Kabel)'.format(
                     ok(im_fach and abst_v >= 8), mm('mod_l'), mm('mod_b'), mm('mod_h'), mm('mod_bolzen'),
                     mm(GEH_SPULE_LOCH[0]), abst_v))
    # Türschranke
    d_tuer = mm('ls_t_x - tuer_x1')
    loch = min(math.hypot(mm('ls_t_x') - x * 10, mm('ls_t_z') - z)
               for x in xs for z in (mm('lueft_z1'), mm('lueft_z2')))
    h.append('{}Türschranke T {:.0f} mm hinter dem Stirnbrett, {:.0f} mm hinter der geschlossenen Tür, {:.0f} mm '
             'hoch (docs/10: 30–50 und 50–100 mm), {:.0f} mm zum nächsten Lüftungsloch'.format(
                 ok(30 <= d_tuer <= 50 and 50 <= mm('ls_t_z') <= 100 and loch >= mm('(lueft_d + ls_loch) / 2 + 5 mm')),
                 mm('ls_t_x'), d_tuer, mm('ls_t_z'), loch))
    if not TESTBOX:
        h.append('Kabel: Verschraubungen M12 im Gehäuseboden (Hubmagnet, links) und in der rechten Stirnseite '
                 '(rechte Kabel, Napfspule), Druckausgleich M12, Kabelkanäle außen an den Oberholmen bis {:.0f} mm, '
                 'durchgehend (Rev. 30). Links und rechts nur über das Gehäuse verbinden, keine Schleife um den '
                 'Kasten'.format(mm('ls_x + 20 mm')))
    druck = druckteile_elektronik(b)
    gross = max(max(l, br, ho) for _, l, br, ho in druck)
    h.append('{}Druckteile Elektronik (PETG, besser ASA in der Sonne): {}. Größtes Maß {:.0f} mm. Ohne Stützen: '
             'Gehäuse mit dem Boden, Klappe, Füße und Kamerahaube mit der Oberseite auf dem Bett (Rev. 40{})'.format(
        ok(gross <= BAURAUM_MM - 6), ', '.join('{} {:.0f} x {:.0f} x {:.0f}'.format(n, l, br, ho)
                                               for n, l, br, ho in druck), gross,
        ', als 3MF: testbox_3mf.py' if TESTBOX else ''))
    return h


def materialien_und_optik(app, design, b):
    """Material je Körper, Holzoptik für die Holzplatten, Durchsicht fürs Glas.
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


def spulenfeld(b, x, y, z):
    """Betrag des Felds der Napfspule am Punkt (x, y, z in mm) im Verhältnis zum
    Feld in ihrer Mitte. Biot-Savart für ein Rechteck in der Mitte des
    Wickelraums, ohne Metall in der Nähe, gleiche Annahmen wie
    sim/feldmodell.py (Rev. 27 für die Eingangsspule, seit Rev. 28 für die
    Napfspule). Für den Bericht: wie stark Bauteile an dieser Stelle das Feld
    spüren und die Spule verstimmen können."""
    return _spulenfeld_vektor(b, x, y, z, betrag=True)


def _spulenfeld_vektor(b, x, y, z, betrag=False, achse=None):
    """Feld der Napfspule relativ zur Mitte: Betrag, oder die Komponente längs
    `achse` (Einheitsvektor), z. B. längs eines Chips."""
    xm = b.mm('ns_x')
    ya = b.mm('(nw_yi + nw_ya) / 2')
    z0, z1 = b.mm('(nw_ui + nw_ua) / 2'), b.mm('(nw_oi + nw_oa) / 2')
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
        return summe

    mitte = math.sqrt(sum(v * v for v in feld((xm, 0.0, (z0 + z1) / 2))))
    f = feld((x, y, z))
    if betrag:
        return math.sqrt(sum(v * v for v in f)) / mitte
    return abs(sum(f[k] * achse[k] for k in range(3))) / mitte


def nacken_feld(b):
    """Feld längs des Chips am Nacken der fressenden Katze, relativ zur
    Spulenmitte (min, max) über die Lagen wie in sim/napfspule.py: Nacken 60
    bis 160 mm vor der Napfmitte, 60 bis 140 mm hoch, Chip 0 bis 40 mm links
    der Mitte, längs mit 20° Neigung (Kopf im Napf)."""
    k = math.radians(20)
    chip = (math.cos(k), 0.0, -math.sin(k))
    nx = b.mm('napf_x')
    werte = [_spulenfeld_vektor(b, nx - d, y, z, achse=chip)
             for d in range(60, 161, 20) for z in (60, 80, 100, 120, 140) for y in (0, 20, 40)]
    return min(werte), max(werte)


def zuleitung_laenge(b):
    """Zuleitung der Napfspule in mm (Rev. 30): aus dem Kanal des rechten
    Schenkels bei sr_ende_z nach außen unter dem Oberholm durch, außen hoch in
    den rechten Kabelkanal, darin nach vorn bis zum Gehäuse, hoch zur
    Kabelverschraubung und 150 mm im Gehäuse bis zum Leser."""
    mm = b.mm
    kanal_z = mm('holm_z0 + holm_h / 2')
    return (mm('aussen_y + kanal_t / 2 - sr_y') + abs(kanal_z - mm('sr_ende_z')) + mm('ns_x - fuss_x0')
            + abs(mm(GEH_SPULE_LOCH[1]) - kanal_z) + mm('aussen_y + kanal_t / 2 - geh_y') + 150)


def napfspule_masse(b):
    """Druckteile der Napfspule: (Name, L, B, H in mm) als umhüllender Quader,
    L = größtes Maß."""
    mm = b.mm
    out = []
    # Zapfen der Schwalbenschwänze (Rev. 37): oben und unten verlängern sie die Ecke in y, an
    # den Seiten in z (welche Ecke ihn trägt: sr_schwalben)
    zapfen = {(lage_x, mit): art for lage_x, art, _, mit, _, _ in sr_schwalben()}
    for lage_x in SR_LAGEN:
        hinten = lage_x == 'hinten'
        for name, vz, lage in SR_ECKEN:
            jy, jz = sr_stoss(vz, lage, hinten)
            by = sr_bis(vz, jy, 'sr_ry')                    # mit der Rippe an der Seite
            bz = (jz, 'sr_z2') if lage == 'oben' else ('sr_z0', jz)
            dy, dz = mm(by[1]) - mm(by[0]), mm(bz[1]) - mm(bz[0])
            dy += mm('sr_sw_l') if zapfen.get((lage_x, name)) in ('oben', 'unten') else 0.0
            dz += mm('sr_sw_l') if zapfen.get((lage_x, name)) == 'seite' else 0.0
            dx = 'sr_x1 - sr_kx1' if hinten else 'sr_x1 - sr_x0'
            d = (mm(dx), dy, dz)
            out.append(('Wickelrahmen_{}_{}'.format(lage_x, name),) + tuple(sorted(d, reverse=True)))
    for seite, vz in (('links', 1), ('rechts', -1)):
        d = (mm('sr_wx1 - sr_wx0'), mm('sr_abd_d + sr_abd_rippe'), mm(sr_abd_oben(vz)) - mm('sr_abd_z0'))
        out.append(('Wickelrahmen_Abdeckung_' + seite,) + tuple(sorted(d, reverse=True)))
    return out


def wickelbrett(b):
    """Wickelbrett in mm: (Breite, Höhe). Plattenrest, je Seite 0,5 mm kleiner
    als die Öffnung des Wickelrahmens mit seinen Füllstücken, stützt die
    Schenkel beim Wickeln von innen. Seit Rev. 37 ein Rechteck: Der Steg reicht
    so tief wie die Füllstücke unter den Oberholmen (bis Rev. 36 oben an beiden
    Ecken 33 x 8 mm ausgeklinkt)."""
    mm = b.mm
    return (mm('2 * sr_iy - 1 mm'), mm('sr_sz0 - sr_fz0 - 1 mm'))


def abstand_wicklung(b, x, y, z0, z1):
    """Kürzester Abstand in mm einer senkrechten Schraube (Achse bei x, y; von
    z0 bis z1, alles in mm) von der Wicklung, ohne Schraubenradius."""
    mm = b.mm
    ym = mm('(nw_yi + nw_ya) / 2')
    zu, zo = mm('(nw_ui + nw_ua) / 2'), mm('(nw_oi + nw_oa) / 2')
    dx = abs(x - mm('ns_x'))
    best = None
    for k in range(101):
        z = z0 + (z1 - z0) * k / 100.0
        dy, dz = max(abs(y) - ym, 0.0), max(zu - z, z - zo, 0.0)
        d2 = math.hypot(dy, dz) if dy > 0 or dz > 0 else min(ym - abs(y), z - zu, zo - z)
        d = math.hypot(dx, d2)
        best = d if best is None else min(best, d)
    return best - mm('ns_w / 2')


def akku_punkt(b):
    """Punkt des NP-F-Akkus, der der Napfspule am nächsten liegt (mm): Mitte seiner
    Rückseite. In der Testbox liegt er längs, im Gehäuse steht er senkrecht."""
    mm = b.mm
    if TESTBOX:
        return (mm('geh_x1 / 2 + akku_l / 2'), mm('akku_y0 + (tb_platte_d + tb_stapel) / 2'), mm(TB_PLATTE_Z))
    return (mm('geh_x1 / 2 + akku_b / 2'), mm('akku_y0 + platte_d + akku_h / 2'),
            mm('geh_boden_z + platte_z + 2 mm + akku_l / 2'))


def hinweise_napfspule(b):
    """Bericht zur Napfspule (Rev. 30/32): Lage, Wickelrahmen, Wicklung,
    zwei Lagen mit Feder und Nut, Spulennuten, Füllstücke, Zusammenbau, Kabel,
    Metall und Elektronik in Spulennähe, Druckteile. Nur Parameter und Lagen,
    läuft also auch ohne Fusion."""
    mm, w = b.mm, b.wert
    ok = lambda bedingung: '' if bedingung else '! '
    h = []
    # Lage: Nacken der fressenden Katze, zwischen zwei Lochspalten
    lo, hi = nacken_feld(b)
    vor_napf = mm('napf_x - ns_x')
    h.append('{}Antenne (Rev. 28–30): Napfspule, selbst gewickelte Rahmenspule um den Kasten, Ebene bei x = '
             '{:.0f} mm, {:.0f} mm vor der Napfmitte. Dort liegt der Nacken der fressenden Katze: Feld längs des '
             'Chips {:.0f} bis {:.0f} % der Spulenmitte (Grenze 60 %, so viel hat die gekaufte Rahmenantenne ca. '
             '12 cm vor ihrer Ebene; sim/napfspule.py). Die Katze frisst einige Sekunden, der Leser hat '
             'Zeit'.format(ok(lo >= 0.6), mm('ns_x'), vor_napf, 100 * lo, 100 * hi))
    xs, _ = lueft_raster(b)
    r = w('lueft_d') / 2
    x0, x1 = w('sr_x0'), w('sr_x1')
    loch_frei = min(max(x0 - (x + r), (x - r) - x1) for x in xs) * 10
    h.append('{}Wickelrahmen (Rev. 30/32/36) von {:.1f} bis {:.1f} mm hinter dem Stirnbrett, zwei Lagen mit je vier '
             'Ecken, {:.1f} mm stark, Kanal {:.0f} mm breit nach außen offen. Seit Rev. 36 überall {:.1f} mm lang '
             '(x), so breit wie die Spulennut, Kanal in der Mitte (bis Rev. 35 in den Nuten 5,4 mm, dort war er '
             'weich). In der Vertiefung {:.1f} mm neben der Seitenwand, an den Seitenschenkeln vorn und hinten '
             '(seit Rev. 37) eine Rippe {:.1f} mm nach außen ({:.1f} mm bis zur Holzkante, seit Rev. 42 der '
             'gefrästen Nut nach; sie bleibt im Holz, die Falle liegt auf dem Holz auf). Der Steg zwischen den '
             'Oberholmen ist {:.1f} mm hoch (seit Rev. 37 so tief wie die Füllstücke unter den Oberholmen, bis '
             'Rev. 36 {:.1f} mm), oben {:.0f} mm Luft zum Dach (Dichtband), Unterkanten vorn und hinten {:.0f} mm '
             'gefast. {:.1f} mm Luft zum nächsten Lüftungsloch in Seitenwand und Dach, kein Loch zugedeckt. '
             'Steifigkeit: sim/wickelrahmen.py'.format(
                 ok(loch_frei >= 3 and mm('dach_z0 - sr_z2') >= 0.5 and mm('aussen_y - sr_ry') >= 1 - 1e-6
                    and mm('sr_sz0') >= mm('holm_z0')),
                 mm('sr_x0'), mm('sr_x1'), mm('sr_d'), mm('ns_t'), mm('sr_x1 - sr_x0'), mm('sr_iy - pg_aussen'),
                 mm('sr_rippe'), mm('aussen_y - sr_ry'), mm('sr_z2 - sr_sz0'), mm('sr_z2 - sr_oi'),
                 mm('dach_z0 - sr_z2'), mm('sr_steg_fase'), loch_frei))
    # Wicklung
    breite, hoehe = mm('nw_yi + nw_ya'), mm('(nw_oi + nw_oa) / 2 - (nw_ui + nw_ua) / 2')
    umfang = 2 * (breite + hoehe) / 1000.0
    platz = mm('ns_t') * mm('ns_w')
    draht = NS_WINDUNGEN * math.pi / 4 * NS_DRAHT_LACK_MM ** 2
    laenge = NS_WINDUNGEN * umfang + 1.0
    widerstand = laenge * 0.0175 / (math.pi / 4 * NS_DRAHT_MM ** 2)
    h.append('{}Wicklung: Startwert {} Windungen Kupferlackdraht {:.1f} mm (für ca. 570 µH, auf dem Wickelbrett mit '
             'dem LCR-Meter abgleichen) am Kanalgrund, Platz {:.0f} x {:.0f} mm ({:.0f} mm², Draht {:.1f} mm², '
             '{:.0f} %), darüber {:.0f} mm Silikon bis zur Kanalkante (Reserve, falls die Lagen nicht sauber '
             'liegen). An der Drahtmitte {:.0f} x {:.0f} mm, Umfang {:.2f} m: ca. {:.0f} m Draht mit Enden, ca. '
             '{:.1f} Ohm. Kanalgrund an den Ecken mit Radius {:.0f} mm'.format(
                 ok(draht <= 0.6 * platz and mm('sr_sil') >= 0.8), NS_WINDUNGEN, NS_DRAHT_MM, mm('ns_t'),
                 mm('ns_w'), platz, draht, 100 * draht / platz, mm('sr_sil'), breite, hoehe, umfang, laenge,
                 widerstand, mm('sr_radius')))
    wb = wickelbrett(b)
    h.append('{}Wickeln: Rahmen auf dem Wickelbrett zusammenstecken und verkleben (Plattenrest {:.0f} x {:.0f} '
             'mm, seit Rev. 37 ohne Ausklinkung, je Seite 0,5 mm kleiner als die Öffnung; siehe Lagen und '
             'Steckverbindungen), am besten auf einem Drehteller wickeln. '
             'Das Brett stützt die Schenkel gegen den Zug des Drahts. Induktivität messen, Windungen anpassen, '
             'dann Silikon (neutral vernetzend, nicht essigsauer) in den Kanal, am Steg bis zur Oberkante, glatt '
             'abziehen, 2 bis 3 Tage aushärten lassen, Brett nach vorn herausziehen. Wände: Grund {:.1f} mm, vor '
             'dem Kanal {:.1f}, hinter dem Kanal {:.1f} mm (seit Rev. 36, bis Rev. 35 je 1,2 mm)'.format(
                 ok(mm('sr_grund') >= 1.2 and mm('sr_wand') >= 1.2 and wb[1] > 0 and mm('span_d') > mm('sr_x1 - sr_x0')),
                 wb[0], wb[1], mm('sr_grund'), mm('sr_kx0 - sr_x0'), mm('sr_x1 - sr_kx1')))
    innen, ueber = mm('nw_yi - sr_nut_b - sr_iy'), mm('sr_x1 - sr_kx1 - sr_nut_t')
    h.append('{}Zwei Lagen (Rev. 32), geteilt an der Rückseite des Kanals: vorn Kanalgrund, vordere Kanalwand und '
             'Füllstücke ({:.1f} mm), oben auf dem Kanalgrund eine Feder {:.1f} x {:.1f} mm, die um die Ecken '
             'läuft; hinten die hintere Kanalwand mit dem Steg ({:.1f} mm, seit Rev. 36 überall gleich) mit der '
             'Nut {:.1f} x {:.1f} mm in '
             'der Vorderseite ({:.2f} mm Spiel je Seite). Die Stöße der hinteren Lage liegen an den Seiten {:.0f} mm, '
             'oben und unten {:.0f} mm (seit Rev. 38, vorher 30) neben denen der vorderen (oben nach rechts, unten '
             'nach links, links höher, rechts tiefer): Jede hintere Ecke '
             'überbrückt einen Stoß der vorderen, die Feder läuft unter den Stößen der hinteren durch, der '
             'Kanalgrund fluchtet. Dünnste Wand der hinteren Lage neben der Nut {:.1f} mm, über der Nut {:.1f} '
             'mm'.format(
                 ok(min(innen, ueber) >= 0.6 - 0.01 and mm('sr_versatz') >= 20 and mm('sr_feder_spiel') > 0
                    and mm('sr_versatz_ou') > mm('sr_schr_y + sr_stift_a + sr_stift_dl / 2 + sr_sw_l + sr_sw_spiel')
                    + 2.0),
                 mm('sr_kx1 - sr_x0'), mm('sr_feder_b'), mm('sr_feder_h'), mm('sr_x1 - sr_kx1'),
                 mm('sr_nut_b'), mm('sr_nut_t'), mm('sr_feder_spiel'), mm('sr_versatz'), mm('sr_versatz_ou'),
                 innen, ueber))
    # Klebezunge (Rev. 35)
    zunge = mm('sr_x1 - sr_kx1')
    h.append('{}Klebezunge (Rev. 35, Wunsch des Entwicklers: der Rahmen soll verklebt von allein halten): Bis Rev. 34 '
             'berührten sich die Lagen an den Seiten nur auf einem {:.1f} mm schmalen Streifen neben der Feder. '
             'Jetzt läuft der Kanalgrund der vorderen Lage an den Seitenschenkeln hinter dem Kanal als Zunge {:.1f} '
             'x {:.1f} mm weiter, in der Vertiefung {:.1f} mm über dem Boden bis {:.1f} mm unter dem Oberholm. Die '
             'hintere Lage ist dort ebenso tief und liegt außen an der Zunge, {:.1f} mm Klebespalt für 2K-Epoxid. '
             'Oben und unten liegen die Lagen seit Rev. 37 flächig aneinander (unten an den Füllstücken, oben am '
             'tiefen Steg), dort sitzen die Steckstifte; bis Rev. 36 lief die Zunge auch unter dem Steg. An den '
             'Seiten ist jeder Stoß auf {:.0f} mm mit ca. {:.0f} mm² überbrückt, oben und unten auf {:.0f} mm '
             '(Rev. 38); pruefen.py misst die Flächen'.format(
                 ok(mm('sr_kl_spiel') >= 0.1 and zunge >= 6),
                 mm('sr_grund - sr_nut_b'), mm('sr_grund'), zunge, mm('sr_kz0'), mm('holm_z0 - sr_kz1'),
                 mm('sr_kl_spiel'), mm('sr_versatz'), mm('sr_versatz') * zunge, mm('sr_versatz_ou')))
    # Steckverbindungen (Rev. 37)
    wand = sr_schwalbe_wand(b)
    stifte = sr_stifte(b)
    h.append('{}Steckverbindungen (Rev. 37, Wunsch des Entwicklers: der Rahmen soll durch Steckverbindungen '
             'zusammenhalten und zusätzlich verklebt werden): An allen acht Stößen ein Schwalbenschwanz in der '
             'Rahmenebene, Hals {:.0f} mm, Kopf {:.0f} mm, {:.0f} mm tief, {:.2f} mm Spiel je Seite, durch die '
             'ganze Lage (oben und unten trägt die linke Ecke den Zapfen, am oberen Stoß der hinteren Lage seit '
             'Rev. 38 die rechte; an den Seiten die obere). Er hält die '
             'Ecken einer Lage in der Ebene zusammen, auch ohne Kleber; dünnste Wand neben der Aufnahme {:.1f} mm. '
             'Dazu {} Steckstifte zwischen den Lagen (Achtkant Ø {:.0f} x {:.0f} mm, eigenes Druckteil, liegend '
             'gedruckt; Loch Ø {:.1f}, je Lage {:.1f} mm tief): unten {:.1f} mm unter der Bodenoberseite, oben '
             '{:.1f} mm über der Unterseite der Oberholme, je einer {:.0f} mm links und rechts neben dem Stoß der '
             'vorderen Lage, ein dritter {:.0f} mm daneben auf der Seite der Schraube, und je einer {:.0f} mm von der '
             'Mitte. Sie halten die Lagen '
             'gegeneinander in der Ebene. In Richtung der Spulenachse halten Schwalbenschwänze und Stifte nur '
             'durch Reibung; dort halten der Kleber, oben und unten seit Rev. 38 die Schrauben (eingebaut auch die '
             'Spulennuten). Vorher Passprobe drucken '
             '(docs/06), sr_sw_spiel und sr_stift_spiel danach einstellen'.format(
                 ok(wand >= 2.0 and mm('sr_sw_spiel') > 0 and mm('sr_stift_spiel') > 0),
                 mm('sr_sw_b0'), mm('sr_sw_b1'), mm('sr_sw_l'), mm('sr_sw_spiel'), wand, len(stifte),
                 mm('sr_stift_d'), mm('sr_stift_l'), mm('sr_stift_dl'), mm('sr_stift_l / 2 + sr_stift_luft'),
                 mm('-sr_stift_zu'), mm('sr_stift_zo - holm_z0'), mm('sr_stift_a'), mm('sr_schr_y + sr_stift_a'),
                 mm('sr_stift_e')))
    # Verschraubung (Rev. 38, Rev. 39 M3 x 12)
    schr = sr_schrauben(b)
    spitze = mm('sr_kopf_x + sr_schr_l')
    kopf_t = mm('sr_kopf_x - sr_x0')
    h.append('{}Verschraubung (Rev. 38, Rückmeldung des Entwicklers: oben und unten sehr wackelig): Die linke und die '
             'rechte Hälfte hängen nur oben und unten in der Mitte zusammen. Dort ließen sich die Schwalbenschwänze '
             'in Richtung der Spulenachse schieben, und die Überlappung der Lagen trug nur einen Stift: Die Hälften '
             'klappten wie ein Buch auf. Jetzt je Stoß oben und unten eine Senkschraube M{:.0f} x {:.0f} (DIN 963 '
             'oder 965) mit Mutter (DIN 934), beide aus Polyamid, quer durch beide Lagen, {:.0f} mm neben dem Stoß '
             'der vorderen Lage, mittig zwischen zwei Stiften und {:.1f} mm neben ihrer Höhe zum Kanal hin ({}). '
             'Vorn Loch Ø {:.1f} mit Senkung 90° Ø {:.0f} (in Stufen von {:.1f} mm gedruckt), der Kopf sitzt '
             '{:.1f} mm unter der Vorderseite{}; hinten das Loch quadratisch und eine Tasche für die Mutter in der '
             'Rückseite, Schlüsselweite {:.1f}, {:.0f} mm tief, darüber zwei Brückenschichten (beide Seiten liegen '
             'beim Druck auf dem Bett, ohne Stützen). Spitze {:.1f} mm über die Mutter hinaus und {:.1f} mm vor der '
             'Rückseite, nichts steht vor (Spulennut: {:.1f} mm Spiel je Seite). Rev. 39: M3 x 12 statt 16 (vorhanden '
             'beim Entwickler), der Kopf sitzt dafür tiefer (sr_kopf_x aus sr_schr_l). In schon gedruckte vordere '
             'Ecken das Loch mit der Bohrlehre_Wickelrahmen bohren (Zapfen in den beiden Stiftlöchern), Bohrung und '
             'Senkung von Hand. pruefen.py prüft Länge, Wände, Auflage der Mutter, Druck und Bohrlehre'.format(
                 ok(spitze <= mm('sr_x1') - 0.5 and spitze >= mm('sr_mu_x0 + sr_mu_m')
                    and mm('sr_mu_s - sr_mu_sw') > 0 and mm('sr_senk_d') > mm('sr_schr_loch') and kopf_t > 0),
                 mm('sr_schr_d'), mm('sr_schr_l'), mm('sr_schr_y'), mm('sr_schr_dz'),
                 '; '.join('{} {} y {:+.0f} z {:.2f}'.format(l, v.replace('Wickelrahmen_', ''), mm(y), mm(z))
                           for l, y, z, v, _ in schr),
                 mm('sr_schr_loch'), mm('sr_senk_d'), mm('sr_schicht'), kopf_t,
                 ' in einer Bohrung Ø {:.0f}'.format(mm('sr_senk_d')) if kopf_t > 0.5 else '',
                 mm('sr_mu_s'), mm('sr_mu_t'), spitze - mm('sr_mu_x0 + sr_mu_m'), mm('sr_x1') - spitze,
                 mm('sr_spiel')))
    seiten = [e for e in schr if sr_seitlich(e[0])]
    if seiten:
        wand_kl = mm('sr_klotz_wand')
        wand_r = mm('sr_ry - sr_schr_sy - sr_senk_d / 2')
        h.append('{}Schrauben an den Seiten (Rev. 42, Wunsch des Entwicklers 18.12.2026: alle vier Seiten '
                 'verschraubt): je Seitenschenkel eine weitere M{:.0f} x {:.0f} mit Mutter, gleiche Lage in der '
                 'Spulenachse wie oben und unten, quer durch die Rippe der vorderen Lage, einen Klotz und die Rippe '
                 'der hinteren Lage, {:.2f} mm außen von der Mitte ({}): mittig zwischen dem Stoß der vorderen '
                 'Lage bei {:.2f} mm und dem der hinteren ({:.0f} mm daneben), die vordere Ecke über bzw. unter dem '
                 'Stoß, die hintere überbrückt ihn. Die Rippen sind dafür {:.1f} mm breit (bis Rev. 41 10, '
                 '{:.1f} mm bis zur Holzkante), die Bohrung Ø {:.0f} behält {:.2f} mm Wand. Klotz '
                 '(Wickelrahmen_Klotz_*, PETG, 100 % Füllung) {:.1f} x {:.1f} x {:.0f} mm im Schlitz zwischen den '
                 'Rippen, je Seite {:.1f} mm Luft, {:.1f} mm über dem Abdeckstreifen, Loch Ø {:.1f} mit {:.1f} mm '
                 'Wand zum Streifen: Ohne ihn zöge die Schraube die Rippen zusammen. Er kommt erst nach Wickeln, '
                 'Silikon und Abdeckstreifen hinein (der Draht läuft durch den Schlitz in den Kanal), danach hält '
                 'er den Streifen. Die Tasche der Mutter ist an den Seiten gedreht (Flächen quer zur Seite). '
                 'Klotz mit der Vorderseite auf dem Bett drucken, Loch senkrecht'.format(
                     ok(wand_r >= 1.6 and wand_kl >= 1.0 and mm('aussen_y - sr_ry') >= 1 - 1e-6),
                     mm('sr_schr_d'), mm('sr_schr_l'), mm('sr_schr_sy'),
                     '; '.join('{} {} z {:.2f}'.format(l, v.replace('Wickelrahmen_', ''), mm(z))
                               for l, _, z, v, _ in seiten),
                     mm('sr_zm'), mm('sr_versatz'), mm('sr_rippe'), mm('aussen_y - sr_ry'), mm('sr_senk_d'), wand_r,
                     mm('sr_rx2 - sr_rx1 - 2 * sr_klotz_spiel'), mm('sr_ry - sr_klotz_y0'), mm('sr_klotz_l'),
                     mm('sr_klotz_spiel'), mm('sr_klotz_luft'), mm('sr_schr_loch'), wand_kl))
    h.append('Zusammenstecken und verkleben (Rev. 37/38): Klebeflächen anschleifen (P120) und entfetten, langsam '
             'härtendes 2K-Epoxid. Seit Rev. 38 liegt die hintere Lage unten, damit die Schrauben von oben '
             'hineingehen. 1. Wickelbrett mit Paketband abkleben und auf eine ebene Unterlage legen. 2. Muttern in '
             'die Taschen der hinteren Ecken {} stecken und mit Malerkrepp zukleben. 3. Hintere Lage trocken '
             'stecken, Rückseite nach unten um das Brett: die Ecken nacheinander von oben ineinandersetzen, jede '
             'Aufnahme über ihren Zapfen (alle Schwalbenschwänze gehen nur senkrecht zur Rahmenebene zusammen), '
             'die letzte Ecke greift in zwei Stöße. Klemmt etwas, die Passprobe ansehen (docs/06), nicht mit '
             'Gewalt. 4. Die {} Stifte in die Löcher der hinteren Lage, vordere Ecken mit der Feder nach unten über '
             'Stifte und Zungen senken, Schrauben oben und unten von oben einsetzen und handfest anziehen (die an '
             'den Seiten erst nach dem Wickeln, Schritt 8). Passt alles, wieder '
             'zerlegen. 5. Epoxid dünn in die Aufnahmen und auf die Stoßflächen, hintere Lage in derselben '
             'Reihenfolge zusammensetzen, Stifte mit Epoxid einsetzen. 6. Epoxid auf die Vorderseite der hinteren '
             'Lage (Steg, Füllstücke, Falz), nicht an die Kanalseite; vordere Ecken einsetzen, ihre '
             'Schwalbenschwänze greifen dabei ineinander. Schrauben oben und unten handfest (Polyamid, nicht '
             'überdrehen), sie pressen die Stöße zusammen. 7. Beschweren, herausgedrücktes Epoxid sofort aus dem '
             'Kanal holen, aushärten lassen, Schrauben bleiben drin. Danach wickeln, messen, vergießen. 8. (Rev. 42) '
             'Abdeckstreifen in das frische Silikon drücken, dann je Seite den Klotz über dem Streifen in den '
             'Schlitz zwischen den Rippen schieben, Loch über den Löchern der Rippen, Schraube von oben durch '
             'Rippe, Klotz und Rippe in die Mutter, handfest: Jetzt hängt der Rahmen an allen vier Seiten '
             'zusammen, und der Klotz hält den Streifen. Die Bohrungen über den Köpfen bündig mit neutralem '
             'Silikon füllen; den Krepp erst abziehen, wenn der Rahmen vom Brett kommt, dann die Taschen auf der '
             'Rückseite ebenso füllen: Oben liegen sie im Steg und sind vom Fallenraum aus zu sehen, so bleibt '
             'dort keine Vertiefung, und Muttern und Schrauben sitzen fest'.format(
                 ' und '.join(hh.replace('Wickelrahmen_hinten_', '').replace('_', ' ') for _, _, _, _, hh in schr),
                 len(stifte)))
    # Spulennuten
    rest_b, rest_h = mm('span_d - bn_t'), mm('holm_h - bn_t')
    spiel = mm('(bn_b - (sr_x1 - sr_x0)) / 2')
    unten = mm('-nut_t - sr_ui')
    oben = mm('sr_oi - holm_z0 - nut_t')
    nutgrund = mm('holm_z0 + bn_t - sr_z1')
    h.append('{}Spulennuten {:.0f} x {:.1f} mm bei x = {:.0f}: im Boden von oben quer, in beiden Oberholmen von '
             'unten quer (zur Innenkante offen), außen gestoppt {:.1f} mm von der Mitte ({} Gänge mit dem Fräser '
             '{:.0f} mm am Anschlag nebeneinander, jeder endet rund; seit Rev. 36, bis Rev. 35 6 mm breit). Sie gehen unter bzw. über den Seitenwandnuten durch: Der Rahmen bleibt {:.1f} '
             'mm unter und {:.1f} mm über deren Grund, Boden und Oberholme behalten dort {:.1f} / {:.1f} mm Holz. '
             'Unten liegt der Rahmen auf dem Nutgrund, oben {:.1f} mm darunter, je Seite {:.1f} mm Spiel. Nuten '
             'vor dem Einbau versiegeln, den Rahmen unten in Silikon setzen. Nuten nur in Plattenflächen'.format(
                 ok(min(rest_b, rest_h) >= 3.5 - 0.01 and spiel >= 0.2 and unten >= 0.5 and oben >= 0.5 and nutgrund >= 0.3),
                 mm('bn_b'), mm('bn_t'), mm('ns_x'), mm('bn_y + bn_fraeser / 2'), len(bn_gaenge(b)),
                 mm('bn_fraeser'), unten, oben, rest_b,
                 rest_h, nutgrund, spiel))
    # Füllstücke: keine offene Nut im Fallenraum
    h.append('{}Füllstücke: Zwischen den Seitenwänden ist die Bodennut bis {:.1f} mm unter der Oberfläche '
             'geschlossen, unter den Oberholmen der Schlitz bis {:.1f} mm über ihrer Unterseite ({:.1f} mm vor '
             'der Seitenwandnut, {:.1f} mm vor der Innenkante der Oberholme, dort beginnt der Steg). Außen '
             'zwischen Seitenwandnut und Seitenschenkel ({:.1f} mm, seit Rev. 41) ebenso, damit unten kein Wasser '
             'steht. Fugen mit Silikon abziehen: kein offener Spalt, keine Kante, kein Kabel im Fallenraum'.format(
                 ok(mm('sr_luft') <= 1 and mm('sr_fy') < mm('nut_y0') and mm('sr_hy') < mm('holm_y0')),
                 mm('-sr_fz0'), mm('sr_fz1 - holm_z0'), mm('nut_y0 - sr_fy'), mm('holm_y0 - sr_hy'),
                 mm('sr_iy - nut_y1 - sr_luft')))
    # Zusammenbau
    durch = min(mm('sr_iy - nut_y1'), mm('nut_y0 - sr_fy'), unten, oben)
    h.append('{}Zusammenbau (Spule vor Seitenwänden und Oberholmen): 1. Boden und Stirnbrett verschrauben, Nuten '
             'versiegeln. 2. Rahmen mit der vergossenen Spule in die Bodennut stellen (Silikon), abstützen. '
             '3. Seitenwände von hinten durch den Rahmen in ihre Nuten schieben ({:.1f} mm Luft). 4. Oberholme '
             'von oben aufsetzen, ihre Spulennuten nehmen den oberen Schenkel auf, verschrauben. 5. Dach von '
             'hinten über den Steg schieben ({:.0f} mm Luft, Dichtband). 6. Heckbrett, Führungen, Dachleisten. '
             'Platten tauschen weiter von hinten durch den Rahmen. Die Spule ausbauen nur durch Zerlegen '
             '(Dachleisten, Dach, Oberholme, Heckbrett ab, Seitenwände nach hinten heraus)'.format(
                 ok(durch >= 0.5 and mm('dach_z0 - sr_z2') >= 0.5), durch, mm('dach_z0 - sr_z2')))
    # Spulenenden
    zul = zuleitung_laenge(b)
    h.append('{}Kabel: Kabelkanäle durchgehend, die Kabel von B wieder im Kanal. Anfang und Ende der Wicklung '
             'verlassen den Kanal {} am Schenkel {:.0f} mm hoch (vor dem Vergießen verdrillen), laufen in der '
             'Vertiefung unter dem Oberholm nach außen und von unten durch eine Kerbe in den Kabelkanal: dort auf '
             'verdrillte Litze löten (Schrumpfschlauch), Zuleitung bis zum Leser ca. {:.0f} mm, eingebaut '
             'abgleichen'.format(ok(mm('sr_ende_ab') >= 4 and mm('sr_ende_z') > mm('sr_zm')),
                                 'rechts' if NS_ENDEN_SEITE < 0 else 'links', mm('sr_ende_z'), zul))
    # Metall und Elektronik bei der Spule
    z_tief = mm('dl_z1 - spax_l_leiste')
    dach = min(abstand_wicklung(b, x * 10, y * 10, z_tief, mm('dl_z1'))
               for x, y in schraubbild(b)['dachleiste']) - mm('spax_d / 2')
    steck = mm('innen_l + span_d - ns_x')
    h.append('{}Metall bei der Spule: nächste Schraube einer Dachleiste {:.0f} mm von der Wicklung, Steckbolzen der '
             'hinteren Tür {:.0f} mm. Schrauben in Spulennähe aus Edelstahl A2. Kein Stahl im Napf (Kunststoff oder '
             'Keramik)'.format(ok(dach >= 10), dach, steck))
    ebene = mm('ns_x')
    oben_g = mm('geh_z1 + deckel_d')
    geh = max(spulenfeld(b, mm('geh_x1'), y, z) for y in (-mm('geh_y'), 0.0, mm('geh_y'))
              for z in (mm('geh_z0'), (mm('geh_z0') + oben_g) / 2, oben_g))
    mag = spulenfeld(b, mm('mag_x0 + mag_l'), 0.0, mm('stift_z'))
    akku = spulenfeld(b, *akku_punkt(b))
    h.append('{}Elektronik weit weg von der Spule (Gehäuse und Hubmagnet vorn): Gehäuse {:.0f} mm vor der '
             'Spulenebene, Feld dort höchstens {:.1f} % der Spulenmitte, Hubmagnet {:.0f} mm ({:.1f} %), NP-F-Akku '
             '({:.1f} %). Grenze 5 %'.format(
                 ok(max(geh, mag, akku) <= 0.05), ebene - mm('geh_x1'), 100 * geh,
                 ebene - mm('mag_x0 + mag_l'), 100 * mag, 100 * akku))
    yb = mm('sh_y0 + ls_rohr_l')
    fb = spulenfeld(b, mm('ls_x'), yb, mm('ls_z'))
    h.append('Lichtschranke B {:.0f} mm hinter der Spulenebene, ihre Bauteile liegen im Feld ({:.0f} % der '
             'Spulenmitte): B bei laufendem Leser prüfen (docs/06). Napf bis Heckbrett {:.0f} mm, Lichtschranke A '
             '{:.0f} mm hinter dem Stirnbrett'.format(mm('ls_x - ns_x'), 100 * fb,
                                                      mm('innen_l - napf_x - napf_d / 2'), mm('ls_a_x')))
    masse = napfspule_masse(b)
    gross = max(l for n, l, _, _ in masse if 'Abdeckung' not in n)

    def bis(lage_x):
        m = [d for d in masse if '_{}_'.format(lage_x) in d[0]]
        return max(d[1] for d in m), max(d[2] for d in m), max(d[3] for d in m)

    h.append('{}Druckteile Napfspule (PETG oder ASA): 8 Rahmenecken, vorn bis {:.0f} x {:.0f} x {:.1f} mm, hinten '
             'bis {:.0f} x {:.0f} x {:.1f} mm, größtes Maß {:.0f} mm, dazu {} Steckstifte. Die vordere Lage mit der '
             'Vorderseite auf das Druckbett, die hintere seit Rev. 37 mit der Rückseite (ihre Rippe liegt hinten), '
             'beide ohne Stützen und ohne Überhang: Schwalbenschwänze und Stiftlöcher stehen senkrecht, vorn liegen '
             'Rippe und Fase am Steg unten, Feder und Klebezunge oben; hinten liegen Rippe und Fase unten, die Nut '
             'für die Feder ist oben offen. Seit Rev. 38 vorn die Senkung der Schraube unten (Stufen von 45°, seit '
             'Rev. 39 über einer Bohrung Ø 6 von 4 mm), hinten '
             'die Tasche der Mutter unten mit zwei Brückenschichten (die einzigen Brücken, 5,8 mm). Dazu die '
             'Bohrlehre_Wickelrahmen (mit der Oberseite auf dem Bett, Zapfen oben). In jeder Schicht eine Insel; an den oberen vorderen Ecken ab {:.1f} mm '
             'Höhe zwei (Zunge an der Seite, Steg): Fäden spannen sich dort innen über die Ecke, nie über den Kanal, '
             'vor dem Kleben abziehen. Stifte liegend auf einer Fläche drucken (zwei Wände, 100 % Füllung). '
             'pruefen.py prüft den Überhang'.format(
                 ok(gross <= BAURAUM_MM - 6), *(bis('vorn') + bis('hinten')), gross, len(sr_stifte(b)),
                 mm('sr_feder_h + sr_kx1 - sr_x0')))
    # Abdeckstreifen (Rev. 34)
    lang = {n.rsplit('_', 1)[1]: l for n, l, _, _ in masse if 'Abdeckung' in n}
    ende = 'rechts' if NS_ENDEN_SEITE < 0 else 'links'
    andere = 'links' if ende == 'rechts' else 'rechts'
    luft_draht = mm('sr_y - sr_abd_rippe - nw_ya')
    h.append('{}Abdeckstreifen (Rev. 34): je Seitenschenkel einer, {:.1f} mm breit (die ganze Außenseite), {:.1f} '
             'mm dick, {} {:.0f} mm lang, {} {:.0f} mm (endet {:.0f} mm unter den Spulenenden). Eine Rippe {:.1f} x '
             '{:.1f} mm greift in den Kanal und richtet ihn aus (je Seite {:.1f} mm Luft, {:.1f} mm über dem '
             'Platz der Wicklung). Er sitzt außen in der Vertiefung, {:.1f} mm über dem Boden bis {:.1f} mm unter '
             'dem Oberholm: Unterkante {:.1f} mm über der Unterkante des Rahmens anzeichnen. Nach dem letzten '
             'Messen den Kanal mit Silikon füllen, den Streifen mit der Rippe hineindrücken, mit Klebeband halten '
             '(seit Rev. 42 hält ihn danach der Klotz der Seitenschraube), herausgedrücktes Silikon abziehen. Unten deckt die Bodennut den Kanal ab, oben die Oberholmnut, am '
             'Steg das Dach. Er liegt zwischen den Rippen der beiden Lagen (vorn {:.1f}, hinten {:.1f} mm Luft, seit '
             'Rev. 37 hat auch die hintere Lage eine). Flach drucken, Außenseite auf '
             'dem Bett, Rippe oben, ohne Stützen'.format(
                 ok(mm('sr_abd_spiel') > 0 and luft_draht >= 0.3 and mm('sr_ende_z - sr_abd_ze') >= 2
                    and max(lang.values()) <= BAURAUM_MM - 6 and mm('aussen_y - sr_ry') >= 1 - 1e-6
                    and mm('sr_wx0 - sr_rx1') > 0 and mm('sr_rx2 - sr_wx1') > 0),
                 mm('sr_wx1 - sr_wx0'), mm('sr_abd_d'), andere, lang[andere], ende, lang[ende], mm('sr_abd_ende'),
                 mm('ns_t - 2 * sr_abd_spiel'), mm('sr_abd_rippe'), mm('sr_abd_spiel'), luft_draht,
                 mm('sr_abd_z0'), mm('holm_z0 - sr_abd_z1'), mm('sr_abd_z0 - sr_z0'), mm('sr_wx0 - sr_rx1'),
                 mm('sr_rx2 - sr_wx1')))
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
             'bestromen, damit der Stift erst nach der Tür zurückkommt'.format(
                 fall, math.sqrt(2 * fall / 1000.0 / G)))

    # Riegel
    sperr = mm('stift_z - stift_d / 2 - anschlag_z - tuer_h')
    h.append('{}Aushebelsicherung: Tür zu, Luft Türoberkante bis Riegelstift {:.1f} mm'.format(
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
    h.append('{}Hubmagnet liegt auf dem Dach hinter dem Stirnbrett (Halter {:.0f} bis {:.0f} mm), '
             'vorn ragt nur die Stiftspitze {:.0f} mm vor die Tür. Vorderste Stelle der Falle: '
             'Boden bei {:.0f} mm'.format(
                 ok(mm('stift_spitze') >= mm('x_vorn')), 0, mm('halter_x1'), mm('stift_vor'),
                 mm('x_vorn')))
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
    h.append('Holz steht {:.1f} mm über die Seitenwände (dort stecken die Abdeckungen der Lichtschranken, die '
             'Kabel von B laufen dort hinter dem Wickelrahmen durch), Dach {:.0f} mm von den Außenkanten eingerückt. Seitenwände und Dach ohne Schrauben, ringsum in '
             'Nuten'.format(mm('aussen_y - pg_aussen'), mm('dach_einzug')))
    h += hinweise_dach(b)

    # Chip-Leser: Napfspule (Rev. 28)
    h += hinweise_napfspule(b)

    # Druckteile
    h += hinweise_fuehrung(b)
    h.append('Magnethalter {:.0f} x {:.0f} x {:.0f} mm (PETG)'.format(
        mm('halter_x1'), mm('2 * halter_y'), mm('stift_z + mag_h / 2 + halter_oben - halter_z0')))
    xs, _ = lueft_raster(b)
    frei = min(x * 10 for x in xs) - mm('lueft_d / 2') - mm('halter_x1')
    h.append('{}Magnethalter endet {:.1f} mm vor der ersten Lochspalte im Dach'.format(ok(frei >= 0), frei))

    h.append('Mechanik bewegen (Ändern -> Parameter): tuer_unten = anschlag_z schließt die Tür, '
             'riegel_zug = riegel_hub zieht den Stift.')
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
             '(je Abschnitt {}), Magnethalter 2 x Ø {:.1f}, Boden 4 x Ø {:.1f} (unten ansenken). '
             'Dach und Seitenwände keine. Bohrplan in docs/07'.format(
                 len(s['dachleiste']), mm('schraube_loch'), len(s['fuehrung_z']), mm('schraube_loch'),
                 '/'.join(str(len(zs)) for zs in s['fuehrung_abschnitte']),
                 mm('schraube_loch'), mm('schraube_loch')))
    # Bodenschrauben: außen neben der Seitenwandnut (Lage seit Rev. 23), Abstand zur
    # Außenkante und zur Seitenwandnut
    by = mm('boden_schraube_y')
    zur_kante, zur_nut = mm('aussen_y') - by, by - mm('nut_y1')
    tief_b = mm('spax_l_boden - span_d')
    h.append('{}Boden in Stirn- und Heckbrett: je Seite eine Spax {:.0f} x {:.0f} von unten bei y = ±{:.0f} mm, '
             '{:.0f} mm in die Kante (vorbohren Ø {:.1f}). Achse {:.1f} mm von der Außenkante, {:.1f} mm von der '
             'Seitenwandnut'.format(
                 ok(zur_kante >= 2 * mm('spax_d') and zur_nut >= mm('schraube_loch') and tief_b >= 20),
                 mm('spax_d'), mm('spax_l_boden'), by, tief_b, mm('vorbohr_kante'), zur_kante, zur_nut))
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
            doc.name = '{}_r{}{}'.format(SKRIPT_NAME, REVISION, '_Testbox' if TESTBOX else '')   # rein kosmetisch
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
        wickelrahmen_bauen(b)
        gehaeuse_bauen(b)
        kamera_bauen(b)
        lesemodul_bauen(b)
        kabelkanal_bauen(b)
        ls_abdeckungen_bauen(b)
        bohrlehre_wickelrahmen(b)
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
