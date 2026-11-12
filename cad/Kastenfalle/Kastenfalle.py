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
#     Dach und die Bohrlehre_Magnethalter (PLA, ausgeblendet).
#   - Kaufteile: Riegelstift (Stahl), zwei Steckbolzen (Stahl).
#   - Referenz: Hubmagnet als Platzhalter und die REF_-Teile für den
#     Chip-Leser (docs/08): Futternapf, Dachantenne (100 x 100 mm, außen),
#     Bodenspule (Ringspule in einer Kreisnut in der Unterseite des Bodens,
#     vor dem Napf), Röhrchen der Lichtschranken A (Eingang) und B (Napf)
#     außen an beiden Seitenwänden. Ausgeblendet: die Seitenantenne links
#     (Alternative zur Bodenspule), die Rahmenspule um den Kasten (Stufe 2)
#     und die Ring-Antenne innen (entfällt).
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
# Koordinaten: x = Länge (Innenseite Stirnbrett bei 0, Heckbrett bei +x),
# y = Breite (Mitte 0, +y = links, von der Tür aus gesehen), z = Höhe
# (Bodenoberseite = 0).
#
# Mechanik bewegen, unter Ändern -> Parameter:
#   tuer_unten  Türunterkante über Boden: 0 mm = zu, tuer_offen_unten = gespannt
#   riegel_zug  0 mm = Stift ausgefahren, riegel_hub = vom Magneten gezogen
#   tuer_hinten_unten, steck_z  hintere Tür und Steckbolzen (zu / offen halten)
# Alle Maße sind User-Parameter und bauen das Modell live um. Ausnahme: Die
# Lüftungslöcher werden beim Skriptlauf verteilt, nach Änderungen neu ausführen.
#
# Daneben gehört die gleichnamige .manifest-Datei.

import adsk.core, adsk.fusion, traceback, math, os

SKRIPT_NAME = 'Kastenfalle'   # = Dateiname des Skripts
REVISION = 13                 # bei jeder Änderung hochzählen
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

BAURAUM_MM = 256.0            # Bambu Lab A1
EPS = 1e-6                    # cm
G = 9.81                      # m/s²
ALPHA_PC = 65e-6              # Wärmedehnung Polycarbonat, 1/K

# STEP-Export: True schreibt je Teil eine Datei (Dateiname = Teilname) und die
# ganze Falle nach EXPORT_ORDNER. Die REF_-Platzhalter bekommen keine eigene Datei.
STEP_EXPORT = False
EXPORT_ORDNER = os.path.expanduser('~/Desktop/FusionExport/' + SKRIPT_NAME)

# Gliederung im Browser: Gruppe -> Teile. Jedes Teil ist eine Komponente mit
# genau einem Körper. Einträge mit '_' am Ende sind Präfixe.
GRUPPEN = [
    ('Geruest_Spanplatte', ['Boden', 'Stirnbrett', 'Heckbrett', 'Oberholm_']),
    ('Polycarbonat',       ['Dach', 'Seitenwand_', 'Tuer', 'Tuer_hinten']),
    ('Druckteile',         ['Fuehrung_', 'Magnethalter', 'Bohrlehre_']),
    ('Kaufteile',          ['Riegelstift', 'Steckbolzen_']),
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
    ('spule_d',        '200 mm', 'mm', 'Bodenspule: Ø der Nutmitte (Fräszirkel: Radius spule_d / 2 bis Fräsermitte)'),
    ('spule_vor_napf', '40 mm',  'mm', 'Bodenspule: Mitte vor der Napfmitte (sim/vergleich.py --boden)'),
    ('spule_nut_b',    '5 mm',   'mm', 'Bodenspule: Nutbreite, gleicher Fräser wie die Nuten für das Polycarbonat'),
    ('spule_rest',     '6 mm',   'mm', 'Bodenspule: Restdicke des Bodens über der Kreisnut'),
    ('spule_zul_t',    '6 mm',   'mm', 'Bodenspule: Tiefe der Zuleitungsnut (kreuzt unter der Seitenwandnut)'),
    ('spule_draht',    '3 mm',   'mm', 'Bodenspule: Wickelbündel am Nutgrund (Platzhalter, ca. 34 Wdg. 0,3 mm)'),
    # Antennen außen (docs/08), Lage aus der Simulation
    ('ant_a',          '100 mm', 'mm', 'Antenne Kantenlänge (vorhandene Antennen 100 x 100)'),
    ('ant_w',          '6 mm',   'mm', 'Antenne Wickelbreite (Platzhalter, messen)'),
    ('ant_d',          '3 mm',   'mm', 'Antenne Dicke (Platzhalter, messen)'),
    ('ant_x',          '500 mm', 'mm', 'Mitte Dach- und Seitenantenne hinter dem Stirnbrett'),
    ('ant_dach_abst',  '5 mm',   'mm', 'Dachantenne auf Abstandshaltern: Lüftungslöcher bleiben frei'),
    ('ant_seite_z',    '120 mm', 'mm', 'Mitte Seitenantenne über Boden (zwischen den Lochreihen)'),
    ('ant_seite_abst', '2 mm',   'mm', 'Luft Seitenantenne bis Seitenwand'),
    ('rahmen_x',       '525 mm', 'mm', 'Stufe 2: Rahmenspule um den Kasten, zwischen zwei Lochspalten'),
    ('rahmen_t',       '6 mm',   'mm', 'Stufe 2: Drahtführung der Rahmenspule, Breite längs'),
    ('rahmen_w',       '4 mm',   'mm', 'Stufe 2: Drahtführung, Stärke'),
    ('rahmen_abst',    '2 mm',   'mm', 'Stufe 2: Luft Drahtführung bis Kasten'),
    # Lichtschranken A (Eingang) und B (Napf), Sender und Empfänger außen
    ('ls_abst',   '100 mm', 'mm', 'Lichtschranke B vor dem Heckbrett'),
    ('ls_a_x',    '175 mm', 'mm', 'Lichtschranke A hinter dem Stirnbrett'),
    ('ls_z',      '100 mm', 'mm', 'Lichtschranken A und B über Boden'),
    ('ls_loch',   '9 mm',   'mm', 'Bohrung für die M8-Fassung (Zuschnitt-Shop bohrt nur ganze mm)'),
    ('ls_rohr_d', '12 mm',  'mm', 'Röhrchen um Sender bzw. Empfänger außen (Platzhalter)'),
    ('ls_rohr_l', '30 mm',  'mm', 'Röhrchen Länge'),
    # Lüftung in Seitenwänden und Dach (beim Skriptlauf verteilt)
    ('lueft_d',           '10 mm', 'mm', 'Lüftungsloch Ø, höchstens 30 mm; bei ca. 10 mm passt keine Pfote durch'),
    ('lueft_raster',      '50 mm', 'mm', 'Lochabstand längs (Seitenwände und Dach)'),
    ('lueft_raster_quer', '40 mm', 'mm', 'Lochabstand quer im Dach'),
    ('lueft_rand',        '8 mm',  'mm', 'Lochrand mindestens so weit von den Oberholmen'),
    ('lueft_z1',          '30 mm', 'mm', 'untere Lochreihe in den Seitenwänden über Boden'),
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

# Lichtschranken (Name, x, z): A Eingang, B Napf
LICHTSCHRANKEN = [('A', 'ls_a_x', 'ls_z'), ('B', 'ls_x', 'ls_z')]

NEU = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
DAZU = adsk.fusion.FeatureOperations.JoinFeatureOperation
WEG = adsk.fusion.FeatureOperations.CutFeatureOperation

# Material je Körper. Spanplatte und Polycarbonat fehlen in der Bibliothek,
# sie werden wie PLA/PETG als Kopie von "ABS Plastic" mit eigener Dichte angelegt.
MATERIAL_GRUPPEN = [
    ('Spanplatte',   ['Boden', 'Stirnbrett', 'Heckbrett',
                      'Oberholm_links', 'Oberholm_rechts']),
    ('Polycarbonat', ['Dach', 'Seitenwand_links', 'Seitenwand_rechts', 'Tuer', 'Tuer_hinten']),
    ('PETG',         ['Magnethalter',
                      'REF_Ring_Antenne', 'REF_Antenne_Dach', 'REF_Antenne_Seite_links',
                      'REF_Rahmenspule', 'REF_LS_A_links', 'REF_LS_A_rechts',
                      'REF_LS_B_links', 'REF_LS_B_rechts']),
    ('Steel',        ['Riegelstift', 'REF_Hubmagnet', 'Steckbolzen_links', 'Steckbolzen_rechts']),
    ('ABS Plastic',  ['REF_Napf']),
    ('Copper',       ['REF_Bodenspule']),
]
# Durchsicht für das Polymerglas (0 = unsichtbar, 1 = deckend)
DURCHSICHT = {
    'Dach': 0.25, 'Seitenwand_links': 0.25, 'Seitenwand_rechts': 0.25,
    'Tuer': 0.5, 'Tuer_hinten': 0.5,
}
# Körper, deren Name so beginnt, bekommen dieses Material (Abschnitte der Führung)
MATERIAL_PRAEFIX = [('Fuehrung_', 'PETG')]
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
# Eigene Materialien: Name -> (Basis in Bibliothek, Basis-Dichte, Ziel-Dichte) in g/cm³
EIGENE_MATERIALIEN = {
    'PLA':  ('ABS Plastic', 1.06, 1.24),
    'PETG': ('ABS Plastic', 1.06, 1.27),
    # nur in diesem Skript:
    'Spanplatte':   ('ABS Plastic', 1.06, 0.65),
    'Polycarbonat': ('ABS Plastic', 1.06, 1.20),
}

def material_zuweisen(app, design, ziel, name):
    """Setzt das physikalische Material auf `ziel` (BRepBody oder Component)."""
    mat = design.materials.itemByName(name)
    if not mat and name in EIGENE_MATERIALIEN:
        basis_name, d_basis, d_ziel = EIGENE_MATERIALIEN[name]
        basis = _bibliotheksmaterial(app, basis_name)
        if basis:
            mat = design.materials.addByCopy(basis, name)
            prop = adsk.core.FloatProperty.cast(
                mat.materialProperties.itemByName('Density'))
            prop.value *= d_ziel / d_basis      # relativ skalieren, einheitenfrei
    if not mat:
        gefunden = _bibliotheksmaterial(app, name)
        mat = design.materials.addByCopy(gefunden, name) if gefunden else None
    if mat:
        ziel.material = mat
    return mat        # None = nicht gefunden -> Fusion-Default bleibt, kein Abbruch

def _bibliotheksmaterial(app, name):
    """Alle Materialbibliotheken durchsuchen: erst exakter Name, dann Teilstring."""
    libs = app.materialLibraries
    for k in range(libs.count):
        m = libs.item(k).materials.itemByName(name)
        if m:
            return m
    nl = name.lower()
    for k in range(libs.count):
        mats = libs.item(k).materials
        for i in range(mats.count):
            if nl in mats.item(i).name.lower():
                return mats.item(i)
    return None
# -----------------------------------------------------------------------------

# --- Validierung (Standardblock, in jedem Skript identisch) -------------------
def validierungs_bericht(app, design, ui, hinweise=None):
    """Meldet am Skriptende alle Körper mit Masse und Abmessungen per
    messageBox. Scheitert nie – Validierung darf das Skript nicht abbrechen."""
    try:
        zeilen = ['{} (Rev. {})'.format(SKRIPT_NAME, REVISION), '']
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
                zeilen.append('{}{}: {:.1f} g, {:.0f} x {:.0f} x {:.0f} mm{}'.format(
                    praefix, b.name, b.physicalProperties.mass * 1000,
                    gr[0], gr[1], gr[2], status))
        if hinweise:
            zeilen += [''] + list(hinweise)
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
    """Abschnitte einer Führungsschiene: so viele gleich lange, dass jeder auf
    den A1 passt. Gibt (Anzahl, Grenzen als Ausdrücke in z) zurück. Die Anzahl
    steht beim Skriptlauf fest, die Grenzen folgen portal_h live."""
    n = max(1, int(math.ceil(b.mm('portal_h') / (BAURAUM_MM - 6))))
    return n, ['portal_h * {} / {}'.format(k, n) for k in range(n + 1)]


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


def lueftung_bauen(b):
    """Lüftungslöcher nur im Polycarbonat: zwei Reihen in jeder Seitenwand
    (unten und knapp unter den Oberholmen) und ein Feld im Dach zwischen den
    Oberholmen. Gibt (Löcher Seitenwände gesamt, Löcher Dach) zurück."""
    xs, ys = lueft_raster(b)
    seite = [{'x': x, 'z': z} for z in (b.wert('lueft_z1'), b.wert('lueft_z2')) for x in xs]
    b.loecher('Lueftung_Seitenwaende', 'y', seite, 'lueft_d',
              ['Seitenwand_links', 'Seitenwand_rechts'])
    dach = [{'x': x, 'y': y} for y in ys for x in xs]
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
    """Chip-Leser außen am Kasten (docs/08), alles Platzhalter: Dachantenne,
    Seitenantenne links, Röhrchen der Lichtschranken auf beiden Seiten und
    ausgeblendet die Rahmenspule (Stufe 2). Wickelbreite und Dicke der
    Antennen sind geschätzt."""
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
    # Lichtschranken: Röhrchen mit Sender bzw. Empfänger vor den Bohrungen
    for name, x, z in LICHTSCHRANKEN:
        for seite, a0, a1 in (('links', 'pg_aussen', 'pg_aussen + ls_rohr_l'),
                              ('rechts', '-(pg_aussen + ls_rohr_l)', '-pg_aussen')):
            koerper = 'REF_LS_{}_{}'.format(name, seite)
            b.zylinder_achse(koerper, 'y', {'x': x, 'z': z}, 'ls_rohr_d',
                             a0, a1, NEU, koerper)
    # Stufe 2: Drahtführung der Rahmenspule außen um Seitenwände, Dach und Boden
    ya = 'aussen_y + rahmen_abst'
    zu, zo = '-span_d - rahmen_abst', 'innen_h + dach_d + rahmen_abst'
    b.quader('REF_Rahmenspule', 'rahmen_x - rahmen_t / 2', 'rahmen_x + rahmen_t / 2',
             '-({} + rahmen_w)'.format(ya), ya + ' + rahmen_w',
             zu + ' - rahmen_w', zo + ' + rahmen_w', NEU, 'REF_Rahmenspule')
    b.quader('REF_Rahmenspule_Mitte', 'rahmen_x - rahmen_t / 2 - 1 mm', 'rahmen_x + rahmen_t / 2 + 1 mm',
             '-({})'.format(ya), ya, zu, zo, WEG, 'REF_Rahmenspule')
    b.koerper('REF_Rahmenspule').isLightBulbOn = False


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
    # Die Bodenspule ersetzt die Seitenantenne, die bleibt als Alternative im Modell
    b.koerper('REF_Antenne_Seite_links').isLightBulbOn = False


def spule_windungen(d_mm, l_ziel=580e-6, r_buendel_mm=2.0):
    """Startwert der Windungszahl einer Ringspule für l_ziel (WL-134: 580 µH),
    wie sim/feldmodell.py. Immer mit dem LCR-Meter abgleichen."""
    radius = d_mm / 2000.0
    l1 = 4e-7 * math.pi * radius * (math.log(8 * radius / (r_buendel_mm / 1000.0)) - 2)
    return math.sqrt(l_ziel / l1)


def dachloecher_unter_antenne(b):
    """Dachlöcher unter der Dachantenne: (alle, davon unter der Wicklung)."""
    xs, ys = lueft_raster(b)
    r = b.wert('lueft_d') / 2
    ax, aussen, innen = b.wert('ant_x'), b.wert('ant_a / 2'), b.wert('ant_a / 2 - ant_w')
    unter = wicklung = 0
    for x in xs:
        for y in ys:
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


def materialien_und_optik(app, design, b):
    """Material je Körper, Holzoptik für die Spanplatte, Durchsicht fürs Glas.
    Gibt die nicht gefundenen Materialnamen zurück."""
    fehlend = set()
    material = {n: mat for mat, namen in MATERIAL_GRUPPEN for n in namen}
    for name, k in b.alle_koerper():
        mat = material.get(name)
        for praefix, m in MATERIAL_PRAEFIX:
            if mat is None and name.startswith(praefix):
                mat = m
        if mat and not material_zuweisen(app, design, k, mat):
            fehlend.add(mat)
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
    return sorted(fehlend)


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
    h.append('Außen ca. {:.0f} x {:.0f} x {:.0f} mm mit Magnet, Führung, Antennen und '
             'Lichtschranken, ca. {:.1f} kg ohne REF-Teile und Elektronik'.format(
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
    a0, a1 = mm('ant_x - ant_a / 2'), mm('ant_x + ant_a / 2')
    stahl = min(a0 - mm('mag_x0 + mag_l'), mm('innen_l + span_d - steck_tief') - a1)
    h.append('{}Dachantenne (und die ausgeblendete Seitenantenne) {:.0f} x {:.0f} mm von {:.0f} bis {:.0f} mm hinter dem '
             'Stirnbrett, {:.0f} mm vom nächsten Stahlteil (Hubmagnet vorn, Steckbolzen hinten; '
             'mind. 150)'.format(
                 ok(stahl >= 150), mm('ant_a'), mm('ant_a'), a0, a1, stahl))
    unter, wicklung = dachloecher_unter_antenne(b)
    h.append('Dachantenne auf {:.0f} mm Abstandshaltern über {} Dachlöchern, {} davon teils unter '
             'der Wicklung'.format(mm('ant_dach_abst'), unter, wicklung))
    h.append('Rahmenspule und Dach-/Seitenantenne schließen sich aus (Stufe 2 statt Stufe 1), '
             'sie überschneiden sich im Modell.')
    s0, s1 = mm('ant_seite_z - ant_a / 2'), mm('ant_seite_z + ant_a / 2')
    reihe1, reihe2 = mm('lueft_z1 + lueft_d / 2'), mm('lueft_z2 - lueft_d / 2')
    h.append('{}Seitenantenne links (ausgeblendet) von {:.0f} bis {:.0f} mm Höhe, zwischen den Lochreihen '
             '(bis {:.0f} und ab {:.0f} mm)'.format(
                 ok(reihe1 < s0 and s1 < reihe2), s0, s1, reihe1, reihe2))
    ant_aussen = mm('pg_aussen + ant_seite_abst + ant_d')
    h.append('{}Seitenantenne liegt in der Vertiefung: Außenseite {:.1f} mm, Holz {:.1f} mm '
             'neben der Mitte'.format(ok(ant_aussen <= mm('aussen_y')), ant_aussen, mm('aussen_y')))
    h.append('Seitenantenne links ist ausgeblendet: Die Bodenspule ersetzt sie (docs/08), sie bleibt '
             'als Alternative im Modell.')
    # Bodenspule: Kreisnut von unten, Abstände zu Seitenwandnut, Bodenschrauben und Heckbrett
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
    zur_a = a0 - mm('ls_a_x + ls_rohr_d / 2')
    zur_b = mm('ls_x - ls_rohr_d / 2') - a1
    luft_rueck = mm('innen_l - napf_x - napf_d / 2')
    h.append('{}Lichtschranke A {:.0f} und B {:.0f} mm hinter dem Stirnbrett, {:.0f} mm hoch, '
             '{:.0f} bzw. {:.0f} mm Abstand zu den Antennen; Napf bis Heckbrett {:.0f} mm'.format(
                 ok(min(zur_a, zur_b, luft_rueck) > 0 and mm('ls_z') > mm('napf_h')),
                 mm('ls_a_x'), mm('ls_x'), mm('ls_z'), zur_a, zur_b, luft_rueck))
    xs, _ = lueft_raster(b)
    rx = mm('rahmen_x')
    rahmen_frei = min(abs(rx - x * 10) for x in xs) - mm('lueft_d / 2 + rahmen_t / 2')
    h.append('{}Rahmenspule (Stufe 2, ausgeblendet) bei {:.0f} mm, {:.1f} mm Luft zum nächsten '
             'Seitenloch, Querschnitt innen {:.0f} x {:.0f} mm'.format(
                 ok(rahmen_frei >= 0), rx, rahmen_frei, mm('2 * (aussen_y + rahmen_abst)'),
                 mm('innen_h + dach_d + span_d + 2 * rahmen_abst')))
    h.append('Ring-Antenne innen ist ausgeblendet: Sie entfällt, die Antennen sitzen außen (docs/08).')

    # Druckteile
    n, _ = fuehrung_abschnitte(b)
    abschnitt = mm('portal_h') / n
    h.append('{}Führungsschiene je Seite {} Abschnitte à {:.0f} x {:.1f} x {:.1f} mm{}, Schlitz '
             '{:.0f} mm breit, {:.0f} mm tief; flach auf der Rückseite drucken'.format(
                 ok(abschnitt <= BAURAUM_MM - 4), n, abschnitt, mm('aussen_y - fuehr_y0'),
                 mm('-span_d - x_fuehr'),
                 ' – passt auf den A1' if abschnitt <= BAURAUM_MM - 4 else ' – ZU LANG für den A1!',
                 mm('spalt_d'), mm('schlitz_y - fuehr_y0')))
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
    # Stahlschrauben nah an den Antennen verstimmen sie, Köpfe dürfen die
    # Drahtführung der Rahmenspule nicht berühren
    ax0, ax1, ah = mm('ant_x - ant_a / 2'), mm('ant_x + ant_a / 2'), mm('ant_a / 2')
    zu_ant = min(abstand_rechteck(x * 10, y * 10, ax0, ax1, -ah, ah) for x, y in s['dach_holm'])
    rx = mm('rahmen_x')
    zu_rahmen = min(abs(x * 10 - rx) for x, _ in s['dach_holm']) - mm('scheibe_d / 2 + rahmen_t / 2')
    h.append('{}Dachschrauben mind. {:.0f} mm von der Dachantenne (nach dem Anbau abstimmen), '
             'Unterlegscheiben {:.0f} mm von der Rahmenspule'.format(
                 ok(zu_ant >= 30 and zu_rahmen >= 0), zu_ant, zu_rahmen))
    h.append('Lüftungs- und Schraublöcher hängen nicht an Parametern: nach Änderung neu ausführen.')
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
            doc.name = '{}_r{}'.format(SKRIPT_NAME, REVISION)   # rein kosmetisch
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
        bodenspule_bauen(b)
        bohrlehre_magnethalter(app, design, b)

        # 4) Material und Optik
        fehlend = materialien_und_optik(app, design, b)

        # 5) Ergebnis einpassen und Bericht ausgeben
        app.activeViewport.fit()
        hinweise = hinweise_sammeln(b, anzahl_loecher)
        hinweise += step_export(design, b)
        if fehlend:
            hinweise.append('! Material nicht gefunden (Fusion-Default bleibt): ' + ', '.join(fehlend))
        if b.ungebunden:
            hinweise.append('! Nicht parametrisch gebunden: ' + ', '.join(b.ungebunden))
        if b.ausgelassen:
            hinweise.append('! Schnitt ohne Treffer, nicht angelegt: ' + ', '.join(b.ausgelassen))
        validierungs_bericht(app, design, ui, hinweise=hinweise)

    except:
        if ui:
            ui.messageBox('Skript fehlgeschlagen:\n{}'.format(
                traceback.format_exc()))
