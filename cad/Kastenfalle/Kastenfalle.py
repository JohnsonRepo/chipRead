# Kastenfalle.py – erstes Mechanik-Modell der eigenen Kastenfalle
#
# Erzeugt ein neues Dokument. Jedes Teil ist eine eigene Komponente mit genau
# einem Körper und lässt sich einzeln als STEP exportieren (STEP_EXPORT unten
# oder in Fusion). Die Teile liegen in Gruppen (Komponenten im Browser):
#   - Geruest_Spanplatte: Boden, Stirnbrett, Heckbrett und zwei Oberholme
#     an den oberen Längskanten. Stirn- und Heckbrett haben unten je eine
#     Türöffnung und reichen nach oben weiter. Dort führen sie die angehobene
#     Tür.
#   - Polycarbonat, ins Gerüst eingenutet: Die Seitenwände stecken ringsum in
#     Nuten (Boden, Stirnbrett, Heckbrett, Oberholm) und brauchen keine
#     Schrauben. Das Dach liegt eingerückt auf den Oberholmen, steckt vorn und
#     hinten in einer Nut und ist in die Oberholme geschraubt. Das
#     Holz steht überall über das Polycarbonat, Stöße beim Tragen treffen
#     zuerst das Holz. Dach und Seitenwände haben kleine Lüftungslöcher. Dazu
#     zwei Türen, je eine einzelne Polycarbonatplatte: vorn die Falltür, hinten
#     eine gleiche Tür zum Herausholen der Katze, per Hand mit zwei
#     Steckbolzen verriegelt.
#   - Druckteile (PETG): je Tür zwei Führungsschienen mit Schlitz, je Seite in
#     Abschnitte geteilt, die auf den A1 passen, der Magnethalter auf dem
#     Dach, das Elektronikgehäuse mit Deckel und Klappe auf zwei Füßen, die
#     Kamerahaube darunter, das Lesemodul-Gehäuse mit Deckel am linken
#     Oberholm, die Antennenhauben für Dachantenne und, ohne Bodenspule,
#     Seitenantenne (Stufe 1)
#     bzw. die Spulenhalter der Rahmenspule und zwei Kufen (Stufe 2), die
#     Abdeckungen der Lichtschranken und die Bohrlehren (PLA, ausgeblendet).
#   - Kaufteile: Riegelstift (Stahl), zwei Steckbolzen (Stahl), Scharnierstift.
#   - Elektronik: REF_-Platzhalter der Schaltung aus docs/10 (Akku, Akkuplatte,
#     HAT, Pi, Lochrasterplatine mit ESP32, Wandler, Funkempfänger,
#     LTE-Antenne, Taster, Kippschalter, Kamera, IR-Strahler, Lesemodule,
#     Kabelkanäle).
#   - Referenz: Hubmagnet als Platzhalter und die REF_-Teile für den
#     Chip-Leser (docs/08): Futternapf, die Antenne nach STUFE (unten), Sender
#     und Empfänger der Lichtschranken T (Tür), A (Eingang) und B (Napf) in
#     ihren Abdeckungen außen an beiden Seitenwänden.
#     Stufe 1: Dachantenne (100 x 100 mm, außen, mit Haube) und nach
#     BODENSPULE entweder die Bodenspule (Ringspule in einer Kreisnut in der
#     Unterseite des Bodens, vor dem Napf; die Seitenantenne ist dann
#     ausgeblendet) oder die Seitenantenne links (100 x 100 mm, in der
#     Vertiefung zwischen den Holzteilen, mit Haube).
#     Stufe 2: die Wicklung der Rahmenspule um den Kasten.
#     Ausgeblendet: die Ring-Antenne innen (entfällt).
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
#   AUTO/FUNK. Es steht auf zwei Füßen über den Oberholmen, geh_luft über dem
#   Dach, kein Teil deckt ein Lüftungsloch zu. Die Füße sind durch vorhandene
#   Dachlöcher in die Oberholme geschraubt, das Gehäuse zusätzlich ins
#   Stirnbrett. Darunter sitzen der Magnethalter und die Kamerahaube direkt
#   hinter dem Stirnbrett: Die Kamera (Arducam B0423, Rev. 18) blickt schräg
#   nach hinten durch das Dach in die Falle, die Dachlöcher unter der Haube
#   entfallen. Die Lesemodule sitzen in einem eigenen Gehäuse am linken
#   Oberholm neben den Antennen.
#
# Antenne (STUFE unten, Rev. 16): Stufe 1 baut die Dachantenne mit Haube und
#   nach BODENSPULE (Rev. 19) die Bodenspule im Boden oder die Seitenantenne
#   mit Haube, Stufe 2 die Rahmenspule in einem Ring aus Spulenhaltern um
#   den Kasten und zwei Kufen unter dem Boden. Welche es wird, ist noch offen
#   (docs/08, nach der Messung).
#
# Koordinaten: x = Länge (Innenseite Stirnbrett bei 0, Heckbrett bei +x),
# y = Breite (Mitte 0, +y = links, von der Tür aus gesehen), z = Höhe
# (Bodenoberseite = 0).
#
# Mechanik bewegen, unter Ändern -> Parameter:
#   tuer_unten  Türunterkante über Boden: 0 mm = zu, tuer_offen_unten = gespannt
#   riegel_zug  0 mm = Stift ausgefahren, riegel_hub = vom Magneten gezogen
#   tuer_hinten_unten, steck_z  hintere Tür und Steckbolzen (zu / offen halten)
# Alle Maße sind User-Parameter und bauen das Modell live um. Ausnahmen: Die
# Lüftungslöcher, die geneigte Kamera und die Schrauben unter den Füßen, dem
# Lesemodul-Gehäuse und dem Querträger der Antennenhaube werden beim
# Skriptlauf gesetzt, nach Änderungen neu ausführen.
#
# Daneben gehört die gleichnamige .manifest-Datei.

import adsk.core, adsk.fusion, traceback, math, os

SKRIPT_NAME = 'Kastenfalle'   # = Dateiname des Skripts
REVISION = 22                 # bei jeder Änderung hochzählen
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

BAURAUM_MM = 256.0            # Bambu Lab A1
EPS = 1e-6                    # cm
G = 9.81                      # m/s²
ALPHA_PC = 65e-6              # Wärmedehnung Polycarbonat, 1/K

# Antenne des Chip-Lesers (docs/08, noch offen, nach der Messung entscheiden):
#   1 = Dachantenne (100 x 100 mm) mit Antennenhaube (Rev. 14), dazu nach
#       BODENSPULE die Bodenspule oder die Seitenantenne links mit Haube
#   2 = Rahmenspule um den Kasten in Spulenhaltern, dazu zwei Kufen unter dem
#       Boden (Rev. 16)
# Beide schließen sich aus. Nach dem Umstellen das Skript neu ausführen.
STUFE = 1
# Nur Stufe 1: True = Bodenspule in der Unterseite des Bodens (Vorgabe
# 12.11.2026: Antenne in den Boden fräsen), die Seitenantenne bleibt
# ausgeblendet als Alternative, ihre Haube entfällt. False = Seitenantenne
# links mit Haube wie bis Rev. 18 (sim/vergleich.py --kasten und --boden).
BODENSPULE = True

# STEP-Export: True schreibt je Teil eine Datei (Dateiname = Teilname) und die
# ganze Falle nach EXPORT_ORDNER. Die REF_-Platzhalter bekommen keine eigene Datei.
STEP_EXPORT = False
EXPORT_ORDNER = os.path.expanduser('~/Desktop/FusionExport/' + SKRIPT_NAME
                                   + ('' if STUFE == 1 else '_Stufe2'))

# Gliederung im Browser: Gruppe -> Teile. Jedes Teil ist eine Komponente mit
# genau einem Körper. Einträge mit '_' am Ende sind Präfixe.
ELEKTRONIK_REF = ['REF_Akku_NPF', 'REF_Akkuplatte', 'REF_HAT_SIM7600', 'REF_Pi_Zero',
                  'REF_Lochraster', 'REF_ESP32_Board', 'REF_Wandler_5V', 'REF_Funkempfaenger',
                  'REF_LTE_Antenne', 'REF_Taster', 'REF_Kippschalter', 'REF_Kamera',
                  'REF_IR_LED_links', 'REF_IR_LED_rechts', 'REF_Lesemodul_1', 'REF_Lesemodul_2',
                  'REF_Kabelkanal_']
GRUPPEN = [
    ('Geruest_Spanplatte', ['Boden', 'Stirnbrett', 'Heckbrett', 'Oberholm_']),
    ('Polycarbonat',       ['Dach', 'Seitenwand_', 'Tuer', 'Tuer_hinten']),
    ('Druckteile',         ['Fuehrung_', 'Magnethalter', 'Gehaeuse_', 'Deckel_', 'Klappe_',
                            'Fuss_', 'Kamerahaube', 'Antennenhaube_', 'Spulenhalter_', 'Kufe_',
                            'Abdeckung_LS_', 'Bohrlehre_']),
    ('Kaufteile',          ['Riegelstift', 'Steckbolzen_', 'Scharnierstift']),
    ('Elektronik',         ELEKTRONIK_REF),
    ('Referenz',           ['REF_']),
]

# (Name, Ausdruck, Einheit, Kommentar). Kaufteilmaße sind Annahmen, bis das
# Teil gewählt und gemessen ist.
PARAMETER = [
    ('spiel_gleit', '0.2 mm', 'mm', 'Gleitpassung, diametral (Riegelstift im Magnethalter)'),
    # Innenraum (Vorgabe)
    ('innen_l', '750 mm', 'mm', 'Innenlänge, Stirnbrett bis Heckbrett'),
    ('innen_b', '250 mm', 'mm', 'Innenbreite zwischen den Seitenwänden'),
    ('innen_h', '250 mm', 'mm', 'Innenhöhe, Boden bis Dach'),
    # Plattenmaterial
    ('span_d', '19 mm', 'mm', 'Spanplatte (16 oder 19 mm; für Schrauben in die Kante besser 19)'),
    ('pg_d',   '4 mm',  'mm', 'Polymerglas Seitenwände (Polycarbonat)'),
    ('dach_d', 'pg_d',  'mm', 'Dach (Polycarbonat)'),
    # Nuten für das Polycarbonat (in Plattenflächen, nie in Spanplattenkanten)
    ('nut_t',       '8 mm',   'mm', 'Nuttiefe'),
    ('nut_spiel',   '1 mm',   'mm', 'Nut breiter als die Platte (Nutbreite = Plattendicke + nut_spiel)'),
    ('nut_luft',    '1.5 mm', 'mm', 'Luft am Nutgrund je Seite, Wärmedehnung des Polycarbonats'),
    ('nut_wand',    '12 mm',  'mm', 'Holz außen neben der Nut: so weit steht das Holz über'),
    ('holm_b',      '44 mm',  'mm', 'Oberholm quer (Spanplattenstreifen, außen bündig)'),
    ('holm_h',      'span_d', 'mm', 'Oberholm hoch'),
    ('dach_einzug', '10 mm',  'mm', 'Dach endet so weit vor den Außenkanten (Kantenschutz)'),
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
    ('fuehr_schraub_rand', '20 mm', 'mm', 'erste Schraube vom Ende eines Abschnitts'),
    ('fuehr_stoss_rand', '5 mm',  'mm', 'Stoß zweier Abschnitte mindestens so weit vom Rand eines Lochs'),
    ('boden_vor',       '6 mm',   'mm', 'Boden ragt so weit vor die Führung. Keine Schwelle: Scherstelle für den Schwanz'),
    ('spalt_unten', '25 mm',  'mm', 'Tür zu: so viel bleibt unter ihr frei (Anschlag in der Führung). Nichts wird eingeklemmt, ISO 13854 Finger: 25 mm'),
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
    ('halter_luft',      '1 mm',   'mm', 'Magnethalter schwebt so weit über dem Dach'),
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
    ('spax_l_dach',  '20 mm',  'mm', 'Spax-Länge Dach in die Oberholme (nur holm_h dick)'),
    ('spax_l_boden', '50 mm',  'mm', 'Spax-Länge Boden von unten in Stirn- und Heckbrett (Senkkopf)'),
    ('boden_schraube_y', '106 mm', 'mm', 'Bodenschrauben (y): in der Wange zwischen Türöffnung und Führungsschraube'),
    ('vorbohr_kante', '2.5 mm', 'mm', 'Vorbohrung in der Spanplattenkante'),
    ('pg_loch',      '7 mm',   'mm', 'Schraubloch im Polycarbonat, Luft für die Wärmedehnung (Stufenbohrer)'),
    ('scheibe_d',    '15 mm',  'mm', 'Karosseriescheibe 4,3 x 15 unter dem Kopf'),
    ('schraub_abst', '150 mm', 'mm', 'größter Schraubenabstand'),
    ('schraub_rand', '30 mm',  'mm', 'erste Schraube vom Ende des Trägers'),
    ('mag_l',            '30 mm',  'mm', 'Hubmagnet Länge in Stiftrichtung (Platzhalter)'),
    ('mag_b',            '20 mm',  'mm', 'Hubmagnet Breite (Platzhalter)'),
    ('mag_h',            '16 mm',  'mm', 'Hubmagnet Höhe (Platzhalter)'),
    # Chip-Leser, nur Referenz. Napf und Ring wie docs/05, der Ring entfällt (docs/08)
    ('napf_d',        '120 mm', 'mm', 'Futternapf Ø (Kunststoff oder Keramik, kein Metall)'),
    ('napf_h',        '45 mm',  'mm', 'Futternapf Höhe'),
    ('napf_abst',     '70 mm',  'mm', 'Napfmitte vor dem Heckbrett (Annahme der Simulation)'),
    ('ring_di',       '190 mm', 'mm', 'Ring-Antenne innen Ø (18–20 cm)'),
    ('ring_w',        '12 mm',  'mm', 'Ringrahmen radial'),
    ('ring_t',        '15 mm',  'mm', 'Ringrahmen in Laufrichtung'),
    ('ring_vor_napf', '75 mm',  'mm', 'Ringebene vor der Napfmitte (5–8 cm)'),
    ('ring_boden',    '5 mm',   'mm', 'Ring-Unterkante über Boden'),
    # Bodenspule (docs/08): Ringspule in einer Kreisnut in der Unterseite des Bodens
    ('spule_d',        '160 mm', 'mm', 'Bodenspule: Ø der Nutmitte (Fräszirkel: Radius spule_d / 2 bis Fräsermitte)'),
    ('spule_vor_napf', '40 mm',  'mm', 'Bodenspule: Mitte vor der Napfmitte (sim/vergleich.py --boden)'),
    ('spule_nut_b',    '5 mm',   'mm', 'Bodenspule: Nutbreite, gleicher Fräser wie die Nuten für das Polycarbonat'),
    ('spule_rest',     '6 mm',   'mm', 'Bodenspule: Restdicke des Bodens über der Kreisnut'),
    ('spule_zul_t',    '6 mm',   'mm', 'Bodenspule: Tiefe der Zuleitungsnut (kreuzt unter der Seitenwandnut)'),
    ('spule_draht',    '3 mm',   'mm', 'Bodenspule: Wickelbündel am Nutgrund (Platzhalter, ca. 39 Wdg. 0,3 mm)'),
    # Antennen außen (docs/08), Lage aus der Simulation
    ('ant_a',          '100 mm', 'mm', 'Antenne Kantenlänge (vorhandene Antennen 100 x 100)'),
    ('ant_w',          '6 mm',   'mm', 'Antenne Wickelbreite (Platzhalter, messen)'),
    ('ant_d',          '3 mm',   'mm', 'Antenne Dicke (Platzhalter, messen)'),
    ('ant_x',          '500 mm', 'mm', 'Mitte Dach- und Seitenantenne hinter dem Stirnbrett'),
    ('ant_dach_abst',  '5 mm',   'mm', 'Dachantenne auf Abstandshaltern: Lüftungslöcher bleiben frei'),
    ('ant_seite_z',    '120 mm', 'mm', 'Mitte Seitenantenne über Boden (zwischen den Lochreihen)'),
    ('ant_seite_abst', '2 mm',   'mm', 'Luft Seitenantenne bis Seitenwand'),
    ('rahmen_x',       '525 mm', 'mm', 'Stufe 2: Rahmenspule um den Kasten, zwischen zwei Lochspalten'),
    ('rahmen_t',       '3 mm',   'mm', 'Stufe 2: Wickelraum längs (x), Nut im Spulenhalter'),
    ('rahmen_w',       '3 mm',   'mm', 'Stufe 2: Wickelraum quer zur Kastenwand (25 Wdg. 0,3 mm: ca. 2 mm² Draht)'),
    ('rahmen_abst',    '2 mm',   'mm', 'Stufe 2: Kasten bis Wicklung (Luft und Innenwand des Spulenhalters)'),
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
    ('fuss_x0',         '5 mm',    'mm', 'Füße vorn (x)'),
    ('fuss_steg',       '10 mm',   'mm', 'Fuß: Boden unter dem Schraubenkopf (Spax durch Fuß und Dach in den Oberholm)'),
    ('fuss_senk',       '10 mm',   'mm', 'Fuß: Senkung für Schraubenkopf und Bit'),
    ('spax_l_fuss',     '30 mm',   'mm', 'Spax-Länge Fuß in den Oberholm (ersetzt dort die Dachschraube 4 x 20)'),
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
    # Kamerahaube unter dem Gehäuse (Rev. 18: Arducam B0423 mit IMX462, hochkant;
    # IR-LEDs 940 nm). Kameramaße sind Platzhalter, bis die Kamera da ist.
    ('kam_x0',          '1 mm',    'mm', 'Kamerahaube vorn (x), hinter dem Stirnbrett'),
    ('kam_x1',          '72 mm',   'mm', 'Kamerahaube hinten (x); die Dachlöcher unter ihr entfallen'),
    ('kam_y1',          '-26 mm',  'mm', 'Kamerahaube zur Mitte hin (y), neben dem Magnethalter'),
    ('kam_fach',        '42 mm',   'mm', 'Kamerafach quer: Platine und Spalt für das Flachbandkabel'),
    ('ir_fach',         '10 mm',   'mm', 'IR-Fach quer, je eins links und rechts der Kamera'),
    ('kam_wand',        '2 mm',    'mm', 'Wände der Kamerahaube, bis aufs Dach: keine Spiegelung der IR-LEDs'),
    ('kam_deckel',      '8 mm',    'mm', 'Kopfplatte der Kamerahaube (Gewindeeinsätze M3)'),
    ('kam_dicht',       '2 mm',    'mm', 'Spalt Kamerahaube–Dach für Moosgummi gegen Streulicht'),
    ('kam_neigung',     '45 deg',  'deg', 'Kamera und IR-Strahler nach hinten geneigt (0 = senkrecht nach unten); Lage beim Skriptlauf fest'),
    ('kam_ox',          '41 mm',   'mm', 'Mitte der Objektivfront (x): weiter vorn sieht die Kamera weiter nach hinten'),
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
    # Lesemodul-Gehäuse am linken Oberholm, neben Dach- und Seitenantenne
    ('lm_x0',           '396 mm',  'mm', 'Lesemodul-Gehäuse vorn (x); die Dachschraube bei 444 mm hält es'),
    ('lm_l',            '96 mm',   'mm', 'Lesemodul-Gehäuse längs: zwei Module, dazwischen der Schraubensockel'),
    ('lm_h',            '24 mm',   'mm', 'Lesemodul-Gehäuse hoch, ohne Deckel'),
    ('lm_wand',         '3 mm',    'mm', 'Wand, Boden und Deckel Lesemodul-Gehäuse'),
    ('lm_lasche',       '8 mm',    'mm', 'Laschen an den Stirnseiten für die Deckelschrauben'),
    ('lm_sockel_d',     '14 mm',   'mm', 'Sockel um die Dachschraube'),
    ('lm_sockel_h',     '2 mm',    'mm', 'Sockel über dem Boden: Spax 4 x 25 statt 4 x 20'),
    ('lm_kabel_loch',   '8 mm',    'mm', 'Kabeldurchführung (PG7 oder Tülle)'),
    ('mod_l',           '36 mm',   'mm', 'Lesemodul lang (Platzhalter, Typ unbekannt; WL-134 35 x 36)'),
    ('mod_b',           '36 mm',   'mm', 'Lesemodul breit (Platzhalter)'),
    ('mod_h',           '12 mm',   'mm', 'Lesemodul hoch (Platzhalter)'),
    # Türschranke T und Kabelkanäle
    ('ls_t_x',          '25 mm',   'mm', 'Türschranke T hinter dem Stirnbrett (docs/10: 3–5 cm hinter der geschlossenen Tür)'),
    ('ls_t_z',          '80 mm',   'mm', 'Türschranke T über Boden (docs/10: 5–10 cm)'),
    ('kanal_b',         '15 mm',   'mm', 'Kabelkanal hoch (selbstklebend, außen an den Oberholmen)'),
    ('kanal_t',         '12 mm',   'mm', 'Kabelkanal tief'),
    # Antennenhauben (Rev. 14): halten und schützen Dach- und Seitenantenne (Stufe 1)
    ('ah_luft',         '0.5 mm',  'mm', 'Luft um die Wicklung in den Antennenhauben'),
    ('ah_wand',         '2 mm',    'mm', 'Antennenhaube Dach: Wände des Rahmens'),
    ('ah_deckel',       '2 mm',    'mm', 'Antennenhaube Dach: Deckfläche über der Nut'),
    ('ah_unten',        '1 mm',    'mm', 'Antennenhaube Dach: Wände reichen so weit unter die Wicklung'),
    ('ah_arm_b',        '12 mm',   'mm', 'Antennenhaube Dach: Arme zum Querträger, breit'),
    ('ah_arm_y',        '21 mm',   'mm', 'Antennenhaube Dach: Arme, Mitte (|y|)'),
    ('ah_traeger_b',    '24 mm',   'mm', 'Antennenhaube Dach: Querträger längs (x), liegt zwischen zwei Lochspalten'),
    ('ah_traeger_h',    '12 mm',   'mm', 'Antennenhaube Dach: Querträger hoch'),
    ('ah_traeger_steg', '6 mm',    'mm', 'Antennenhaube Dach: Querträger unter dem Schraubenkopf (Spax 4 x 25)'),
    ('ah_stuetze_d',    '8 mm',    'mm', 'Antennenhaube Dach: Stützen vorn, Ø'),
    ('ah_stuetze_y',    '20 mm',   'mm', 'Antennenhaube Dach: Stützen (|y|), zwischen den Lochreihen'),
    ('ah_kanal_b',      '12 mm',   'mm', 'Antennenhaube Dach: Kabelarm zum Lesemodul-Gehäuse, breit'),
    ('sh_rand',         '6 mm',    'mm', 'Antennenhaube Seite: Rand um die Antenne'),
    ('sh_d',            '3 mm',    'mm', 'Antennenhaube Seite: Rückwand außen'),
    ('sh_spalt',        '0.5 mm',  'mm', 'Antennenhaube Seite: Luft zur Seitenwand'),
    ('sh_auflage',      '8 mm',    'mm', 'Antennenhaube Seite: Auflagen in den Ecken hinter der Antenne'),
    ('sh_strebe_b',     '10 mm',   'mm', 'Antennenhaube Seite: Streben breit'),
    ('sh_strebe_x',     '35 mm',   'mm', 'Antennenhaube Seite: Streben neben der Antennenmitte (x), zwischen den Lochspalten'),
    ('sh_klemm',        '1 mm',    'mm', 'Antennenhaube Seite: Luft an den Strebenenden für Moosgummi'),
    # Abdeckungen der Lichtschranken (Rev. 15), Wandseite und Klemmung wie sh_*
    ('lsh_b',           '24 mm',   'mm', 'Abdeckung Lichtschranke: Gehäuse um das Röhrchen, breit und hoch'),
    ('lsh_hinten',      '4 mm',    'mm', 'Abdeckung Lichtschranke: Raum hinter dem Bauteil für Beinchen und Kabel'),
    ('lsh_wand',        '3 mm',    'mm', 'Abdeckung Lichtschranke: Rückwand'),
    ('lsh_spiel',       '0.4 mm',  'mm', 'Abdeckung Lichtschranke: Bauteil in der Fassung (Montagespiel)'),
    ('lsh_strebe_b',    '10 mm',   'mm', 'Abdeckung Lichtschranke: Strebe breit'),
    ('lsh_kabel',       '4 mm',    'mm', 'Abdeckung Lichtschranke: Kabelnut breit und tief'),
    # Spulenhalter der Rahmenspule (Rev. 16, Stufe 2): Ring um den Kasten aus vier
    # Trägern mit Nut und vier versetzten Deckeln mit Feder, ohne Schrauben
    ('sp_luft',         '0.5 mm',  'mm', 'Spulenhalter: Luft zum Kasten (Holz und Dach)'),
    ('sp_rueck',        '3 mm',    'mm', 'Spulenhalter: Rückwand vor der Wicklung (x)'),
    ('sp_wand',         '2.5 mm',  'mm', 'Spulenhalter: Außenwand neben der Wicklung'),
    ('sp_feder',        '2 mm',    'mm', 'Spulenhalter: Feder des Deckels, steckt so tief in der Nut über der Wicklung'),
    ('sp_deckel',       '2 mm',    'mm', 'Spulenhalter: Deckel dick'),
    ('sp_feder_spiel',  '0.2 mm',  'mm', 'Spulenhalter: Feder schmaler als die Nut, sie klemmt (zu locker: kleiner)'),
    ('sp_radius',       '2 mm',    'mm', 'Spulenhalter: Biegeradius der Wicklung an den Ecken'),
    ('sp_versatz',      '70 mm',   'mm', 'Spulenhalter: Stöße der Deckel so weit neben denen der Träger'),
    ('sp_kabel_b',      '6 mm',    'mm', 'Spulenhalter: Nut oben in der Zunge für die Kabel von B, breit'),
    ('sp_kabel_h',      '8 mm',    'mm', 'Spulenhalter: Nut für die Kabel von B, hoch'),
    ('sp_kanal_luft',   '15 mm',   'mm', 'Kabelkanal endet so weit vor und hinter dem Spulenhalter (Stufe 2)'),
    ('sp_draht_loch',   '3 mm',    'mm', 'Spulenhalter: Loch für die Spulenenden zum Kabelarm'),
    ('sp_arm_b',        '10 mm',   'mm', 'Spulenhalter: Kabelarm zum Lesemodul-Gehäuse, breit'),
    ('sp_arm_wand',     '2 mm',    'mm', 'Spulenhalter: Kabelarm, Wand'),
    ('sp_arm_luft',     '2 mm',    'mm', 'Spulenhalter: Kabelarm endet so weit vor dem Lesemodul-Gehäuse'),
    # Kufen unter dem Boden (Stufe 2): Die Wicklung unter dem Boden trägt nicht
    ('kufe_x0',         '15 mm',   'mm', 'Kufe vorn ab hier (x), hinter den Bodenschrauben im Stirnbrett; hinten gespiegelt'),
    ('kufe_b',          '30 mm',   'mm', 'Kufe längs (x)'),
    ('kufe_l',          '240 mm',  'mm', 'Kufe quer (y), passt auf den A1'),
    ('kufe_frei',       '2 mm',    'mm', 'Spulenhalter unten so weit über dem Untergrund'),
    ('kufe_steg',       '4 mm',    'mm', 'Kufe: unter dem Schraubenkopf (Spax 4 x 16 von unten in den Boden)'),
]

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
    ('dach_oben',        'innen_h + dach_d',                'Oberseite Dach (z)'),
    ('halter_z0',        'dach_oben + halter_luft',         'Unterseite Magnethalter (z)'),
    ('stift_z',          'halter_z0 + halter_boden + mag_h / 2', 'Riegelachse (z), über dem Dach'),
    ('loch_h',           'stift_z - tuer_offen_unten',      'Riegelloch über der Türunterkante'),
    ('anschlag_z',       'spalt_unten',                     'Anschlag im Schlitz = Türunterkante bei geschlossener Tür (z)'),
    ('tuer_h',           'stift_z - stift_d / 2 - sperr_spalt - anschlag_z',
                         'Türhöhe: zu (auf dem Anschlag) liegt die Oberkante sperr_spalt unter dem Stift'),
    ('portal_h',         'tuer_offen_unten + tuer_h + portal_reserve', 'Oberkante Stirnbrett und Führung (z)'),
    ('pg_aussen',        'innen_b / 2 + pg_d',              'Außenseite Seitenwand (y)'),
    ('nut_y0',           'innen_b / 2 - nut_spiel / 2',     'Nut für die Seitenwand, innen (y)'),
    ('nut_y1',           'pg_aussen + nut_spiel / 2',       'Nut für die Seitenwand, außen (y)'),
    ('aussen_y',         'nut_y1 + nut_wand',               'Außenseite Boden, Stirnbrett, Heckbrett, Oberholme (y)'),
    ('holm_y0',          'aussen_y - holm_b',               'Innenkante Oberholm (y)'),
    ('holm_z0',          'innen_h - holm_h',                'Unterseite Oberholm (z)'),
    ('sw_rand',          'nut_t - nut_luft',                'so tief steckt das Polycarbonat in der Nut'),
    ('sw_z1',            'holm_z0 + sw_rand',               'Oberkante Seitenwand (z), in der Nut des Oberholms'),
    ('dach_y',           'aussen_y - dach_einzug',          'halbe Dachbreite (y)'),
    ('dach_x1',          'innen_l + sw_rand',               'Hinterkante Dach (x), in der Nut des Heckbretts'),
    ('schlitz_y',        'tuer_b / 2 + tuer_seitenluft',    'Schlitzgrund in der Führungsschiene (y)'),
    ('fuehr_y0',         'tuer_b / 2 - fuehr_ueberlapp',    'Innenkante Führungsschiene (y)'),
    ('schraube_y',       '(schlitz_y + nut_y0) / 2',        'Schrauben der Führungsschienen (y), mittig zwischen Schlitz und Seitenwandnut'),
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
    ('ring_x',           'napf_x - ring_vor_napf',          'Ringebene (x)'),
    ('ring_z',           'ring_boden + ring_di / 2 + ring_w', 'Ringmitte (z)'),
    ('spule_x',          'napf_x - spule_vor_napf',         'Mitte der Bodenspule (x)'),
    ('spule_zul_x',      'spule_x + spule_d / 2',           'Zuleitungsnut (x): am hinteren Scheitel der Kreisnut'),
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
    ('fuss_y0',     'holm_y0 + 1 mm',               'Füße innen (|y|), über dem Oberholm'),
    ('fuss_ey',     'fuss_y0 + 9.5 mm',             'Gewindeeinsätze M4 in den Füßen (|y|)'),
    ('sch_x',       'sch_d / 2',                    'Scharnierachse der Klappe (x), über der Vorderwand'),
    ('sch_z',       'geh_z1 + deckel_d / 2',        'Scharnierachse der Klappe (z)'),
    ('magnet_y',    '(akku_y0 + geh_y) / 2',        'Magnet der Klappe (y)'),
    ('kam_y0',      'kam_y1 - 4 * kam_wand - 2 * ir_fach - kam_fach', 'Kamerahaube außen (y)'),
    ('kam_fy0',     'kam_y0 + 2 * kam_wand + ir_fach', 'Kamerafach rechts (y)'),
    ('kam_fy1',     'kam_fy0 + kam_fach',           'Kamerafach links (y)'),
    ('kam_cy',      '(kam_fy0 + kam_fy1) / 2',      'Kamera Mitte (y)'),
    ('ir_y_r',      'kam_y0 + kam_wand + ir_fach / 2', 'IR-Strahler rechts (y)'),
    ('ir_y_l',      'kam_y1 - kam_wand - ir_fach / 2', 'IR-Strahler links (y)'),
    ('kam_z0',      'dach_oben + kam_dicht',        'Unterkante Kamerahaube (z), darunter Moosgummi'),
    ('lm_x1',       'lm_x0 + lm_l',                 'Lesemodul-Gehäuse hinten (x)'),
    ('lm_y0',       'holm_y0 + 1 mm',               'Lesemodul-Gehäuse innen (y), über dem linken Oberholm'),
    ('lm_y1',       'aussen_y',                     'Lesemodul-Gehäuse außen (y), bündig mit dem Oberholm'),
    ('lm_ym',       '(lm_y0 + lm_y1) / 2',          'Lesemodul-Gehäuse Mitte (y)'),
    ('lm_z1',       'dach_oben + lm_h',             'Oberkante Lesemodul-Gehäuse ohne Deckel (z)'),
    ('lm_kabel_z',  'dach_oben + lm_wand + 9 mm',   'Kabeldurchführungen im Lesemodul-Gehäuse (z)'),
    # Antennenhauben (Rev. 14)
    ('ah_innen',    'ant_a / 2 - ant_w - ah_luft',  'Antennenhaube Dach: Nut innen (halbe Kantenlänge)'),
    ('ah_aussen',   'ant_a / 2 + ah_luft',          'Antennenhaube Dach: Nut außen (halbe Kantenlänge)'),
    ('ah_z0',       'dach_oben + ant_dach_abst - ah_unten', 'Antennenhaube Dach: Unterkante (z), schwebt über dem Dach'),
    ('ah_z1',       'dach_oben + ant_dach_abst + ant_d + ah_luft', 'Antennenhaube Dach: Nutgrund (z)'),
    ('ah_z2',       'ah_z1 + ah_deckel',            'Antennenhaube Dach: Oberkante (z)'),
    ('sh_y0',       'pg_aussen + sh_spalt',         'Antennenhaube Seite: Seite zur Wand (y)'),
    ('sh_x0',       'ant_x - ant_a / 2 - sh_rand',  'Antennenhaube Seite: vorn (x)'),
    ('sh_x1',       'ant_x + ant_a / 2 + sh_rand',  'Antennenhaube Seite: hinten (x)'),
    ('sh_z0',       'ant_seite_z - ant_a / 2 - sh_rand', 'Antennenhaube Seite: unten (z)'),
    ('sh_z1',       'ant_seite_z + ant_a / 2 + sh_rand', 'Antennenhaube Seite: oben (z)'),
    # Abdeckungen der Lichtschranken (Rev. 15)
    ('lsh_y_b',     'pg_aussen + ls_rohr_l - ls_bauteil_l', 'Abdeckung Lichtschranke: Anfang der Fassung (|y|)'),
    ('lsh_y_e',     'pg_aussen + ls_rohr_l',        'Abdeckung Lichtschranke: Ende des Bauteils (|y|)'),
    ('lsh_y1',      'lsh_y_e + lsh_hinten + lsh_wand', 'Abdeckung Lichtschranke: Außenseite (|y|)'),
    # Spulenhalter der Rahmenspule (Rev. 16, Stufe 2)
    ('sp_r',        'rahmen_abst + rahmen_w + sp_wand', 'Spulenhalter: Stärke quer zur Kastenwand'),
    ('sp_iy',       'aussen_y + sp_luft',           'Spulenhalter innen (|y|)'),
    ('sp_yi',       'aussen_y + rahmen_abst',       'Wicklung innen (|y|)'),
    ('sp_ya',       'sp_yi + rahmen_w',             'Wicklung außen (|y|)'),
    ('sp_y',        'aussen_y + sp_r',              'Spulenhalter außen (|y|)'),
    ('sp_io',       'dach_oben + sp_luft',          'Spulenhalter oben, Unterseite (z)'),
    ('sp_oi',       'dach_oben + rahmen_abst',      'Wicklung oben, Unterseite (z)'),
    ('sp_oa',       'sp_oi + rahmen_w',             'Wicklung oben, Oberseite (z)'),
    ('sp_z1',       'dach_oben + sp_r',             'Oberkante Spulenhalter (z)'),
    ('sp_iu',       '-span_d - sp_luft',            'Spulenhalter unten, Oberseite (z)'),
    ('sp_ui',       '-span_d - rahmen_abst',        'Wicklung unten, Oberseite (z)'),
    ('sp_ua',       'sp_ui - rahmen_w',             'Wicklung unten, Unterseite (z)'),
    ('sp_z0',       '-span_d - sp_r',               'Unterkante Spulenhalter (z)'),
    ('sp_zm',       '(sp_z0 + sp_z1) / 2',          'Stoß der Träger an den Seiten (z)'),
    ('sp_x0',       'rahmen_x - rahmen_t / 2 - sp_rueck', 'Spulenhalter vorn (x)'),
    ('sp_xn',       'rahmen_x - rahmen_t / 2',      'Nutgrund = Wicklung vorn (x)'),
    ('sp_xf',       'rahmen_x + rahmen_t / 2',      'Wicklung hinten = Unterseite der Feder (x)'),
    ('sp_x1',       'sp_xf + sp_feder',             'Träger hinten = Deckel vorn (x)'),
    ('sp_x2',       'sp_x1 + sp_deckel',            'Spulenhalter hinten (x)'),
    ('sp_arm_y',    'lm_y1 - lm_wand - lm_kabel_loch / 2 - 1.5 mm',
                    'Kabelarm und Spulenenden (y), neben der hinteren Lasche des Lesemodul-Gehäuses'),
    ('kufe_h',      'sp_r + kufe_frei',             'Kufen hoch'),
]

# Stellungen, die von abgeleiteten Größen abhängen (werden zuletzt angelegt).
STELLUNG = [
    ('tuer_hinten_unten', 'spalt_unten',
     'STELLUNG hintere Tür: Unterkante über Boden. spalt_unten = zu, tuer_offen_unten = offen'),
    ('steck_z', 'stift_z',
     'STELLUNG Steckbolzen: stift_z = hintere Tür verriegelt, steck_offen_z = hält die offene Tür'),
    ('tuer_unten', 'tuer_offen_unten',
     'STELLUNG Tür: Unterkante über Boden. spalt_unten = zu (auf dem Anschlag), tuer_offen_unten = gespannt'),
]

# Lichtschranken (Name, x, z): T Türschranke direkt hinter der Tür (docs/10),
# A Eingang (startet die Videoaufnahme), B Napf (löst aus)
LICHTSCHRANKEN = [('T', 'ls_t_x', 'ls_t_z'), ('A', 'ls_a_x', 'ls_z'), ('B', 'ls_x', 'ls_z')]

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
# Schrauben von innen ins Stirnbrett (y), Höhe geh_z1 - stirn_schraube_z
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
                      'Oberholm_links', 'Oberholm_rechts']),
    ('Polycarbonat', ['Dach', 'Seitenwand_links', 'Seitenwand_rechts', 'Tuer', 'Tuer_hinten']),
    ('PETG',         ['Magnethalter',
                      'REF_Ring_Antenne', 'REF_Antenne_Dach', 'REF_Antenne_Seite_links',
                      'REF_Rahmenspule', 'REF_LS_A_links', 'REF_LS_A_rechts',
                      'REF_LS_B_links', 'REF_LS_B_rechts', 'REF_LS_T_links', 'REF_LS_T_rechts']),
    ('Steel',        ['Riegelstift', 'REF_Hubmagnet', 'Steckbolzen_links', 'Steckbolzen_rechts',
                      'Scharnierstift']),
    ('ABS Plastic',  ['REF_Napf']),
    ('Copper',       ['REF_Bodenspule']),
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
                    ('Antennenhaube_', 'PETG'), ('Spulenhalter_', 'PETG'), ('Kufe_', 'PETG'),
                    ('Abdeckung_LS_', 'PETG'), ('REF_', 'ABS Plastic')]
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
    """Spanplatten-Gerüst mit eingenutetem Polycarbonat.
    Boden, Stirnbrett, Heckbrett und Oberholme sind so breit, dass außen neben
    jeder Nut nut_wand Holz bleibt. Die Seitenwände stecken ringsum in Nuten:
    unten im Boden, vorn im Stirnbrett, hinten im Heckbrett, oben im Oberholm.
    Das Dach liegt um dach_einzug eingerückt auf den Oberholmen und steckt
    vorn und hinten in einer Nut. Stirn- und Heckbrett sind gleich: Öffnung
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
        b.quader('Nut_{}_Dach'.format(name), nut0, nut1, '-(dach_y + nut_luft)', 'dach_y + nut_luft',
                 'innen_h - nut_spiel / 2', 'innen_h + dach_d + nut_spiel / 2', WEG, name)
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
             'innen_h', 'innen_h + dach_d', NEU, 'Dach')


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
    den Führungen, darunter bleibt spalt_unten frei: Ein Schwanz oder eine
    Pfote am Boden wird nicht eingeklemmt."""
    n, grenzen = fuehrung_abschnitte(b)
    for ende, tuer, unten in (('vorn', 'Tuer', 'tuer_unten'),
                              ('hinten', 'Tuer_hinten', 'tuer_hinten_unten')):
        namen = fuehrung_namen(b, ende)
        fx0, fx1 = x_ende(ende, 'x_fuehr', '-span_d')
        sx0, sx1 = x_ende(ende, 'x_schlitz_v', 'x_schlitz_h')
        tx0, tx1 = x_ende(ende, 'tuer_x0', 'tuer_x1')
        for seite, y0, y1 in seiten('fuehr_y0', 'aussen_y'):
            for k, name in enumerate(namen[seite]):
                b.quader(name, fx0, fx1, y0, y1, grenzen[k], grenzen[k + 1], NEU, name)
        for seite, y0, y1 in seiten('fuehr_y0 - 1 mm', 'schlitz_y'):
            # Der Schlitz endet unten bei anschlag_z: Darauf setzt die Tür auf
            # und bleibt spalt_unten über dem Boden stehen.
            b.quader('Schlitz_{}_{}'.format(ende, seite), sx0, sx1, y0, y1,
                     'anschlag_z', 'portal_h + 1 mm', WEG, namen[seite])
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
    # Dach (x, y): in die Oberholme, zwischen Holminnenkante und Seitenwandnut.
    yd = w('(holm_y0 + nut_y0) / 2')
    s['dach_holm'] = [(x, y) for y in (yd, -yd) for x in verteilt(rand, w('innen_l') - rand, abst)]
    # Führungsschienen bei y = ±schraube_y ins Stirnbrett, je Abschnitt verteilt.
    # Eine lange Schraube je Seite geht durch Schiene und Stirnbrett bis in den
    # Oberholm und hält ihn vorn. Die übrigen meiden die Dachnut im Stirnbrett.
    n, grenzen = fuehrung_abschnitte(b)
    r = w('fuehr_schraub_rand')
    holm = w('holm_z0 + holm_h / 2')
    nut0 = w('innen_h - nut_spiel / 2 - spax_d / 2') - 0.1
    nut1 = w('dach_oben + nut_spiel / 2 + spax_d / 2') + 0.1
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
    """Schraublöcher Ø pg_loch im Dach, Ø schraube_loch in den Führungsschienen.
    Lage beim Skriptlauf fest."""
    s = schraubbild(b)
    dach = [{'x': x, 'y': y} for x, y in s['dach_holm']]
    b.loecher('Schrauben_Dach', 'z', dach, 'pg_loch', ['Dach'])
    y = b.wert('schraube_y')
    fuehrung = [{'y': v, 'z': z} for v in (y, -y) for z in s['fuehrung_z']]
    b.loecher('Schrauben_Fuehrung', 'x', fuehrung, 'schraube_loch', alle_fuehrungen(b))
    # Boden von unten in Stirn- und Heckbrett: je Wange neben der Türöffnung eine
    # Spax, Loch im Boden und Vorbohrung mittig in der Kante. Mehr passt nicht:
    # außen liegt die Seitenwandnut, darüber die unterste Führungsschraube.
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
    """Napf und Ring-Antenne als Platzhalter, um die Lage im Innenraum zu prüfen.
    Der eigentliche Ringhalter folgt später als eigenes Skript."""
    b.zylinder('REF_Napf', 'napf_x', '0 mm', 'napf_d', '0 mm', 'napf_h', NEU, 'REF_Napf')
    b.zylinder('REF_Napf_Mulde', 'napf_x', '0 mm', 'napf_d - 12 mm', '8 mm', 'napf_h + 1 mm',
               WEG, 'REF_Napf')
    b.zylinder_achse('REF_Ring_Antenne', 'x', {'y': '0 mm', 'z': 'ring_z'},
                     'ring_di + 2 * ring_w', 'ring_x - ring_t / 2', 'ring_x + ring_t / 2',
                     NEU, 'REF_Ring_Antenne', d_innen='ring_di')
    # Die Antennen sitzen außen (docs/08), der Ring bleibt nur zum Vergleich
    b.koerper('REF_Ring_Antenne').isLightBulbOn = False


def chipleser_aussen_bauen(b):
    """Chip-Leser außen am Kasten (docs/08), alles Platzhalter: die Antenne
    nach STUFE (1: Dachantenne und Seitenantenne links, 2: die Wicklung der
    Rahmenspule im Wickelraum der Spulenhalter) und Sender und Empfänger der
    Lichtschranken auf beiden Seiten (am Ende des Röhrchens in ihrer
    Abdeckung, ab Rev. 15). Wickelbreite und Dicke der Antennen sind
    geschätzt."""
    if STUFE == 1:
        # Dachantenne auf Abstandshaltern, damit die Lüftungslöcher frei bleiben
        z0 = 'innen_h + dach_d + ant_dach_abst'
        b.quader('REF_Antenne_Dach', 'ant_x - ant_a / 2', 'ant_x + ant_a / 2',
                 '-ant_a / 2', 'ant_a / 2', z0, z0 + ' + ant_d', NEU, 'REF_Antenne_Dach')
        b.quader('REF_Antenne_Dach_Mitte', 'ant_x - ant_a / 2 + ant_w', 'ant_x + ant_a / 2 - ant_w',
                 '-ant_a / 2 + ant_w', 'ant_a / 2 - ant_w', z0 + ' - 1 mm', z0 + ' + ant_d + 1 mm',
                 WEG, 'REF_Antenne_Dach')
        # Seitenantenne links (+y), der Chip sitzt links im Nacken
        y0 = 'pg_aussen + ant_seite_abst'
        b.quader('REF_Antenne_Seite_links', 'ant_x - ant_a / 2', 'ant_x + ant_a / 2',
                 y0, y0 + ' + ant_d', 'ant_seite_z - ant_a / 2', 'ant_seite_z + ant_a / 2',
                 NEU, 'REF_Antenne_Seite_links')
        b.quader('REF_Antenne_Seite_links_Mitte', 'ant_x - ant_a / 2 + ant_w', 'ant_x + ant_a / 2 - ant_w',
                 y0 + ' - 1 mm', y0 + ' + ant_d + 1 mm',
                 'ant_seite_z - ant_a / 2 + ant_w', 'ant_seite_z + ant_a / 2 - ant_w',
                 WEG, 'REF_Antenne_Seite_links')
    # Lichtschranken: Sender bzw. Empfänger am äußeren Ende des Röhrchens
    for name, x, z in LICHTSCHRANKEN:
        for seite, a0, a1 in (('links', 'lsh_y_b', 'lsh_y_e'),
                              ('rechts', '-lsh_y_e', '-lsh_y_b')):
            koerper = 'REF_LS_{}_{}'.format(name, seite)
            b.zylinder_achse(koerper, 'y', {'x': x, 'z': z}, 'ls_bauteil_d',
                             a0, a1, NEU, koerper)
    if STUFE == 2:
        # Wicklung der Rahmenspule außen um Seitenwände, Dach und Boden, im
        # Wickelraum der Spulenhalter (an den Ecken dort gerundet)
        b.quader('REF_Rahmenspule', 'sp_xn', 'sp_xf', '-sp_ya', 'sp_ya', 'sp_ua', 'sp_oa',
                 NEU, 'REF_Rahmenspule')
        b.quader('REF_Rahmenspule_Mitte', 'sp_xn - 1 mm', 'sp_xf + 1 mm', '-sp_yi', 'sp_yi',
                 'sp_ui', 'sp_oi', WEG, 'REF_Rahmenspule')


def bodenspule_bauen(b):
    """Ringspule des Chip-Lesers im Boden (docs/08): Kreisnut in der Unterseite,
    die Oberseite des Bodens bleibt unberührt. Die Zuleitungsnut läuft vom
    hinteren Scheitel der Kreisnut gerade zur linken Bodenkante und kreuzt flach
    unter der Seitenwandnut; dort geht das Kabel in der Ecke zwischen Seitenwand
    und Heckbrett nach oben. Der Draht ist ein REF_-Platzhalter am Nutgrund."""
    mitte = {'x': 'spule_x', 'y': '0 mm'}
    b.zylinder_achse('Spule_Kreisnut', 'z', mitte, 'spule_d + spule_nut_b',
                     '-span_d - 1 mm', '-spule_rest', WEG, 'Boden',
                     d_innen='spule_d - spule_nut_b')
    b.quader('Spule_Zuleitung', 'spule_zul_x - spule_nut_b / 2', 'spule_zul_x + spule_nut_b / 2',
             '0 mm', 'aussen_y + 1 mm', '-span_d - 1 mm', '-span_d + spule_zul_t', WEG, 'Boden')
    b.zylinder_achse('REF_Bodenspule', 'z', mitte, 'spule_d + spule_draht',
                     '-spule_rest - spule_draht', '-spule_rest', NEU, 'REF_Bodenspule',
                     d_innen='spule_d - spule_draht')
    # Die Bodenspule ersetzt die Seitenantenne, die bleibt als Alternative im
    # Modell (ohne Haube, siehe antennenhauben_bauen)
    b.koerper('REF_Antenne_Seite_links').isLightBulbOn = False


def spule_windungen(d_mm, l_ziel=580e-6, r_buendel_mm=2.0):
    """Startwert der Windungszahl einer Ringspule für l_ziel (WL-134: 580 µH),
    wie sim/feldmodell.py. Immer mit dem LCR-Meter abgleichen."""
    radius = d_mm / 2000.0
    l1 = 4e-7 * math.pi * radius * (math.log(8 * radius / (r_buendel_mm / 1000.0)) - 2)
    return math.sqrt(l_ziel / l1)


def dachloecher_unter_antenne(b):
    """Dachlöcher unter der Dachantenne: (alle, davon unter der Wicklung)."""
    r = b.wert('lueft_d') / 2
    ax, aussen, innen = b.wert('ant_x'), b.wert('ant_a / 2'), b.wert('ant_a / 2 - ant_w')
    unter = wicklung = 0
    for x, y in dachloecher(b):
        dx, dy = abs(x - ax), abs(y)
        if dx < aussen + r and dy < aussen + r:
            unter += 1
            if not (dx + r <= innen and dy + r <= innen):
                wicklung += 1
    return unter, wicklung


def bohrlehre_magnethalter(app, design, b):
    """Lochbild des Magnethalters an der Rückseite des Stirnbretts (2 Schrauben
    + Mitte Riegelstift) als dünne Platte mit dem Umriss der Halterwand. Die
    Unterkante liegt auf dem Dach (halter_luft darüber). Ausgeblendet."""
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
        s(-hy, b.wert('halter_z0')), s(hy, b.wert('stift_z + mag_h / 2 + halter_oben')))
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
    """Dachschrauben unter den Gehäusefüßen in cm, je Seite. Sie werden durch
    längere ersetzt, die auch den Fuß halten."""
    x0, x1 = b.wert('fuss_x0'), b.wert('fuss_x1')
    return {seite: [(x, y) for x, y in schraubbild(b)['dach_holm'] if x0 < x < x1 and y * vz > 0]
            for seite, vz in (('links', 1), ('rechts', -1))}


def lesemodul_schraube(b):
    """Dachschraube im linken Oberholm, die das Lesemodul-Gehäuse hält (x, y in
    cm). None, wenn keine zwischen die Module passt."""
    x0 = b.wert('lm_x0 + lm_wand + lm_sockel_d / 2')
    x1 = b.wert('lm_x1 - lm_wand - lm_sockel_d / 2')
    for x, y in schraubbild(b)['dach_holm']:
        if y > 0 and x0 <= x <= x1:
            return x, y
    return None


def auflage_flaechen(b):
    """Grundflächen der neuen Teile, die direkt auf dem Dach stehen:
    (Name, x0, x1, y0, y1) in cm. Sie dürfen kein Lüftungsloch zudecken."""
    w = b.wert
    return [('Fuss_Gehaeuse_links', w('fuss_x0'), w('fuss_x1'), w('fuss_y0'), w('geh_y')),
            ('Fuss_Gehaeuse_rechts', w('fuss_x0'), w('fuss_x1'), -w('geh_y'), -w('fuss_y0')),
            ('Kamerahaube', w('kam_x0'), w('kam_x1'), w('kam_y0'), w('kam_y1')),
            ('Gehaeuse_Lesemodul', w('lm_x0 - lm_lasche'), w('lm_x1 + lm_lasche'), w('lm_y0'), w('lm_y1'))]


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
    """Elektronikgehäuse vorn auf dem Dach, direkt hinter dem Stirnbrett (docs/07,
    Elektronik auf dem Dach). Links das Akkufach mit Klappe: Scharnier vorn,
    geöffnet lehnt die Klappe am Stirnbrett, ein Magnet hält sie zu. Rechts das
    Elektronikfach mit verschraubtem Deckel, darauf Taster und Kippschalter.
    Das Gehäuse steht auf zwei Füßen über den Oberholmen, geh_luft über dem
    Dach: Die Lüftungslöcher bleiben frei, darunter sitzen Magnethalter und
    Kamerahaube. Die Füße sind durch vorhandene Dachlöcher in die Oberholme
    geschraubt, das Gehäuse zusätzlich ins Stirnbrett."""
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
    # Kabel: Verschraubungen im Boden und in der rechten Stirnseite, Akkuleitung
    # durch die Trennwand, Ablauf im Akkufach
    unten = ('geh_z0 - 1 mm', 'geh_boden_z + 1 mm')
    for name, x, y in GEH_BODEN_LOECHER:
        b.zylinder(name, x, y, 'verschr_loch', unten[0], unten[1], WEG, geh)
    b.zylinder_achse('Verschraubung_rechts', 'y', {'x': GEH_SEITE_LOCH[0], 'z': GEH_SEITE_LOCH[1]},
                     'verschr_loch', '-geh_y - 1 mm', '-geh_y + geh_wand + 1 mm', WEG, geh)
    b.zylinder_achse('Durchfuehrung_Akkuleitung', 'y', {'x': 'geh_x1 / 2', 'z': 'geh_boden_z + 6 mm'},
                     '8 mm', 'elek_y1 - 1 mm', 'akku_y0 + 1 mm', WEG, geh)
    b.zylinder('Ablauf_Akkufach', 'geh_x1 / 2 - 5 mm', '(akku_y0 + fuss_y0) / 2', '5 mm',
               unten[0], unten[1], WEG, geh)
    # Zwei Schrauben von innen ins Stirnbrett (Bohrlehre_Gehaeuse)
    for k, y in enumerate(STIRN_SCHRAUBEN_Y):
        b.zylinder_achse('Schraube_Stirnbrett_{}'.format(k + 1), 'x',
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

    # Klappe des Akkufachs mit Scharnier vorn und Regenschürze links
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

    # Füße über den Oberholmen. Die Dachschraube darunter wird durch eine längere
    # ersetzt, die durch den Fuß geht. Das Gehäuse ist mit M4 auf die Füße geschraubt.
    fs = fuss_schrauben(b)
    for seite, y0, y1 in seiten('fuss_y0', 'geh_y'):
        fuss = 'Fuss_Gehaeuse_' + seite
        b.quader(fuss, 'fuss_x0', 'fuss_x1', y0, y1, 'dach_oben', 'geh_z0', NEU, fuss)
        for x, y in fs[seite]:
            b.zylinder(fuss + '_Senkung', mm_text(x), mm_text(y), 'fuss_senk',
                       'dach_oben + fuss_steg', 'geh_z0 + 1 mm', WEG, fuss)
            b.zylinder(fuss + '_Schraube', mm_text(x), mm_text(y), 'schraube_loch',
                       'dach_oben - 1 mm', 'dach_oben + fuss_steg + 1 mm', WEG, fuss)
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
    """Kamerahaube unter dem Gehäuse, hinter dem Stirnbrett neben dem
    Magnethalter: in der Mitte das Kamerafach, links und rechts je ein IR-Fach.
    Die Dachlöcher unter der Haube entfallen (dachloecher). Die Wände gehen bis
    aufs Dach (Moosgummi), damit sich die IR-LEDs nicht im Dach spiegeln.
    Kamera (Arducam B0423, hochkant) und IR-Strahler sind um kam_neigung nach
    hinten geneigt und blicken schräg durch das Dach in die Falle. Die Haube
    ist von innen an den Gehäuseboden geschraubt."""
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
    """Lesemodul-Gehäuse am linken Oberholm neben Dach- und Seitenantenne: Platz
    für zwei Module (Stufe 1, eins je Antenne; Stufe 2 braucht nur eins, das
    hintere, das zweite bleibt Ersatz), kurze Zuleitungen zu den Antennen. Es
    steht auf dem Dach über dem Oberholm und deckt kein Lüftungsloch zu. Die
    vorhandene Dachschraube hält es (Spax 4 x 25 statt 4 x 20 durch den
    Sockel), sonst kommt kein Metall in Spulennähe. Der Deckel ist mit zwei
    Schrauben in Laschen an den Stirnseiten befestigt."""
    geh, deckel = 'Gehaeuse_Lesemodul', 'Deckel_Lesemodul'
    b.quader(geh, 'lm_x0', 'lm_x1', 'lm_y0', 'lm_y1', 'dach_oben', 'lm_z1', NEU, geh)
    b.quader(geh + '_Innenraum', 'lm_x0 + lm_wand', 'lm_x1 - lm_wand', 'lm_y0 + lm_wand',
             'lm_y1 - lm_wand', 'dach_oben + lm_wand', 'lm_z1 + 1 mm', WEG, geh)
    laschen = (('lm_x0 - lm_lasche', 'lm_x0 + 0.5 mm', 'lm_x0 - lm_lasche / 2'),
               ('lm_x1 - 0.5 mm', 'lm_x1 + lm_lasche', 'lm_x1 + lm_lasche / 2'))
    for k, (x0, x1, _) in enumerate(laschen):
        b.quader('{}_Lasche_{}'.format(geh, k + 1), x0, x1, 'lm_ym - 7 mm', 'lm_ym + 7 mm',
                 'dach_oben', 'lm_z1', DAZU, geh)
    b.quader(deckel, 'lm_x0 - lm_lasche', 'lm_x1 + lm_lasche', 'lm_y0', 'lm_y1',
             'lm_z1', 'lm_z1 + lm_wand', NEU, deckel)
    for k, (_, _, x) in enumerate(laschen):
        b.zylinder('{}_Einsatz_{}'.format(geh, k + 1), x, 'lm_ym', 'm3_einsatz',
                   'lm_z1 - m3_tief', 'lm_z1 + 1 mm', WEG, geh)
        b.zylinder('{}_Schraube_{}'.format(deckel, k + 1), x, 'lm_ym', 'm3_loch',
                   'lm_z1 - 1 mm', 'lm_z1 + lm_wand + 1 mm', WEG, deckel)
    # Sockel um die vorhandene Dachschraube, die das Gehäuse hält
    schraube = lesemodul_schraube(b)
    xs = mm_text(schraube[0]) if schraube else '(lm_x0 + lm_x1) / 2'
    if schraube:
        ys = mm_text(schraube[1])
        b.zylinder(geh + '_Sockel', xs, ys, 'lm_sockel_d', 'dach_oben + lm_wand - 0.5 mm',
                   'dach_oben + lm_wand + lm_sockel_h', DAZU, geh)
        b.zylinder(geh + '_Schraube', xs, ys, 'schraube_loch', 'dach_oben - 1 mm',
                   'dach_oben + lm_wand + lm_sockel_h + 1 mm', WEG, geh)
    # Kabel: vorn zum Elektronikgehäuse. Stufe 1: innen zur Dachantenne, außen
    # zur Seitenantenne. Stufe 2: hinten zum Kabelarm des Spulenhalters
    zk = 'lm_kabel_z'
    b.zylinder_achse(geh + '_Kabel_vorn', 'x', {'y': 'lm_y0 + lm_wand + 6 mm', 'z': zk},
                     'lm_kabel_loch', 'lm_x0 - 1 mm', 'lm_x0 + lm_wand + 1 mm', WEG, geh)
    if STUFE == 1:
        b.zylinder_achse(geh + '_Kabel_Dachantenne', 'y', {'x': '({}) + 20 mm'.format(xs), 'z': zk},
                         'lm_kabel_loch', 'lm_y0 - 1 mm', 'lm_y0 + lm_wand + 1 mm', WEG, geh)
        b.zylinder_achse(geh + '_Kabel_Seitenantenne', 'y', {'x': '({}) - 20 mm'.format(xs), 'z': zk},
                         'lm_kabel_loch', 'lm_y1 - lm_wand - 1 mm', 'lm_y1 + 1 mm', WEG, geh)
    else:
        b.zylinder_achse(geh + '_Kabel_Rahmenspule', 'x', {'y': 'sp_arm_y', 'z': zk},
                         'lm_kabel_loch', 'lm_x1 - lm_wand - 1 mm', 'lm_x1 + 1 mm', WEG, geh)
    # Platzhalter der Module vor und hinter dem Sockel (Stufe 2: nur hinten)
    zm = 'dach_oben + lm_wand + 3 mm'
    rand = '({}) - lm_sockel_d / 2 - 1 mm'.format(xs), '({}) + lm_sockel_d / 2 + 1 mm'.format(xs)
    plaetze = ((rand[0] + ' - mod_l', rand[0]), (rand[1], rand[1] + ' + mod_l'))
    if STUFE == 2:
        plaetze = plaetze[1:]
    for k, (x0, x1) in enumerate(plaetze):
        name = 'REF_Lesemodul_{}'.format(k + 1)
        b.quader(name, x0, x1, 'lm_ym - mod_b / 2', 'lm_ym + mod_b / 2', zm, zm + ' + mod_h',
                 NEU, name)


def kabelkanal_bauen(b):
    """Kabelkanäle (Kaufteil, selbstklebend) außen an den Oberholmen, vom
    Elektronikgehäuse bis hinter die Lichtschranke B. Links und rechts sind nur
    über das Gehäuse verbunden: keine Leiterschleife um den Kasten (docs/10).
    Stufe 2: Am Spulenhalter ist jeder Kanal unterbrochen, die Kabel von B
    laufen dort durch die Vertiefung unter der Wicklung."""
    stuecke = [('', 'fuss_x0', 'ls_x + 20 mm')]
    if STUFE == 2:
        stuecke = [('', 'fuss_x0', 'sp_x0 - sp_kanal_luft'),
                   ('_hinten', 'sp_x2 + sp_kanal_luft', 'ls_x + 20 mm')]
    for seite, y0, y1 in seiten('aussen_y', 'aussen_y + kanal_t'):
        for zusatz, x0, x1 in stuecke:
            name = 'REF_Kabelkanal_' + seite + zusatz
            b.quader(name, x0, x1, y0, y1, 'holm_z0 + (holm_h - kanal_b) / 2',
                     'holm_z0 + (holm_h + kanal_b) / 2', NEU, name)


def antennen_traeger_x(b):
    """Dachschrauben hinter der Dachantenne, die den Querträger der
    Antennenhaube halten: x in cm, links und rechts dieselbe. None, wenn es
    keine gibt."""
    x_min = b.wert('ant_x + ah_aussen + ah_wand + 10 mm')
    s = schraubbild(b)['dach_holm']
    beide = {x for x, y in s if y > 0} & {x for x, y in s if y < 0}
    hinter = sorted(x for x in beide if x > x_min)
    return hinter[0] if hinter else None


def antennenhauben_bauen(b):
    """Abdeckungen für Dach- und Seitenantenne (Stufe 1, docs/08). Sie halten
    die Antennen an der simulierten Stelle und schützen sie vor Wetter, Tieren
    und Stößen. Kein Metall, keine neuen Löcher im Polycarbonat, kein
    Lüftungsloch zugedeckt, rückstandslos abnehmbar.

    Dach: ein Rahmen mit Nut, der die Wicklung von oben umschließt. Er ist innen
    offen und schwebt ah_z0 über dem Dach, die Dachlöcher bleiben also frei.
    Zwei Arme führen zu einem Querträger, der zwischen zwei Lochspalten auf dem
    Dach liegt und mit den vorhandenen Dachschrauben in die Oberholme
    geschraubt ist (Spax 4 x 25 statt 4 x 20). Vorn stützen zwei Füße zwischen
    den Lochreihen. Ein Kabelarm führt die Zuleitung zum Lesemodul-Gehäuse.

    Seite (nur ohne BODENSPULE): eine Haube in der Vertiefung zwischen Boden
    und Oberholm, außen bündig mit dem Holz. Die Antenne liegt in einem Fach vor der Seitenwand,
    Auflagen in den Ecken halten sie in ihrem Abstand. Zwei Streben zwischen
    den Lochspalten reichen bis zum Boden und zum Oberholm, mit Moosgummi an
    den Enden ist die Haube dazwischen eingeklemmt. Die Zuleitung läuft in
    einer Nut der vorderen oberen Strebe zum Kabelkanal."""
    # --- Dach ---
    d = 'Antennenhaube_Dach'
    ra = 'ah_aussen + ah_wand'                 # halbe Außenkante des Rahmens
    ri = 'ah_innen - ah_wand'                  # halbe lichte Weite innen
    b.quader(d, 'ant_x - ({})'.format(ra), 'ant_x + ({})'.format(ra), '-({})'.format(ra), ra,
             'ah_z0', 'ah_z2', NEU, d)
    b.quader(d + '_Nut', 'ant_x - ah_aussen', 'ant_x + ah_aussen', '-ah_aussen', 'ah_aussen',
             'ah_z0 - 1 mm', 'ah_z1', WEG, d)
    b.quader(d + '_Innenwand', 'ant_x - ah_innen', 'ant_x + ah_innen', '-ah_innen', 'ah_innen',
             'ah_z0', 'ah_z2', DAZU, d)
    b.quader(d + '_Mitte', 'ant_x - ({})'.format(ri), 'ant_x + ({})'.format(ri), '-({})'.format(ri), ri,
             'ah_z0 - 1 mm', 'ah_z2 + 1 mm', WEG, d)
    # Stützen vorn unter der Außenwand, zwischen den Lochreihen
    for seite, y in (('links', 'ah_stuetze_y'), ('rechts', '-ah_stuetze_y')):
        b.zylinder('{}_Stuetze_{}'.format(d, seite), 'ant_x - ah_aussen - ah_wand / 2', y, 'ah_stuetze_d',
                   'dach_oben', 'ah_z0 + 1 mm', DAZU, d)
    # Querträger auf den vorhandenen Dachschrauben hinter der Antenne, dazu zwei Arme
    xt = antennen_traeger_x(b)
    xm = mm_text(xt) if xt is not None else 'ant_x + ant_a'
    yt = '(holm_y0 + nut_y0) / 2'              # Dachschrauben (|y|), wie im Schraubbild
    b.quader(d + '_Traeger', '({}) - ah_traeger_b / 2'.format(xm), '({}) + ah_traeger_b / 2'.format(xm),
             '-({} + 7 mm)'.format(yt), '{} + 7 mm'.format(yt), 'dach_oben', 'dach_oben + ah_traeger_h',
             DAZU, d)
    for seite, y0, y1 in seiten('ah_arm_y - ah_arm_b / 2', 'ah_arm_y + ah_arm_b / 2'):
        b.quader('{}_Arm_{}'.format(d, seite), 'ant_x + ({}) - 1 mm'.format(ra),
                 '({}) - ah_traeger_b / 2 + 1 mm'.format(xm), y0, y1, 'ah_z0', 'ah_z2', DAZU, d)
    if xt is not None:
        for seite, y in (('links', yt), ('rechts', '-({})'.format(yt))):
            b.zylinder('{}_Senkung_{}'.format(d, seite), xm, y, 'fuss_senk',
                       'dach_oben + ah_traeger_steg', 'dach_oben + ah_traeger_h + 1 mm', WEG, d)
            b.zylinder('{}_Schraube_{}'.format(d, seite), xm, y, 'schraube_loch',
                       'dach_oben - 1 mm', 'dach_oben + ah_traeger_steg + 1 mm', WEG, d)
    # Kabelarm zum Lesemodul-Gehäuse, offen nach unten wie die Nut
    schraube = lesemodul_schraube(b)
    xk = '({}) + 20 mm'.format(mm_text(schraube[0]) if schraube else '(lm_x0 + lm_x1) / 2')
    b.quader(d + '_Kabelarm', '({}) - ah_kanal_b / 2'.format(xk), '({}) + ah_kanal_b / 2'.format(xk),
             'ah_aussen + ah_wand - 1 mm', 'lm_y0 - 1 mm', 'ah_z0', 'ah_z2', DAZU, d)
    b.quader(d + '_Kabelarm_Nut', '({}) - ah_kanal_b / 2 + ah_wand'.format(xk),
             '({}) + ah_kanal_b / 2 - ah_wand'.format(xk), 'ah_aussen - 1 mm', 'lm_y0',
             'ah_z0 - 1 mm', 'ah_z1', WEG, d)

    # --- Seite (links), entfällt mit der Bodenspule ---
    if BODENSPULE:
        return
    s = 'Antennenhaube_Seite'
    ax0, ax1 = 'ant_x - ant_a / 2 - ah_luft', 'ant_x + ant_a / 2 + ah_luft'
    az0, az1 = 'ant_seite_z - ant_a / 2 - ah_luft', 'ant_seite_z + ant_a / 2 + ah_luft'
    b.quader(s, 'sh_x0', 'sh_x1', 'sh_y0', 'aussen_y', 'sh_z0', 'sh_z1', NEU, s)
    b.quader(s + '_Fach', ax0, ax1, 'sh_y0 - 1 mm', 'aussen_y - sh_d', az0, az1, WEG, s)
    ya = 'pg_aussen + ant_seite_abst + ant_d + ah_luft'     # Auflagen hinter der Antenne
    for kx, (x0, x1) in enumerate(((ax0, '{} + sh_auflage'.format(ax0)), ('{} - sh_auflage'.format(ax1), ax1))):
        for kz, (z0, z1) in enumerate(((az0, '{} + sh_auflage'.format(az0)), ('{} - sh_auflage'.format(az1), az1))):
            b.quader('{}_Auflage_{}'.format(s, 2 * kx + kz + 1), x0, x1, ya, 'aussen_y - sh_d + 0.5 mm',
                     z0, z1, DAZU, s)
    for k, xs in enumerate(('ant_x - sh_strebe_x', 'ant_x + sh_strebe_x')):
        x0, x1 = '({}) - sh_strebe_b / 2'.format(xs), '({}) + sh_strebe_b / 2'.format(xs)
        b.quader('{}_Strebe_unten_{}'.format(s, k + 1), x0, x1, 'sh_y0', 'aussen_y',
                 'sh_klemm', 'sh_z0 + 0.5 mm', DAZU, s)
        b.quader('{}_Strebe_oben_{}'.format(s, k + 1), x0, x1, 'sh_y0', 'aussen_y',
                 'sh_z1 - 0.5 mm', 'holm_z0 - sh_klemm', DAZU, s)
    xs = 'ant_x - sh_strebe_x'
    b.quader(s + '_Kabelnut', '({}) - 2 mm'.format(xs), '({}) + 2 mm'.format(xs), 'sh_y0 - 1 mm',
             'sh_y0 + 4 mm', '{} - 1 mm'.format(az1), 'holm_z0', WEG, s)
    b.quader(s + '_Kabelausgang', '({}) - 2 mm'.format(xs), '({}) + 2 mm'.format(xs), 'sh_y0 - 1 mm',
             'aussen_y + 1 mm', 'holm_z0 - sh_klemm - 8 mm', 'holm_z0', WEG, s)
    b.quader(s + '_Ablauf', 'ant_x - 5 mm', 'ant_x + 5 mm', 'sh_y0 - 1 mm', 'aussen_y - sh_d',
             'sh_z0 - 1 mm', '{} + 0.5 mm'.format(az0), WEG, s)


def hinweise_antennen(b):
    """Bericht zu den Antennenhauben (Rev. 14). Nur Parameter und Lagen, läuft
    also auch ohne Fusion."""
    mm, w = b.mm, b.wert
    ok = lambda bedingung: '' if bedingung else '! '
    h = []
    xs, _ = lueft_raster(b)
    dach = dachloecher(b)
    r = w('lueft_d') / 2
    # Dach: was auf dem Dach aufliegt (Querträger, Stützen), gegen die Dachlöcher
    xt = antennen_traeger_x(b)
    zu = []
    if xt is not None:
        tx0, tx1 = xt - w('ah_traeger_b / 2'), xt + w('ah_traeger_b / 2')
        ty = w('(holm_y0 + nut_y0) / 2 + 7 mm')
        zu += [(x, y) for x, y in dach if x + r > tx0 and x - r < tx1 and abs(y) - r < ty]
    sx, sy, sr = w('ant_x - ah_aussen - ah_wand / 2'), w('ah_stuetze_y'), w('ah_stuetze_d / 2')
    zu += [(x, y) for x, y in dach for vz in (1, -1) if math.hypot(x - sx, y - vz * sy) < r + sr]
    schwebt = mm('ah_z0 - dach_oben')
    h.append('{}Antennenhaube Dach: Rahmen mit Nut über der Wicklung, innen offen, {:.0f} mm über dem Dach. Zwei '
             'Arme zum Querträger bei x = {} mm, zwei Stützen vorn, Kabelarm zum Lesemodul-Gehäuse. Dachlöcher '
             'zugedeckt: {}'.format(ok(xt is not None and not zu and schwebt >= 3), schwebt,
                                    '{:.0f}'.format(xt * 10) if xt is not None else 'KEINE', len(zu)))
    tief = mm('25 mm - ah_traeger_steg - dach_d')
    ax0, ax1, ah = mm('ant_x - ant_a / 2'), mm('ant_x + ant_a / 2'), mm('ant_a / 2')
    abstand = (abstand_rechteck(xt * 10, mm('(holm_y0 + nut_y0) / 2'), ax0, ax1, -ah, ah)
               if xt is not None else float('nan'))
    h.append('{}Querträger mit Spax 4 x 25 durch die vorhandenen Dachlöcher statt 4 x 20: {:.0f} mm im Oberholm, '
             'Spitze {:.0f} mm vor der Unterseite. Die Schrauben sind dieselben wie bisher, {:.0f} mm von der '
             'Dachantenne'.format(ok(12 <= tief <= mm('holm_h') - 2 and abstand >= 30), tief,
                                   mm('holm_h') - tief, abstand))
    if not BODENSPULE:
        # Seite: was an der Seitenwand anliegt, gegen die Lüftungslöcher
        flaechen = [(w('sh_x0'), w('sh_x1'), w('sh_z0'), w('sh_z1'))]
        for xm in (w('ant_x - sh_strebe_x'), w('ant_x + sh_strebe_x')):
            x0, x1 = xm - w('sh_strebe_b / 2'), xm + w('sh_strebe_b / 2')
            flaechen += [(x0, x1, w('sh_klemm'), w('sh_z0')), (x0, x1, w('sh_z1'), w('holm_z0 - sh_klemm'))]
        zs = (w('lueft_z1'), w('lueft_z2'))
        zu_s = {(x, z) for x in xs for z in zs for x0, x1, z0, z1 in flaechen
                if x + r > x0 and x - r < x1 and z + r > z0 and z - r < z1}
        r_t = w('lsh_b / 2')
        ls_frei = min(max(w('sh_x0') - (w(x) + r_t), (w(x) - r_t) - w('sh_x1')) for _, x, _ in LICHTSCHRANKEN) * 10
        h.append('{}Antennenhaube Seite: in der Vertiefung zwischen Boden und Oberholm, außen bündig mit dem Holz, mit '
                 'Moosgummi an den Strebenenden eingeklemmt (je {:.0f} mm Luft). Streben bei x = {:.0f} und {:.0f} mm, '
                 'Seitenlöcher zugedeckt: {}'.format(ok(not zu_s and ls_frei > 0), mm('sh_klemm'),
                                                     mm('ant_x - sh_strebe_x'), mm('ant_x + sh_strebe_x'), len(zu_s)))
    h.append('Antennenhauben ohne Metall, die Antennen mit Heißkleber einlegen. Kabel: Dachantenne im Kabelarm zum '
             'Lesemodul-Gehäuse, {}. Für die Rahmenspule (Stufe 2) entfallen die Hauben'.format(
                 'Bodenspule in der Ecke zwischen Seitenwand und Heckbrett nach oben (keine Seitenhaube, '
                 'BODENSPULE = True)' if BODENSPULE else
                 'Seitenantenne in der Nut der vorderen oberen Strebe zum Kabelkanal'))
    vorn = min(mm('ant_x - ah_aussen - ah_wand'), mm('ant_x - ah_aussen - ah_wand / 2 - ah_stuetze_d / 2'))
    d_l = (xt * 10 if xt is not None else mm('ant_x + ant_a')) + mm('ah_traeger_b / 2') - vorn
    d_b = 2 * mm('(holm_y0 + nut_y0) / 2 + 7 mm')
    d_h = max(mm('ah_z2'), mm('dach_oben + ah_traeger_h')) - mm('dach_oben')
    teile = ['Antennenhaube_Dach {:.0f} x {:.0f} x {:.0f}'.format(d_l, d_b, d_h)]
    gross = max(d_l, d_b)
    if not BODENSPULE:
        s_b, s_h, s_t = mm('sh_x1 - sh_x0'), mm('holm_z0 - 2 * sh_klemm'), mm('aussen_y - sh_y0')
        teile.append('Antennenhaube_Seite {:.0f} x {:.0f} x {:.0f}'.format(s_b, s_t, s_h))
        gross = max(gross, s_b, s_h)
    h.append('{}Druckteile Antennen (PETG oder ASA): {}. Größtes Maß {:.0f} mm'.format(
        ok(gross <= BAURAUM_MM - 6), ', '.join(teile), gross))
    return h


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


# --- Spulenhalter der Rahmenspule (Rev. 16, Stufe 2) ------------------------------

# Träger (Name, Seite +1 links / -1 rechts, oben/unten): je ein Viertel des Rings
SP_TRAEGER = [('oben_links', 1, 'oben'), ('oben_rechts', -1, 'oben'),
              ('unten_links', 1, 'unten'), ('unten_rechts', -1, 'unten')]
# Deckel (Name, y-Bereich, z-Bereich): je ein L um eine Ecke. Ihre Stöße liegen
# sp_versatz neben denen der Träger (y = 0 oben und unten, z = sp_zm an den
# Seiten), so überbrückt jeder Deckel einen Trägerstoß.
SP_DECKEL = [('oben_links', ('sp_versatz', 'sp_y'), ('sp_zm - sp_versatz', 'sp_z1')),
             ('unten_links', ('-sp_versatz', 'sp_y'), ('sp_z0', 'sp_zm - sp_versatz')),
             ('unten_rechts', ('-sp_y', '-sp_versatz'), ('sp_z0', 'sp_zm + sp_versatz')),
             ('oben_rechts', ('-sp_y', 'sp_versatz'), ('sp_zm + sp_versatz', 'sp_z1'))]


def sp_traeger_bereich(vz, lage):
    """y- und z-Bereich eines Trägers als Ausdrücke, klein vor groß."""
    y = ('0 mm', 'sp_y') if vz > 0 else ('-sp_y', '0 mm')
    z = ('sp_zm', 'sp_z1') if lage == 'oben' else ('sp_z0', 'sp_zm')
    return y, z


def sp_ecken():
    """Mitten der Rundungen an den vier Ecken der Wicklung (y, z) als Ausdrücke."""
    return [('sp_yi - sp_radius' if vz > 0 else '-(sp_yi - sp_radius)',
             'sp_oi - sp_radius' if lage == 'oben' else 'sp_ui + sp_radius')
            for vz in (1, -1) for lage in ('oben', 'unten')]


def spulenhalter_bauen(b):
    """Spulenhalter der Rahmenspule (Stufe 2, docs/08): ein Ring um den Kasten
    bei rahmen_x, zwischen zwei Lochspalten. Kein Metall, keine Schraube,
    keine neuen Löcher, kein Lüftungsloch zugedeckt, ohne Werkzeug abnehmbar.

    Vier Träger, je ein Viertel des Rings (Stöße oben und unten in der Mitte,
    an den Seiten auf halber Höhe). Sie liegen sp_luft neben Holz und Dach und
    umgreifen Boden bzw. Oberholm. Jeder hat eine Nut, nach hinten (+x)
    offen: unten der Wickelraum rahmen_t x rahmen_w für die Wicklung, darüber
    sitzt die Feder des Deckels. An den Ecken ist die Innenwand gerundet
    (sp_radius), der Draht knickt nicht. An den Seiten steckt jeder Träger mit
    einer Zunge in der Vertiefung zwischen Boden und Oberholm, mit Moosgummi
    an den Enden eingeklemmt wie die Hauben. Oben hat die Zunge eine Nut für
    die Kabel von B: Der Kabelkanal ist an der Spule unterbrochen, die Kabel
    laufen in der Vertiefung unter der Wicklung durch. Der Träger oben links
    führt die Spulenenden durch ein Loch in der Rückwand in einen Kabelarm
    zur hinteren Kabeldurchführung des Lesemodul-Gehäuses.

    Vier Deckel schließen die Nut, ihre Feder klemmt über der Wicklung. Jeder
    Deckel ist ein L um eine Ecke und überbrückt einen Stoß der Träger. Die
    gewickelte Spule zieht den Ring zusätzlich um den Kasten zusammen."""
    w = b.wert

    def beschnitten(a, c):
        """Schnitt zweier Bereiche (Ausdrücke), None wenn leer."""
        lo = a[0] if w(a[0]) >= w(c[0]) else c[0]
        hi = a[1] if w(a[1]) <= w(c[1]) else c[1]
        return (lo, hi) if w(hi) - w(lo) > EPS else None

    def dazu(name, x, y, z, teil, by, bz):
        """Quader an das Teil, auf dessen Bereich (by, bz) beschnitten."""
        y, z = beschnitten(y, by), beschnitten(z, bz)
        if y and z:
            b.quader(name, x[0], x[1], y[0], y[1], z[0], z[1], DAZU, teil)

    def ecken_in(by, bz):
        return [(cy, cz) for cy, cz in sp_ecken()
                if w(by[0]) < w(cy) < w(by[1]) and w(bz[0]) < w(cz) < w(bz[1])]

    # --- Träger ---
    xi = ('sp_xn - 0.5 mm', 'sp_x1')                 # Innenwand, 0,5 mm in die Rückwand
    for name, vz, lage in SP_TRAEGER:
        t = 'Spulenhalter_' + name
        by, bz = sp_traeger_bereich(vz, lage)
        b.quader(t, 'sp_x0', 'sp_x1', by[0], by[1], bz[0], bz[1], NEU, t)
        # Nut für Wicklung und Feder, nach hinten offen; die Innenwand wieder auffüllen
        b.quader(t + '_Nut', 'sp_xn', 'sp_x1 + 1 mm', '-sp_ya', 'sp_ya', 'sp_ua', 'sp_oa', WEG, t)
        dazu(t + '_Innenwand_1', xi, ('-(sp_yi - sp_radius)', 'sp_yi - sp_radius'), ('sp_ui', 'sp_oi'),
             t, by, bz)
        dazu(t + '_Innenwand_2', xi, ('-sp_yi', 'sp_yi'), ('sp_ui + sp_radius', 'sp_oi - sp_radius'),
             t, by, bz)
        for cy, cz in ecken_in(by, bz):
            b.zylinder_achse(t + '_Rundung', 'x', {'y': cy, 'z': cz}, '2 * sp_radius', xi[0], xi[1], DAZU, t)
        # Platz für den Kasten, dann die Zunge in der Vertiefung
        b.quader(t + '_Kasten', 'sp_x0 - 1 mm', 'sp_x1 + 1 mm', '-sp_iy', 'sp_iy', 'sp_iu', 'sp_io', WEG, t)
        zy = (('pg_aussen + sh_spalt', 'sp_iy + 0.5 mm') if vz > 0 else
              ('-(sp_iy + 0.5 mm)', '-(pg_aussen + sh_spalt)'))
        dazu(t + '_Zunge', ('sp_x0', 'sp_x1'), zy, ('sh_klemm', 'holm_z0 - sh_klemm'), t, by, bz)
        if lage == 'oben':
            # Nut oben in der Zunge für die Kabel von B, unter der Wicklung durch
            ky = (('aussen_y - 3 mm - sp_kabel_b', 'aussen_y - 3 mm') if vz > 0 else
                  ('-(aussen_y - 3 mm)', '-(aussen_y - 3 mm - sp_kabel_b)'))
            b.quader(t + '_Kabelnut', 'sp_x0 - 1 mm', 'sp_x1 + 1 mm', ky[0], ky[1],
                     'holm_z0 - sh_klemm - sp_kabel_h', 'holm_z0', WEG, t)
        if vz > 0 and lage == 'oben':
            # Kabelarm zum Lesemodul-Gehäuse, die Spulenenden durch die Rückwand hinein.
            # Der Sockel unter dem Arm reicht bis zur Rückseite des Trägers: Gedruckt
            # mit der Nut zum Bett wächst der Arm dann ohne Überhang nach oben.
            az1 = 'lm_kabel_z + lm_kabel_loch / 2 + sp_arm_wand'
            b.quader(t + '_Sockel', 'sp_x0', 'sp_x1', 'sp_arm_y - sp_arm_b / 2', 'sp_arm_y + sp_arm_b / 2',
                     'sp_z1 - 0.5 mm', az1, DAZU, t)
            b.quader(t + '_Kabelarm', 'lm_x1 + sp_arm_luft', 'sp_x0 + 0.5 mm', 'sp_arm_y - sp_arm_b / 2',
                     'sp_arm_y + sp_arm_b / 2', 'sp_io', az1, DAZU, t)
            b.quader(t + '_Kabelarm_innen', 'lm_x1 + sp_arm_luft - 1 mm', 'sp_x0',
                     'sp_arm_y - sp_arm_b / 2 + sp_arm_wand', 'sp_arm_y + sp_arm_b / 2 - sp_arm_wand',
                     'sp_io + 1 mm', az1 + ' - sp_arm_wand', WEG, t)
            b.zylinder_achse(t + '_Spulenenden', 'x', {'y': 'sp_arm_y', 'z': '(sp_oi + sp_oa) / 2'},
                             'sp_draht_loch', 'sp_x0 - 1 mm', 'sp_xn + 0.5 mm', WEG, t)

    # --- Deckel mit Feder ---
    s = 'sp_feder_spiel / 2'
    xf = ('sp_xf - 0.5 mm', 'sp_x1')
    for name, dy, dz in SP_DECKEL:
        d = 'Spulenhalter_Deckel_' + name
        b.quader(d, 'sp_x1', 'sp_x2', dy[0], dy[1], dz[0], dz[1], NEU, d)
        dazu(d + '_Feder', ('sp_xf', 'sp_x1 + 0.5 mm'), ('-(sp_ya - {})'.format(s), 'sp_ya - {}'.format(s)),
             ('sp_ua + {}'.format(s), 'sp_oa - {}'.format(s)), d, dy, dz)
        b.quader(d + '_Feder_innen_1', xf[0], xf[1], '-(sp_yi - sp_radius)', 'sp_yi - sp_radius',
                 'sp_ui - {}'.format(s), 'sp_oi + {}'.format(s), WEG, d)
        b.quader(d + '_Feder_innen_2', xf[0], xf[1], '-(sp_yi + {})'.format(s), 'sp_yi + {}'.format(s),
                 'sp_ui + sp_radius', 'sp_oi - sp_radius', WEG, d)
        for cy, cz in ecken_in(dy, dz):
            b.zylinder_achse(d + '_Feder_Rundung', 'x', {'y': cy, 'z': cz}, '2 * (sp_radius + {})'.format(s),
                             xf[0], xf[1], WEG, d)
        b.quader(d + '_Kasten', 'sp_xf - 1 mm', 'sp_x2 + 1 mm', '-sp_iy', 'sp_iy', 'sp_iu', 'sp_io', WEG, d)


def kufen_bauen(b):
    """Zwei Kufen quer unter dem Boden (Stufe 2): Die Falle steht auf ihnen,
    der Spulenhalter unter dem Boden bleibt kufe_frei über dem Untergrund und
    trägt nicht. Je drei Spax 4 x 16 von unten in den Boden, versenkt. Die
    Kufen liegen hinter bzw. vor den Bodenschrauben in Stirn- und Heckbrett,
    fast 20 cm von der Spule."""
    for ende in ('vorn', 'hinten'):
        k = 'Kufe_' + ende
        x0, x1 = x_ende(ende, 'kufe_x0', 'kufe_x0 + kufe_b')
        b.quader(k, x0, x1, '-kufe_l / 2', 'kufe_l / 2', '-span_d - kufe_h', '-span_d', NEU, k)
        xm = '(({}) + ({})) / 2'.format(x0, x1)
        for j, y in enumerate(('-kufe_l / 2 + 20 mm', '0 mm', 'kufe_l / 2 - 20 mm')):
            b.zylinder('{}_Senkung_{}'.format(k, j + 1), xm, y, 'fuss_senk',
                       '-span_d - kufe_h - 1 mm', '-span_d - kufe_steg', WEG, k)
            b.zylinder('{}_Schraube_{}'.format(k, j + 1), xm, y, 'schraube_loch',
                       '-span_d - kufe_steg - 1 mm', '-span_d + 1 mm', WEG, k)


def hinweise_rahmenspule(b):
    """Bericht zu Spulenhaltern und Kufen (Rev. 16, Stufe 2). Nur Parameter und
    Lagen, läuft also auch ohne Fusion."""
    mm, w = b.mm, b.wert
    ok = lambda bedingung: '' if bedingung else '! '
    h = []
    xs, _ = lueft_raster(b)
    r = w('lueft_d') / 2
    x0, x2 = w('sp_x0'), w('sp_x2')
    # Lüftungslöcher: Ring (Dach und Seitenwände) und Kabelarm (Dach)
    loch_frei = min(max(x0 - (x + r), (x - r) - x2) for x in xs) * 10
    ax0, ay0, ay1 = w('lm_x1 + sp_arm_luft'), w('sp_arm_y - sp_arm_b / 2'), w('sp_arm_y + sp_arm_b / 2')
    arm_zu = [(x, y) for x, y in dachloecher(b) if x + r > ax0 and x - r < x0 and y + r > ay0 and y - r < ay1]
    h.append('{}Spulenhalter der Rahmenspule (Stufe 2) von {:.1f} bis {:.1f} mm hinter dem Stirnbrett: ein Ring '
             'aus 4 Trägern und 4 Deckeln um den Kasten, {:.1f} mm stark. {:.1f} mm Luft zum nächsten '
             'Lüftungsloch, Löcher zugedeckt: {}'.format(ok(loch_frei >= 3 and not arm_zu), x0 * 10, x2 * 10,
                                                         mm('sp_r'), loch_frei, len(arm_zu)))
    # Wicklung
    mitte_y, mitte_z = mm('sp_yi + sp_ya'), mm('(sp_oi + sp_oa) / 2 - (sp_ui + sp_ua) / 2')
    umfang = 2 * (mitte_y + mitte_z) / 1000.0
    platz, draht = mm('rahmen_t') * mm('rahmen_w'), 25 * math.pi / 4 * 0.33 ** 2
    h.append('{}Wicklung im Wickelraum {:.0f} x {:.0f} mm ({:.0f} mm², 25 Windungen 0,3 mm sind ca. {:.1f} mm²), '
             'innen {:.0f} x {:.0f} mm, an der Drahtmitte {:.0f} x {:.0f} mm, Umfang {:.2f} m: 25 Windungen '
             'und Zuleitung ca. {:.0f} m Draht. Ecken mit Radius {:.0f} mm'.format(
                 ok(platz >= 2.5 * draht), mm('rahmen_t'), mm('rahmen_w'), platz, draht, mm('2 * sp_yi'),
                 mm('sp_oi - sp_ui'), mitte_y, mitte_z, umfang, 25 * umfang + 1, mm('sp_radius')))
    # Wände; an der Ecke zwischen Aussparung und Rundung
    ky, kz = w('sp_iy'), w('sp_io')
    cy, cz = w('sp_yi - sp_radius'), w('sp_oi - sp_radius')
    wand = mm('rahmen_abst - sp_luft')
    ecke = (w('sp_radius') - math.hypot(ky - cy, kz - cz)) * 10 if cy < ky and cz < kz else wand
    h.append('{}Wände: innen {:.1f} mm (an der Ecke {:.1f}), außen {:.1f}, Rückwand {:.1f} mm. Die Feder des '
             'Deckels ({:.1f} mm breit, {:.1f} mm Spiel) steckt {:.0f} mm tief in der Nut über der Wicklung und '
             'klemmt'.format(ok(min(wand, ecke) >= 1 and mm('sp_wand') >= 2 and mm('sp_rueck') >= 2), wand, ecke,
                             mm('sp_wand'), mm('sp_rueck'), mm('rahmen_w - sp_feder_spiel'),
                             mm('sp_feder_spiel'), mm('sp_feder')))
    h.append('Halt: Die Träger umgreifen Boden bzw. Oberholm und stecken mit einer Zunge in der Vertiefung, '
             'mit Moosgummi ({:.0f} mm Luft je Ende) zwischen Boden und Oberholm eingeklemmt wie die Hauben. '
             'Die Deckel überbrücken die Stöße der Träger um {:.0f} mm, die gewickelte Spule zieht den Ring '
             'zusammen. Kein Metall, keine Schraube, kein neues Loch'.format(mm('sh_klemm'), mm('sp_versatz')))
    # Kabel von B unter der Wicklung durch, Spulenenden zum Lesemodul-Gehäuse
    innen = mm('aussen_y - 3 mm - sp_kabel_b - pg_aussen - sh_spalt')
    h.append('{}Kabelkanäle an der Spule unterbrochen ({:.0f} bis {:.0f} mm). Die Kabel von B laufen dort durch '
             'die Vertiefung und oben durch die Nut der Zunge ({:.0f} x {:.0f} mm), also unter der '
             'Wicklung'.format(ok(innen >= 2 and mm('sp_kanal_luft') >= 10), mm('sp_x0 - sp_kanal_luft'),
                               mm('sp_x2 + sp_kanal_luft'), mm('sp_kabel_b'), mm('sp_kabel_h')))
    arm_l = mm('sp_x0 - lm_x1 - sp_arm_luft')
    lasche = mm('sp_arm_y - sp_arm_b / 2 - lm_ym - 7 mm')
    h.append('{}Spulenenden durch ein Loch Ø {:.0f} im Träger oben links und den Kabelarm ({:.0f} mm, {:.1f} mm '
             'neben der Lasche) in die hintere Kabeldurchführung des Lesemodul-Gehäuses. Ein Lesemodul, das '
             'zweite bleibt Ersatz'.format(ok(lasche >= 0.5 and arm_l > 0), mm('sp_draht_loch'), arm_l, lasche))
    # Kufen
    tief = mm('16 mm - kufe_steg')
    h.append('{}Kufen {:.0f} x {:.0f} x {:.1f} mm bei x = {:.0f} und {:.0f} mm unter dem Boden, je 3 Spax 4 x 16 '
             'von unten (versenkt, {:.0f} mm im Boden, Spitze {:.0f} mm unter der Bodenoberseite). Der '
             'Spulenhalter bleibt {:.0f} mm über dem Untergrund, die Wicklung liegt geschlossen im Ring und '
             'wird auch auf weichem Boden nicht gequetscht. Die Falle steht {:.1f} mm höher'.format(
                 ok(mm('span_d') - tief >= 3 and tief >= 10 and mm('kufe_frei') >= 1), mm('kufe_b'), mm('kufe_l'),
                 mm('kufe_h'), mm('kufe_x0 + kufe_b / 2'), mm('innen_l - kufe_x0 - kufe_b / 2'), tief,
                 mm('span_d') - tief, mm('kufe_frei'), mm('kufe_h')))
    # Stahl in der Nähe der Spule
    rx = w('rahmen_x')
    dach = min(abs(x - rx) for x, _ in schraubbild(b)['dach_holm']) * 10
    kufe = min(rx - w('kufe_x0 + kufe_b / 2'), w('innen_l - kufe_x0 - kufe_b / 2') - rx) * 10
    h.append('{}Stahl nahe der Spule: nächste Dachschraube {:.0f} mm, Kufenschrauben {:.0f} mm von der '
             'Wicklung. Nach dem Anbau abstimmen'.format(ok(dach >= 40 and kufe >= 100), dach, kufe))
    # Druckteile
    traeger = (mm('sp_x1 - sp_x0'), mm('sp_y'), mm('sp_z1 - sp_zm'))
    arm = mm('sp_x1 - lm_x1 - sp_arm_luft')
    deckel = max(max(mm('({}) - ({})'.format(dy[1], dy[0])), mm('({}) - ({})'.format(dz[1], dz[0])))
                 for _, dy, dz in SP_DECKEL)
    gross = max(max(traeger), arm, deckel, mm('kufe_l'))
    h.append('{}Druckteile Rahmenspule (PETG oder ASA): 4 Träger {:.0f} x {:.0f} x {:.0f} (oben links mit dem '
             'Kabelarm {:.0f} lang), 4 Deckel als L bis {:.0f} mm, {:.0f} mm dick mit Feder, 2 Kufen. Größtes '
             'Maß {:.0f} mm. Träger mit der Nut zum Druckbett (sie wird überbrückt, der Kabelarm steht nach '
             'oben), Deckel mit der Feder nach oben, Kufen mit der Oberseite nach unten drucken'.format(
                 ok(gross <= BAURAUM_MM - 6), traeger[0], traeger[1], traeger[2], arm, deckel,
                 mm('sp_deckel + sp_feder'), gross))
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
    """Druckmaße der neuen Druckteile (Name, L, B, H in mm) für den Bauraum-Check."""
    mm = b.mm
    return [('Gehaeuse_Elektronik', mm('geh_l'), mm('geh_b'), mm('geh_h + sch_d / 2 + deckel_d / 2')),
            ('Deckel_Elektronik', mm('geh_l'), mm('geh_y + trenn_y'), mm('deckel_d')),
            ('Klappe_Akkufach', mm('geh_l + klappe_griff'), mm('geh_y + geh_wand - trenn_y'),
             mm('klappe_schuerze + sch_d / 2 + deckel_d / 2')),
            ('Fuss_Gehaeuse', mm('fuss_x1 - fuss_x0'), mm('geh_y - fuss_y0'), mm('geh_luft')),
            ('Kamerahaube', mm('kam_x1 - kam_x0'), mm('kam_y1 - kam_y0'), mm('geh_z0 - kam_z0')),
            ('Gehaeuse_Lesemodul', mm('lm_l + 2 * lm_lasche'), mm('lm_y1 - lm_y0'), mm('lm_h')),
            ('Deckel_Lesemodul', mm('lm_l + 2 * lm_lasche'), mm('lm_y1 - lm_y0'), mm('lm_wand'))]


def hinweise_elektronik(b):
    """Bericht zur Elektronik (Rev. 12). Nutzt nur Parameter und Lagen, läuft
    also auch ohne Fusion."""
    mm, w = b.mm, b.wert
    ok = lambda bedingung: '' if bedingung else '! '
    h = []
    oben = mm('geh_z1 + deckel_d')
    h.append('{}Elektronikgehäuse {:.0f} x {:.0f} x {:.0f} mm vorn auf dem Dach, auf zwei Füßen {:.0f} mm über '
             'dem Dach. Oberkante mit Deckel {:.0f} mm über dem Boden, {:.0f} mm unter der Oberkante des '
             'Stirnbretts: von vorn nicht zu sehen'.format(
                 ok(oben + 2 <= mm('portal_h')), mm('geh_l'), mm('geh_b'), mm('geh_h'), mm('geh_luft'),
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
    if STUFE == 1:
        ant = mm('ant_x - ant_a / 2 - geh_x1')
        ant_text = 'der Dachantenne' if BODENSPULE else 'Dach- und Seitenantenne'
    else:
        ant, ant_text = mm('sp_x0 - geh_x1'), 'dem Spulenhalter der Rahmenspule'
    h.append('{}Akku, Pi, HAT und Wandler {:.0f} mm vor {} (mind. 150)'.format(ok(ant >= 150), ant, ant_text))
    h.append('Bedienung auf dem Deckel: Taster mit Leuchtring Ø {:.0f} und Kippschalter AUTO/FUNK Ø {:.1f}. '
             'Daneben die Klappe des Akkufachs: Scharnier vorn, offen lehnt sie am Stirnbrett, ein Magnet 6 x 3 '
             'hält sie zu. Scharnierstift Ø {:.0f} x {:.0f}'.format(
                 mm('taster_loch'), mm('kipp_loch'), mm('sch_stift'), mm('geh_y - akku_y0 - 1 mm')))
    # Befestigung
    fs = fuss_schrauben(b)
    tief = mm('spax_l_fuss - fuss_steg - dach_d')
    xe = sorted({round(x * 10) for x, _ in fs['links'] + fs['rechts']})
    h.append('{}Füße auf den Oberholmen: Die Dachschrauben bei x = {} mm werden durch Spax 4 x {:.0f} ersetzt '
             '(durch Fuß und Dach), {:.0f} mm im Oberholm, Spitze {:.0f} mm vor der Unterseite. Gehäuse mit '
             '4 x M4 in Gewindeeinsätze auf die Füße'.format(
                 ok(fs['links'] and fs['rechts'] and 12 <= tief <= mm('holm_h') - 2),
                 ', '.join(str(x) for x in xe) or 'KEINE', mm('spax_l_fuss'), tief, mm('holm_h') - tief))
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
    teile = (lage['platine'] + lage.get('filter', []) + lage['objektiv'] + lage['halter'] + lage['ir'] +
             lage['ir_halter'])
    drin = all(w('kam_x0') <= p['x'] <= w('kam_x1 - kam_wand') and
               w('dach_oben') < p['z'] <= w('geh_z0 - kam_deckel') for p in teile)
    seitlich = mm('(kam_fach - kam_pb) / 2')
    quer_ok = (seitlich >= mm('kam_kabel') and mm('kam_fb') <= mm('kam_fach') and
               mm('kam_ob') <= mm('kam_fach') and mm('ir_b') <= mm('ir_fach'))
    h.append('{}Kamera Arducam B0423 (IMX462) hochkant: Platine {:.0f} x {:.0f} mm im Fach {:.0f} mm breit, {:.0f} mm '
             'Spalt an der linken Fachwand für das Flachbandkabel (Stecker zum Spalt), Schlitz 24 x 3 mm durch '
             'Kopfplatte und Gehäuseboden. IR-Strahler {:.0f} mm breit in Fächern von {:.0f} mm. Kamerahaube '
             '{:.0f} x {:.0f} x {:.0f} mm'.format(
                 ok(quer_ok), mm('kam_pl'), mm('kam_pb'), mm('kam_fach'), mm('kam_kabel'), mm('ir_b'),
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
    # Lesemodul-Gehäuse
    schraube = lesemodul_schraube(b)
    if STUFE == 1:
        abst = mm('lm_y0 - ant_a / 2')
        lage = '{:.0f} mm neben der Dachantenne, zwei Module'.format(abst)
    else:
        abst = mm('sp_x0 - lm_x1 - lm_lasche')
        lage = '{:.0f} mm vor dem Spulenhalter der Rahmenspule, ein Modul'.format(abst)
    h.append('{}Lesemodul-Gehäuse {:.0f}–{:.0f} mm hinter dem Stirnbrett über dem linken Oberholm, {}. Gehalten '
             'von der Dachschraube bei x = {} mm: Spax 4 x 25 statt 4 x 20 durch den Sockel, {:.0f} mm im '
             'Oberholm'.format(ok(schraube is not None and abst >= 5), mm('lm_x0 - lm_lasche'),
                               mm('lm_x1 + lm_lasche'), lage,
                               '{:.0f}'.format(schraube[0] * 10) if schraube else 'KEINE',
                               mm('25 mm - lm_wand - lm_sockel_h - dach_d')))
    # Türschranke
    d_tuer = mm('ls_t_x - tuer_x1')
    loch = min(math.hypot(mm('ls_t_x') - x * 10, mm('ls_t_z') - z)
               for x in xs for z in (mm('lueft_z1'), mm('lueft_z2')))
    h.append('{}Türschranke T {:.0f} mm hinter dem Stirnbrett, {:.0f} mm hinter der geschlossenen Tür, {:.0f} mm '
             'hoch (docs/10: 30–50 und 50–100 mm), {:.0f} mm zum nächsten Lüftungsloch'.format(
                 ok(30 <= d_tuer <= 50 and 50 <= mm('ls_t_z') <= 100 and loch >= mm('(lueft_d + ls_loch) / 2 + 5 mm')),
                 mm('ls_t_x'), d_tuer, mm('ls_t_z'), loch))
    h.append('Kabel: Verschraubungen M12 im Gehäuseboden (Hubmagnet, links) und in der rechten Stirnseite, '
             'Druckausgleich M12, Kabelkanäle außen an den Oberholmen bis {:.0f} mm{}. Links und rechts nur über '
             'das Gehäuse verbinden, keine Schleife um den Kasten'.format(
                 mm('ls_x + 20 mm'), '' if STUFE == 1 else ', am Spulenhalter unterbrochen'))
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


def hinweise_bodenspule(b):
    """Bericht zur Bodenspule (Rev. 13 im Zweig Gerüst, ab Rev. 19 mit
    BODENSPULE). Nur Parameter und Lagen, läuft also auch ohne Fusion."""
    mm = b.mm
    ok = lambda bedingung: '' if bedingung else '! '
    h = []
    # Kreisnut von unten, Abstände zu Seitenwandnut, Bodenschrauben und Heckbrett
    sx, sr, nb = mm('spule_x'), mm('spule_d / 2'), mm('spule_nut_b')
    zur_wandnut = mm('nut_y0') - sr - nb / 2
    zur_schraube = (math.hypot(mm('innen_l + span_d / 2') - sx, mm('boden_schraube_y'))
                    - sr - nb / 2 - mm('schraube_loch / 2'))
    vor_heck = mm('innen_l') - (sx + sr + nb / 2)
    h.append('{}Bodenspule: Kreisnut Ø {:.0f} (Nutmitte) x {:.0f} breit x {:.0f} tief in der Unterseite des '
             'Bodens, Restdicke oben {:.0f} mm. Mitte {:.0f} mm hinter dem Stirnbrett, {:.0f} mm vor der '
             'Napfmitte. {:.1f} mm bis zur Seitenwandnut, {:.0f} mm bis zur Bodenschraube im Heckbrett, '
             '{:.1f} mm vor dem Heckbrett'.format(
                 ok(mm('spule_rest') >= 5 and zur_wandnut >= 15 and zur_schraube >= 30 and vor_heck >= 5
                    and mm('spule_draht') <= nb),
                 mm('spule_d'), nb, mm('span_d - spule_rest'), mm('spule_rest'), sx,
                 mm('spule_vor_napf'), zur_wandnut, zur_schraube, vor_heck))
    steg = mm('span_d - nut_t - spule_zul_t')
    zul_schraube = mm('innen_l + span_d / 2 - schraube_loch / 2') - mm('spule_zul_x + spule_nut_b / 2')
    h.append('{}Zuleitungsnut {:.0f} x {:.0f} mm bei {:.0f} mm, vom hinteren Scheitel der Kreisnut zur '
             'linken Bodenkante: {:.0f} mm Steg unter der Seitenwandnut, {:.1f} mm neben der Bodenschraube'.format(
                 ok(steg >= 4 and zul_schraube >= 8 and mm('spule_zul_x + spule_nut_b / 2') <= mm('innen_l')),
                 nb, mm('spule_zul_t'), mm('spule_zul_x'), steg, zul_schraube))
    wdg = spule_windungen(mm('spule_d'))
    h.append('Bodenspule wickeln: Startwert {:.0f} Windungen Kupferlackdraht 0,3 mm für 580 µH (ca. {:.0f} m '
             'mit Zuleitung). Mit dem LCR-Meter auf die Induktivität der Originalantenne des Moduls '
             'abgleichen, dann vergießen. Liest am Napf, nicht beim Hereinlaufen und kaum auf '
             'Metalluntergrund (docs/08).'.format(wdg, wdg * math.pi * mm('spule_d') / 1000.0 + 1.5))
    h.append('Kabel der Bodenspule: an der linken Bodenkante bei x = {:.0f} mm heraus ({:.0f} mm vor dem '
             'Heckbrett), in der Vertiefung nach oben und am Oberholm nach vorn, {:.0f} mm bis zum Ende des '
             'Kabelkanals (x = {:.0f} mm, ohne Platzhalter im Modell)'.format(
                 mm('spule_zul_x'), mm('innen_l - spule_zul_x'), mm('spule_zul_x') - mm('ls_x + 20 mm'),
                 mm('ls_x + 20 mm')))
    return h


def hinweise_chipleser(b):
    """Bericht zum Chip-Leser außen (docs/08): welche Antenne gebaut ist, ihre
    Lage, Stahl in ihrer Nähe, Lichtschranken. Nur Parameter und Lagen, läuft
    also auch ohne Fusion."""
    mm, w = b.mm, b.wert
    ok = lambda bedingung: '' if bedingung else '! '
    gebaut = ('Rahmenspule' if STUFE == 2 else
              'Dachantenne und Bodenspule' if BODENSPULE else 'Dach- und Seitenantenne')
    h = ['Antenne: Stufe {} gebaut ({}). STUFE oben im Skript: 1 = Dachantenne mit Haube und nach BODENSPULE '
         'die Bodenspule (True) oder die Seitenantenne mit Haube (False), 2 = Rahmenspule mit Spulenhaltern '
         'und Kufen. Beide Stufen schließen sich aus, die Wahl ist noch offen (docs/08)'.format(STUFE, gebaut)]
    seite = ' (ausgeblendet, Alternative zur Bodenspule)' if BODENSPULE else ''
    a0, a1 = (mm('ant_x - ant_a / 2'), mm('ant_x + ant_a / 2')) if STUFE == 1 else (mm('sp_x0'), mm('sp_x2'))
    stahl = min(a0 - mm('mag_x0 + mag_l'), mm('innen_l + span_d - steck_tief') - a1)
    s = schraubbild(b)
    if STUFE == 1:
        h.append('{}Dachantenne{} {:.0f} x {:.0f} mm von {:.0f} bis {:.0f} mm hinter dem '
                 'Stirnbrett, {:.0f} mm vom nächsten Stahlteil (Hubmagnet vorn, Steckbolzen hinten; '
                 'mind. 150)'.format(ok(stahl >= 150), '' if BODENSPULE else ' und Seitenantenne',
                                     mm('ant_a'), mm('ant_a'), a0, a1, stahl))
        unter, wicklung = dachloecher_unter_antenne(b)
        h.append('Dachantenne auf {:.0f} mm Abstandshaltern über {} Dachlöchern, {} davon teils unter '
                 'der Wicklung'.format(mm('ant_dach_abst'), unter, wicklung))
        s0, s1 = mm('ant_seite_z - ant_a / 2'), mm('ant_seite_z + ant_a / 2')
        reihe1, reihe2 = mm('lueft_z1 + lueft_d / 2'), mm('lueft_z2 - lueft_d / 2')
        h.append('{}Seitenantenne links{} von {:.0f} bis {:.0f} mm Höhe, zwischen den Lochreihen '
                 '(bis {:.0f} und ab {:.0f} mm)'.format(
                     ok(reihe1 < s0 and s1 < reihe2), seite, s0, s1, reihe1, reihe2))
        ant_aussen = mm('pg_aussen + ant_seite_abst + ant_d')
        h.append('{}Seitenantenne liegt in der Vertiefung: Außenseite {:.1f} mm, Holz {:.1f} mm '
                 'neben der Mitte'.format(ok(ant_aussen <= mm('aussen_y')), ant_aussen, mm('aussen_y')))
        # Stahlschrauben nah an der Antenne verstimmen sie
        ah = mm('ant_a / 2')
        zu_ant = min(abstand_rechteck(x * 10, y * 10, a0, a1, -ah, ah) for x, y in s['dach_holm'])
        h.append('{}Dachschrauben mind. {:.0f} mm von der Dachantenne (nach dem Anbau abstimmen)'.format(
            ok(zu_ant >= 30), zu_ant))
        if BODENSPULE:
            h += hinweise_bodenspule(b)
    else:
        h.append('{}Rahmenspule bei x = {:.0f} mm im Spulenhalter ({:.1f} bis {:.1f} mm), {:.0f} mm vom '
                 'nächsten Stahlteil (Hubmagnet vorn, Steckbolzen hinten; mind. 150)'.format(
                     ok(stahl >= 150), mm('rahmen_x'), a0, a1, stahl))
        scheibe = min(max(a0 - (x * 10 + mm('scheibe_d / 2')), (x * 10 - mm('scheibe_d / 2')) - a1)
                      for x, _ in s['dach_holm'])
        h.append('{}Unterlegscheiben der Dachschrauben mind. {:.0f} mm vom Spulenhalter'.format(
            ok(scheibe >= 10), scheibe))
    # Lichtschranken: Abdeckungen (bei B mit der Strebe davor) gegen die Antenne
    zur_a = a0 - mm('ls_a_x + lsh_b / 2')
    b_vorn = min(mm('ls_x - lsh_b / 2'), ls_strebe_x(b, w('ls_x')) * 10 - mm('lsh_strebe_b / 2'))
    zur_b = b_vorn - a1
    luft_rueck = mm('innen_l - napf_x - napf_d / 2')
    h.append('{}Lichtschranke A {:.0f} und B {:.0f} mm hinter dem Stirnbrett, {:.0f} mm hoch, ihre Abdeckungen '
             '{:.0f} bzw. {:.0f} mm von der Antenne; Napf bis Heckbrett {:.0f} mm'.format(
                 ok(min(zur_a, zur_b, luft_rueck) > 0 and mm('ls_z') > mm('napf_h')),
                 mm('ls_a_x'), mm('ls_x'), mm('ls_z'), zur_a, zur_b, luft_rueck))
    h.append('Ring-Antenne innen ist ausgeblendet: Sie entfällt, die Antennen sitzen außen (docs/08).')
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
                ' und '.join('{:.0f}'.format(l) for l in laengen), mm('aussen_y - fuehr_y0'),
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
    fall = mm('tuer_offen_unten - spalt_unten')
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
    h.append('{}Schwanzschutz: Tür steht zu {:.0f} mm über dem Boden (Anschlag in der Führung bei '
             '{:.0f} mm), angehoben bis zum Riegel {:.1f} mm. Ein Schwanz bis {:.0f} mm Dicke wird nicht '
             'eingeklemmt'.format(ok(mm('spalt_unten') >= 25), mm('spalt_unten'), mm('anschlag_z'),
                                  mm('spalt_unten + sperr_spalt'), mm('spalt_unten')))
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
    h.append('{}Nuten {:.0f} x {:.0f} mm, Polycarbonat steckt {:.1f} mm tief, Luft am Nutgrund '
             '{:.1f} mm je Seite (Dehnung der Seitenwand bei 40 K ca. {:.1f} mm je Ende)'.format(
                 ok(mm('nut_luft') >= dehnung_sw), mm('pg_d + nut_spiel'), mm('nut_t'),
                 mm('sw_rand'), mm('nut_luft'), dehnung_sw))
    h.append('Holz steht {:.1f} mm über die Seitenwände, Dach {:.0f} mm von den Außenkanten '
             'eingerückt. Seitenwände ohne Schrauben, ringsum in Nuten'.format(
                 mm('aussen_y - pg_aussen'), mm('dach_einzug')))

    # Chip-Leser außen (docs/08)
    h += hinweise_chipleser(b)

    # Druckteile
    h += hinweise_fuehrung(b)
    h.append('Magnethalter {:.0f} x {:.0f} x {:.0f} mm (PETG)'.format(
        mm('halter_x1'), mm('2 * halter_y'), mm('stift_z + mag_h / 2 + halter_oben - halter_z0')))
    xs, _ = lueft_raster(b)
    frei = min(x * 10 for x in xs) - mm('lueft_d / 2') - mm('halter_x1')
    h.append('{}Magnethalter endet {:.1f} mm vor der ersten Lochspalte im Dach'.format(ok(frei >= 0), frei))

    h.append('Mechanik bewegen (Ändern -> Parameter): tuer_unten = spalt_unten schließt die Tür, '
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
    h.append('Schraublöcher: Dach {} x Ø {:.0f} (in die Oberholme), je Führungsschiene {} x Ø {:.1f} '
             '(je Abschnitt {}), Magnethalter 2 x Ø {:.1f}, Boden 4 x Ø {:.1f} (unten ansenken). '
             'Seitenwände keine. Bohrplan in docs/07'.format(
                 len(s['dach_holm']), mm('pg_loch'), len(s['fuehrung_z']), mm('schraube_loch'),
                 '/'.join(str(len(zs)) for zs in s['fuehrung_abschnitte']),
                 mm('schraube_loch'), mm('schraube_loch')))
    # Bodenschrauben: Abstand zur Türöffnung (Kante der Wange), zur untersten
    # Führungsschraube (kreuzt quer durch das Brett) und zur Seitenwandnut
    by = mm('boden_schraube_y')
    zur_oeff, zur_fs, zur_nut = by - mm('oeffnung_b / 2'), mm('schraube_y') - by, mm('nut_y0') - by
    tief_b = mm('spax_l_boden - span_d')
    h.append('{}Boden in Stirn- und Heckbrett: je Wange eine Spax {:.0f} x {:.0f} von unten bei y = ±{:.0f} mm, '
             '{:.0f} mm in die Kante (vorbohren Ø {:.1f}). Achse {:.1f} mm von der Türöffnung, {:.1f} mm von '
             'der Führungsschraube, {:.1f} mm von der Seitenwandnut'.format(
                 ok(zur_oeff >= 2.5 * mm('spax_d') and abs(zur_fs) >= mm('spax_d') + 4
                    and zur_nut >= mm('schraube_loch') and tief_b >= 20),
                 mm('spax_d'), mm('spax_l_boden'), by, tief_b, mm('vorbohr_kante'),
                 zur_oeff, zur_fs, zur_nut))
    tief_f = mm('spax_l + span_d + x_fuehr')
    rest_f = mm('span_d') - tief_f
    tief_d = mm('spax_l_dach - dach_d')
    rest_d = mm('holm_h') - tief_d
    yd = mm('(holm_y0 + nut_y0) / 2')
    h.append('{}Spax {:.0f} x {:.0f} Führungsschienen: {:.0f} mm ins Stirnbrett, Spitze {:.0f} mm vor '
             'der Rückseite; je Seite eine 4 x 50 bei {:.0f} mm Höhe bis in den Oberholm'.format(
                 ok(rest_f >= 2 and tief_f >= 12 and min(len(zs) for zs in s['fuehrung_abschnitte']) >= 2),
                 mm('spax_d'), mm('spax_l'), tief_f, rest_f, s['fuehrung_holm_z'] * 10))
    h.append('{}Spax {:.0f} x {:.0f} im Dach bei y = ±{:.0f} mm: {:.0f} mm in die Oberholme, Spitze '
             '{:.0f} mm vor der Unterseite, je {:.1f} mm neben Holminnenkante und Nut'.format(
                 ok(rest_d >= 2 and tief_d >= 12 and yd - mm('holm_y0') >= mm('pg_loch')),
                 mm('spax_d'), mm('spax_l_dach'), yd, tief_d, rest_d, yd - mm('holm_y0')))
    spiel = mm('(pg_loch - spax_d) / 2')
    dehnung = mm('dach_x1 + sw_rand') * ALPHA_PC * 40 / 2
    h.append('{}Luft im Loch je Seite {:.1f} mm, Wärmedehnung des Daches bei 40 K je Ende '
             'ca. {:.1f} mm'.format(ok(spiel >= dehnung), spiel, dehnung))
    h.append('Führungsschrauben in {} mm Höhe, keine im Bereich der Dachnut des Stirnbretts'.format(
        ', '.join('{:.0f}'.format(z * 10) for z in s['fuehrung_z'])))
    h += hinweise_elektronik(b)
    h += hinweise_antennen(b) if STUFE == 1 else hinweise_rahmenspule(b)
    h += hinweise_lichtschranken(b)
    h.append('Lüftungs- und Schraublöcher, die geneigte Kamera und die Schrauben unter Füßen, '
             'Lesemodul-Gehäuse und Querträger der Antennenhaube hängen nicht an Parametern, ebenso die '
             'Wahl der Antenne (STUFE): nach Änderung neu ausführen.')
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
            doc.name = '{}_r{}{}'.format(SKRIPT_NAME, REVISION,       # rein kosmetisch
                                         '' if STUFE == 1 else '_Stufe2')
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
        chipleser_aussen_bauen(b)
        if STUFE == 1 and BODENSPULE:
            bodenspule_bauen(b)
        gehaeuse_bauen(b)
        kamera_bauen(b)
        lesemodul_bauen(b)
        kabelkanal_bauen(b)
        if STUFE == 1:
            antennenhauben_bauen(b)
        else:
            spulenhalter_bauen(b)
            kufen_bauen(b)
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
