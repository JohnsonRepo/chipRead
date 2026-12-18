# ChipLeser_Fraestest.py – zwei Teststationen: Antenne in eine Spanplatte gefräst
#
# Erzeugt ein neues Dokument (Bauteil, mehrere Körper). Zwei Spanplatten, auf
# denen eine Katze ohne Falle frisst, die Antenne sitzt von unten eingefräst
# unter dem Napf (docs/13-fraestest.md, sim/fraestest.py):
#   - Platte_R: Tasche für die gekaufte Antenne 100 x 100 mm, darin das
#     Fuellstueck_R. Es drückt die Antenne an den Taschengrund, stützt die
#     6 mm dünne Stelle und schließt bündig mit der Unterseite ab.
#   - Platte_K: Kreisnut Ø 160 mm (Nutmitte) für eine selbst gewickelte
#     Ringspule. Der Draht wird nicht in die Nut gewickelt, sondern auf den
#     Spulentraeger_K: ein Ring mit Wickelraum nach außen, der in die Nut
#     gesteckt wird und wieder herausgenommen werden kann. Sein Steg reicht bis
#     zur Unterseite, so liegt die Wicklung immer am Nutgrund.
#   - Wickelkern: Rad, auf das der Spulenträger zum Wickeln gesteckt wird.
#   - Elektronikhalter_R / _K (gleiches Teil, 2 x drucken): an der Plattenkante
#     rechts von der Katze. Lesemodul auf vier Eckauflagen unter der Haube,
#     9-V-Block in einer Wanne mindestens 15 cm von der Wicklung entfernt. Die
#     Zuleitung der Antenne läuft verdeckt aus der Nut in den Halter.
#   - Chipwinkel: Halter für den Test-Transponder. Je nach Auflagefläche liegt
#     der Chip waagerecht, 30° (60°) geneigt oder senkrecht, die Chipmitte
#     immer gleich hoch über der Unterlage.
#   - Bohrlehre_Elektronikhalter (ausgeblendet): Schraublöcher in der
#     Plattenkante, bezogen auf die Mitte der Zuleitungsnut.
#   - REF_...: Platzhalter für Antenne, Wicklung, Napf, Lesemodul, Batterie.
#
# Koordinaten: x = Laufrichtung der Katze (Vorderkante der Platte bei x = 0,
# die Katze kommt von dort), y quer (+y = links der Katze), z = 0 ist die
# Plattenoberseite, die Platten liegen bei z = -span_d auf dem Boden.
# Platte K liegt mittig auf y = 0, Platte R daneben bei y = abstand_y.
#
# Die Teile sitzen im Modell dort, wo sie eingebaut sind. Zum Drucken im
# Slicer auf die im Bericht genannte Fläche legen.
#
# Alle Maße sind User-Parameter (Ändern -> Parameter). Quader, Zylinder und
# Ringe hängen über Skizzenbemaßungen an den Parametern und bauen sich live
# um. Ausnahmen: Der Querschnitt des Spulenträgers und der Chipwinkel werden
# beim Skriptlauf gesetzt. Nach Änderungen an nut_b, nut_spalt, ring_d, rest,
# sp_* oder winkel_h die Werte oben im Skript eintragen und neu ausführen.
#
# Ohne Fusion prüfen: python3 pruefen.py (Maße, Überschneidungen, Bericht) und
# python3 trockenlauf.py (run() gegen eine Attrappe der Fusion-API).
# Fräszeichnung: python3 fraesplan.py.
# Daneben gehört die gleichnamige .manifest-Datei.

import adsk.core, adsk.fusion, traceback, math, os

SKRIPT_NAME = 'ChipLeser_Fraestest'    # = Dateiname des Skripts
REVISION = 2                           # bei jeder Änderung hochzählen
# r1: Platte R mit Tasche und Füllstück, Platte K mit Kreisnut, Spulenträger
#     und Wickelkern, Elektronikhalter mit Haube, Chipwinkel.
# r2: Neuer Materialblock (03.12.2026, gleich in allen Skripten, cad/standardbloecke.py),
#     den der Frästest seit 27.11.2026 nicht hatte. Materialien stehen in MATERIALIEN
#     (englische und deutsche Suchnamen), die Dichte wird auf den Tabellenwert gestellt
#     und am Körper nachgemessen, Probleme stehen mit "!" oben im Validierungsbericht.
#     MATERIAL heißt jetzt MATERIAL_PRAEFIX wie in den anderen Skripten, die eigene
#     Meldung "Material nicht gefunden" entfällt. Geometrie unverändert, nichts neu
#     fräsen oder drucken.

BAURAUM_MM = 256.0                     # Bambu Lab A1
EPS = 1e-6                             # cm
L_ZIEL = 580e-6                        # Induktivität der WL-134-Antenne [H], ungemessen

# STL-Export: True schreibt die Druckteile nach EXPORT_ORDNER.
STL_EXPORT = False
EXPORT_ORDNER = os.path.expanduser('~/Desktop/FusionExport/' + SKRIPT_NAME)
# (Körper, Stück). Halter und Haube sind an beiden Platten gleich.
DRUCKTEILE = [('Fuellstueck_R', 1), ('Spulentraeger_K', 1), ('Wickelkern', 1),
              ('Elektronikhalter_K', 2), ('Haube_K', 2), ('Chipwinkel', 1)]

# (Name, Ausdruck, Einheit, Kommentar). Kaufteilmaße sind Händler- bzw.
# Nutzerangaben und ungeprüft, bis sie am realen Teil gemessen sind.
PARAMETER = [
    # Spiele (druckgerecht.md), diametral
    ('spiel_gleit',  '0.2 mm', 'mm', 'Gleitpassung, diametral'),
    ('spiel_locker', '0.4 mm', 'mm', 'Montagespiel: Modultasche, Batteriewanne'),
    # Spanplatten, beide gleich
    ('span_d',    '19 mm',  'mm', 'Spanplatte, wie der Boden der Kastenfalle'),
    ('platte_l',  '450 mm', 'mm', 'Plattenlänge in Laufrichtung der Katze'),
    ('platte_b',  '250 mm', 'mm', 'Plattenbreite (Innenbreite der Kastenfalle)'),
    ('rest',      '6 mm',   'mm', 'Restdicke über Tasche und Kreisnut (Kastenfalle: spule_rest)'),
    ('ant_x',     '270 mm', 'mm', 'Antennenmitte ab Vorderkante der Platte'),
    ('zul_b',     '5 mm',   'mm', 'Zuleitungsnut: Breite (Fräser)'),
    ('zul_t',     '6 mm',   'mm', 'Zuleitungsnut: Tiefe von unten'),
    ('abstand_y', '350 mm', 'mm', 'Mittenabstand der beiden Platten (nur Lage im Modell)'),
    # Napf (Platzhalter) und Marken auf der Oberseite
    ('napf_d',       '120 mm', 'mm', 'Napf Ø (Kunststoff oder Keramik, kein Edelstahl)'),
    ('napf_h',       '40 mm',  'mm', 'Napf Höhe'),
    ('napf_schritt', '50 mm',  'mm', 'Marken für die Napfmitte: 0, 1 und 2 Schritte hinter der Antennenmitte'),
    # Platte R: gekaufte Antenne in einer Tasche
    ('ant_a',         '100 mm', 'mm', 'Antenne außen (Händler 97, im Prüfstand 100,5: nachmessen)'),
    ('ant_w',         '6 mm',   'mm', 'Antenne: Breite der Wicklung (Platzhalter, messen)'),
    ('ant_d',         '3 mm',   'mm', 'Antenne: Dicke (Platzhalter, messen)'),
    ('tasche_luft',   '1 mm',   'mm', 'Tasche größer als die Antenne, je Seite'),
    ('fuell_spalt',   '0.5 mm', 'mm', 'Luft zwischen Füllstück und Taschenwand, je Seite'),
    ('fuell_ecke',    '8 mm',   'mm', 'Füllstück: ausgesparte Ecken (Fräserradius der Tasche, Schacht für die Zuleitung)'),
    ('fuell_polster', '1 mm',   'mm', 'Luft unter der Antenne für einen Streifen Moosgummi'),
    ('kern_luft',     '1.5 mm', 'mm', 'Luft zwischen Kern und Innenkante der Wicklung'),
    ('kern_spalt',    '0.3 mm', 'mm', 'Luft zwischen Kern und Taschengrund'),
    ('griff_d',       '22 mm',  'mm', 'Griffloch in der Mitte des Füllstücks'),
    # Platte K: Ringspule auf einem Spulenträger in einer Kreisnut
    ('ring_d',     '160 mm', 'mm', 'Kreisnut: Ø der Nutmitte (Fräszirkel: Radius ring_d / 2 bis Fräsermitte)'),
    ('nut_b',      '5 mm',   'mm', 'Kreisnut: Breite (Fräser-Ø, mit zweitem Durchgang breiter)'),
    ('nut_spalt',  '0.5 mm', 'mm', 'Luft zwischen Spulenträger und Nutwand, je Seite'),
    ('sp_steg',    '1.2 mm', 'mm', 'Spulenträger: Steg an der Innenseite'),
    ('sp_flansch', '0.8 mm', 'mm', 'Spulenträger: flacher Flansch am Nutgrund'),
    ('sp_kanal',   '2 mm',   'mm', 'Spulenträger: Wickelraum am Steg, in Achsrichtung'),
    ('sp_rand',    '0.8 mm', 'mm', 'Spulenträger: schräger Flansch, Dicke an der Außenkante'),
    ('sp_luft',    '0.3 mm', 'mm', 'Spulenträger endet so weit über der Plattenunterseite'),
    ('sp_kerbe',   '3.2 mm', 'mm', 'Kerbe im schrägen Flansch für die Spulenenden'),
    ('draht_b',    '2.4 mm', 'mm', 'Wickelbündel, Kantenlänge (Platzhalter)'),
    ('draht_d',    '0.3 mm', 'mm', 'Kupferlackdraht, Kupfer-Ø'),
    ('zentrum_d',  '4 mm',   'mm', 'Loch für den Dorn des Fräszirkels'),
    ('zentrum_t',  '8 mm',   'mm', 'Tiefe des Zirkellochs (darf oben nicht durchkommen)'),
    # Wickelkern
    ('wk_spiel',     '0.4 mm', 'mm', 'Wickelkern: Spiel im Spulenträger, diametral'),
    ('wk_rand',      '3 mm',   'mm', 'Wickelkern: Kranzdicke'),
    ('wk_lippe',     '1.6 mm', 'mm', 'Wickelkern: Lippe, auf der der Spulenträger aufliegt'),
    ('wk_h',         '13 mm',  'mm', 'Wickelkern: Kranzhöhe über der Lippe'),
    ('wk_speiche_b', '10 mm',  'mm', 'Wickelkern: Speichenbreite'),
    ('wk_speiche_d', '4 mm',   'mm', 'Wickelkern: Speichendicke'),
    ('wk_nabe_d',    '28 mm',  'mm', 'Wickelkern: Nabe Ø'),
    ('wk_nabe_h',    '12 mm',  'mm', 'Wickelkern: Höhe von Nabe und Kurbelauge'),
    ('wk_loch',      '8.2 mm', 'mm', 'Wickelkern: Achsloch und Kurbelloch (Schraube M8 oder Stift)'),
    ('wk_kurbel_r',  '45 mm',  'mm', 'Wickelkern: Kurbelloch, Abstand von der Achse'),
    ('wk_kurbel_d',  '20 mm',  'mm', 'Wickelkern: Kurbelauge Ø'),
    ('wk_y',         '290 mm', 'mm', 'Wickelkern: Lage im Modell neben Platte K'),
    # Lesemodul WL-134-Bauart und Modulhalter wie am Prüfstand Rev. 6
    ('mod_b',        '33 mm',  'mm', 'Lesemodul Platine, Kantenlänge (Nutzerangabe 33 x 33 mm)'),
    ('mod_pcb',      '1.6 mm', 'mm', 'Lesemodul Platinendicke'),
    ('mod_bauhoehe', '12 mm',  'mm', 'Lesemodul: Bauteile über der Platine (Platzhalter, messen)'),
    ('modul_hoehe',  '12 mm',  'mm', 'Halterboden bis Unterseite Modulplatine (wie Prüfstand)'),
    ('mod_wand',     '2 mm',   'mm', 'Wand der Eckauflagen außen um die Platine'),
    ('mod_auflage',  '3 mm',   'mm', 'Eckauflage unter der Platine'),
    ('mod_kragen',   '2.5 mm', 'mm', 'Eckwand über der Auflage (Platine 1,6 mm)'),
    # 9-V-Block, Höchstmaße nach IEC (6LR61 / 6F22), liegt flach in der Wanne
    ('bat_l',      '48.5 mm', 'mm', '9-V-Block Länge mit Kontakten (Höchstmaß)'),
    ('bat_b',      '26.5 mm', 'mm', '9-V-Block Breite (Höchstmaß)'),
    ('bat_t',      '17.5 mm', 'mm', '9-V-Block Dicke (Höchstmaß)'),
    ('bat_wand',   '2 mm',    'mm', 'Wand der Batteriewanne'),
    ('bat_rand_h', '10 mm',   'mm', 'Höhe der Wannenwand über dem Halterboden'),
    ('bat_clip_b', '16 mm',   'mm', 'Öffnung in der Wannenwand für den Batterieclip'),
    ('bat_loch_d', '12 mm',   'mm', 'Loch im Halterboden zum Herausdrücken der Batterie'),
    ('bat_abst',   '170 mm',  'mm', 'Kabelaustritt bis Batteriemitte: Batterie mind. 15 cm von der Wicklung'),
    # Elektronikhalter an der Plattenkante
    ('eh_boden',    '3 mm',   'mm', 'Elektronikhalter: Bodendicke'),
    ('eh_flansch',  '3 mm',   'mm', 'Elektronikhalter: Flansch an der Plattenkante'),
    ('eh_oben',     '1 mm',   'mm', 'Flansch endet so weit unter der Plattenoberseite'),
    ('eh_rand',     '1.4 mm', 'mm', 'Halterboden außen neben der Haube'),
    ('eh_ueber',    '10 mm',  'mm', 'Halter reicht so weit über die vordere Schraube hinaus'),
    ('schlitz_b',   '10 mm',  'mm', 'Kabelschlitz in Flansch und Halterboden: Breite'),
    ('schlitz_v',   '15 mm',  'mm', 'Kabelschlitz: reicht so weit von der Plattenkante in den Halter'),
    ('schlitz_h',   '8 mm',   'mm', 'Kabelschlitz: Höhe im Flansch ab Boden'),
    ('schraube_d',  '4 mm',   'mm', 'Loch im Flansch für Schraube 3,5 x 20 in die Plattenkante'),
    ('schraube_1',  '45 mm',  'mm', 'hintere Schraube: Abstand vor dem Kabelaustritt'),
    ('schraube_2',  '206 mm', 'mm', 'vordere Schraube: Abstand vor dem Kabelaustritt (vor der Batteriewanne)'),
    ('rippe_b',     '2 mm',   'mm', 'Rippen des Kabelkanals: Breite'),
    ('rippe_h',     '3 mm',   'mm', 'Rippen des Kabelkanals: Höhe (flach, der Schraubendreher muss darüber)'),
    ('kanal_b',     '8 mm',   'mm', 'Kabelkanal zwischen den Rippen'),
    # Haube über dem Lesemodul
    ('haube_wand',      '1.6 mm', 'mm', 'Haube: Wand'),
    ('haube_decke',     '0.8 mm', 'mm', 'Haube: Decke (dünn, die LED des Moduls scheint durch helles Filament)'),
    ('haube_spiel',     '0.6 mm', 'mm', 'Haube: Spiel um die Eckauflagen, diametral'),
    ('haube_luft',      '0.4 mm', 'mm', 'Luft zwischen Haube und Flansch'),
    ('haube_kabel',     '10 mm',  'mm', 'Haube: Kabelöffnung zur Batterie, Breite'),
    ('haube_kabel_h',   '6 mm',   'mm', 'Haube: Kabelöffnung, Höhe'),
    ('haube_schlitz_l', '20 mm',  'mm', 'Haube: Lüftungsschlitze, Länge'),
    ('haube_schlitz_b', '2.5 mm', 'mm', 'Haube: Lüftungsschlitze, Breite'),
    ('haube_schlitz_v', '8 mm',   'mm', 'Haube: Lüftungsschlitze, Abstand von der Mitte'),
    # Chipwinkel für den Test-Transponder
    ('winkel_h',     '10 mm',   'mm', 'Chipwinkel: Chipmitte über der Auflage, in jeder Lage gleich'),
    ('winkel_dicke', '20 mm',   'mm', 'Chipwinkel: Dicke'),
    ('chip_g_l',     '12.6 mm', 'mm', 'Chipnut für 2 x 12 mm: Länge'),
    ('chip_g_b',     '2.4 mm',  'mm', 'Chipnut für 2 x 12 mm: Breite und Tiefe'),
    ('chip_k_l',     '8.6 mm',  'mm', 'Chipnut für 1,4 x 8 mm: Länge'),
    ('chip_k_b',     '1.8 mm',  'mm', 'Chipnut für 1,4 x 8 mm: Breite und Tiefe'),
    ('wi_x',         '60 mm',   'mm', 'Chipwinkel: Lage im Modell (x)'),
    ('wi_y',         '-300 mm', 'mm', 'Chipwinkel: Lage im Modell (y)'),
]

# Abgeleitete Größen – nicht direkt ändern, sie folgen den Parametern oben.
ABGELEITET = [
    ('z_u',      '-span_d',                  'Plattenunterseite = Boden (z), Oberseite bei z = 0'),
    ('tasche_t', 'span_d - rest',            'Tiefe von Tasche und Kreisnut ab Unterseite'),
    ('mitte_r',  'abstand_y',                'Mittellinie der Platte R (y), Platte K liegt auf y = 0'),
    ('kante_r',  'abstand_y - platte_b / 2', 'Platte R: Kante zum Elektronikhalter (y)'),
    ('kante_k',  '-platte_b / 2',            'Platte K: Kante zum Elektronikhalter (y)'),
    # Platte R
    ('tasche_h',   'ant_a / 2 + tasche_luft',             'halbe Tasche'),
    ('fuell_h',    'tasche_h - fuell_spalt',              'halbes Füllstück'),
    ('fuell_arm',  'fuell_h - fuell_ecke',                'halbe Breite der Füllstück-Arme'),
    ('fuell_oben', '-rest - ant_d - fuell_polster',       'Füllstück: Fläche unter der Antenne (z)'),
    ('kern_h',     'ant_a / 2 - ant_w - kern_luft',       'halber Kern'),
    ('kern_oben',  '-rest - kern_spalt',                  'Oberseite des Kerns (z)'),
    ('zul_x_r',    'ant_x - tasche_h + fuell_ecke / 2',   'Zuleitungsnut R: Fräsermitte (x), mündet in den Eckschacht'),
    # Platte K
    ('sp_ri',    'ring_d / 2 - nut_b / 2 + nut_spalt',           'Spulenträger: Innenradius'),
    ('sp_ra',    'ring_d / 2 + nut_b / 2 - nut_spalt',           'Spulenträger: Außenradius'),
    ('sp_rs',    'sp_ri + sp_steg',                              'Spulenträger: Grund des Wickelraums (Radius)'),
    ('sp_tiefe', 'sp_ra - sp_rs',                                'Spulenträger: Wickelraum radial'),
    ('sp_kopf',  'sp_flansch + sp_kanal + sp_tiefe + sp_rand',   'Spulenträger: Höhe von Wickelraum und Flanschen'),
    ('sp_unten', '-span_d + sp_luft',                            'Spulenträger: Unterkante des Stegs (z)'),
    ('zul_x_k',  'ant_x - 0.3 * ring_d',                         'Zuleitungsnut K: Fräsermitte (x)'),
    ('zul_y_k',  '0.4 * ring_d',                                 'Zuleitungsnut K: trifft die Nutmitte so weit neben der Mittellinie (3-4-5-Dreieck)'),
    # Elektronikhalter. v = Abstand von der Plattenkante nach außen.
    ('mod_y',   '(mod_b + spiel_locker) / 2',                    'halbe Modultasche'),
    ('haube_i', 'mod_y + mod_wand + haube_spiel / 2',            'Haube: halbe Innenweite'),
    ('haube_a', 'haube_i + haube_wand',                          'Haube: halbe Außenweite'),
    ('mod_v',   'eh_flansch + haube_luft + haube_a',             'Modulmitte: Abstand von der Plattenkante'),
    ('eh_b',    'mod_v + haube_a + eh_rand',                     'Elektronikhalter: Breite ab Plattenkante'),
    ('eh_l',    'schraube_2 + eh_ueber + haube_a + 2 mm',        'Elektronikhalter: Länge'),
    ('bat_xi',  '(bat_l + spiel_locker) / 2',                    'Batteriewanne innen, halbe Länge'),
    ('bat_yi',  '(bat_b + spiel_locker) / 2',                    'Batteriewanne innen, halbe Breite'),
    ('bat_xa',  'bat_xi + bat_wand',                             'Batteriewanne außen, halbe Länge'),
    ('bat_ya',  'bat_yi + bat_wand',                             'Batteriewanne außen, halbe Breite'),
    ('haube_oben', 'z_u + eh_boden + modul_hoehe + mod_pcb + mod_bauhoehe + 1 mm + haube_decke',
     'Oberkante der Haube (z)'),
]

NEU = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
DAZU = adsk.fusion.FeatureOperations.JoinFeatureOperation
WEG = adsk.fusion.FeatureOperations.CutFeatureOperation

# Station, Mittellinie (y), Kante zum Elektronikhalter (y), Kabelaustritt (x)
STATIONEN = (('R', 'mitte_r', 'kante_r', 'zul_x_r'),
             ('K', '0 mm', 'kante_k', 'zul_x_k'))

# Material nach dem Namensanfang, der erste passende Eintrag gilt. Die Namen sind
# Schlüssel in MATERIALIEN (Standardblock Materialien).
MATERIAL_PRAEFIX = [('Platte_', 'Spanplatte'), ('REF_Spule_', 'Copper'), ('REF_', 'ABS Plastic'), ('', 'PLA')]
HOLZ_OPTIK = ['Particle', 'Chipboard', 'OSB', 'Pine', 'Oak', 'Wood', 'Eiche', 'Kiefer', 'Holz']


def P(x_cm, y_cm):
    return adsk.core.Point3D.create(x_cm, y_cm, 0)


def VI(ausdruck):
    return adsk.core.ValueInput.createByString(ausdruck)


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

# --- Bohrlehre (Skill-Helper) -------------------------------------------------
def bohrlehre_erzeugen(app, design, root, ebene, punkte_xy_cm, name,
                       loch_mm=3.4, dicke_mm=3.0, rand_mm=8.0):
    """Dünne Lehrenplatte mit Durchgangslöchern an punkte_xy_cm
    (Liste von (x, y) in cm, im Koordinatensystem von `ebene`).
    Wird benannt, bekommt PLA und ist danach ausgeblendet."""
    sk = root.sketches.add(ebene)
    sk.name = 'Skizze_Bohrlehre_' + name
    kreise = sk.sketchCurves.sketchCircles
    for x, y in punkte_xy_cm:
        kreise.addByCenterRadius(
            adsk.core.Point3D.create(x, y, 0), loch_mm / 20.0)
    xs = [p[0] for p in punkte_xy_cm]
    ys = [p[1] for p in punkte_xy_cm]
    r = rand_mm / 10.0
    sk.sketchCurves.sketchLines.addTwoPointRectangle(
        adsk.core.Point3D.create(min(xs) - r, min(ys) - r, 0),
        adsk.core.Point3D.create(max(xs) + r, max(ys) + r, 0))
    prof = max((sk.profiles.item(i) for i in range(sk.profiles.count)),
               key=lambda p: p.areaProperties().area)   # Platte inkl. Löcher
    ext = root.features.extrudeFeatures.addSimple(
        prof, adsk.core.ValueInput.createByReal(dicke_mm / 10.0),
        adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    lehre = ext.bodies.item(0)
    lehre.name = 'Bohrlehre_' + name
    material_zuweisen(app, design, lehre, 'PLA')
    lehre.isLightBulbOn = False   # Konvention: standardmäßig ausgeblendet
    return lehre
# -----------------------------------------------------------------------------


class Bauer:
    """Baut Quader, senkrechte Zylinder und Ringe aus Parameter-Ausdrücken.
    Die Skizzen liegen auf XY; Lage und Größe hängen über Bemaßungen an den
    Ausdrücken, die Höhe über Startversatz und Tiefe. Dazu drei Formen, deren
    Umriss beim Skriptlauf festliegt: Prisma (Vieleck auf XY), Drehteil
    (Querschnitt um eine senkrechte Achse) und Löcher quer in y-Richtung."""

    def __init__(self, design, root):
        self.root = root
        self.um = design.unitsManager
        self.ungebunden = []        # Skizzen, deren Bemaßung nicht gesetzt werden konnte

    def wert(self, ausdruck):
        """Ausdruck -> interner Wert in cm."""
        return self.um.evaluateExpression(ausdruck, 'mm')

    def mm(self, ausdruck):
        return self.wert(ausdruck) * 10.0

    def koerper(self, name):
        return self.root.bRepBodies.itemByName(name)

    def _skizze(self, ebene, name):
        sk = self.root.sketches.add(ebene)
        try:
            sk.name = name
        except:
            pass
        return sk

    def quader(self, name, x0, x1, y0, y1, z0, z1, op, koerper):
        """op NEU: neuer Körper namens `koerper`; DAZU/WEG: wirkt nur auf `koerper`."""
        sk = self._skizze(self.root.xYConstructionPlane, name)
        x = [(x0, self.wert(x0)), (x1, self.wert(x1))]
        y = [(y0, self.wert(y0)), (y1, self.wert(y1))]
        linien = sk.sketchCurves.sketchLines.addTwoPointRectangle(
            P(x[0][1], y[0][1]), P(x[1][1], y[1][1]))
        try:
            self._rechteck_binden(sk, linien, x, y)
        except:
            self.ungebunden.append(name)
        return self.extrudieren(sk.profiles.item(0), name, z0, z1, op, koerper)

    def zylinder(self, name, cx, cy, d, z0, z1, op, koerper, d_innen=None):
        """Senkrechter Zylinder, mit d_innen ein Ring."""
        sk = self._skizze(self.root.xYConstructionPlane, name)
        wx, wy, wd = self.wert(cx), self.wert(cy), self.wert(d)
        kreise = sk.sketchCurves.sketchCircles
        aussen = kreise.addByCenterRadius(P(wx, wy), wd / 2)
        innen = kreise.addByCenterRadius(P(wx, wy), self.wert(d_innen) / 2) if d_innen else None
        try:
            dims = sk.sketchDimensions
            dd = dims.addDiameterDimension(aussen, P(wx + wd, wy + wd))
            dd.parameter.expression = d
            if innen:
                sk.geometricConstraints.addConcentric(aussen, innen)
                di = dims.addDiameterDimension(innen, P(wx + wd / 3, wy - wd / 3))
                di.parameter.expression = d_innen
            self._lage_binden(sk, aussen.centerSketchPoint, (cx, wx), (cy, wy))
        except:
            self.ungebunden.append(name)
        profil = sk.profiles.item(0)
        if innen:       # der Ring ist das Profil mit zwei Rändern
            for i in range(sk.profiles.count):
                if sk.profiles.item(i).profileLoops.count == 2:
                    profil = sk.profiles.item(i)
        return self.extrudieren(profil, name, z0, z1, op, koerper)

    def prisma(self, name, punkte, z0, z1, op, koerper):
        """Senkrechtes Prisma über einem Vieleck. punkte: Liste (x, y) in cm,
        liegt beim Skriptlauf fest. Nur z0 und z1 hängen an Parametern."""
        sk = self._skizze(self.root.xYConstructionPlane, name)
        self._vieleck(sk, [P(x, y) for x, y in punkte])
        return self.extrudieren(sk.profiles.item(0), name, z0, z1, op, koerper)

    def drehteil(self, name, cx, profil, op, koerper):
        """Drehteil um die senkrechte Achse durch (cx, y = 0). profil: Liste
        (Radius, z) in cm, geschlossenes Vieleck, liegt beim Skriptlauf fest."""
        sk = self._skizze(self.root.xZConstructionPlane, name)
        abb, _ = self._abbildung(sk, 'y')
        (mu, vu), (mv, vv) = abb['u'], abb['v']
        wx = self.wert(cx)

        def s(x, z):
            m = {'x': x, 'z': z}
            return P(vu * m[mu], vv * m[mv])

        self._vieleck(sk, [s(wx + r, z) for r, z in profil])
        zs = [z for _, z in profil]
        achse = sk.sketchCurves.sketchLines.addByTwoPoints(
            s(wx, min(zs) - 1.0), s(wx, max(zs) + 1.0))
        achse.isConstruction = True
        rev = self.root.features.revolveFeatures
        ri = rev.createInput(sk.profiles.item(0), achse, op)
        ri.setAngleExtent(False, VI('360 deg'))
        if op != NEU:
            ri.participantBodies = [self.koerper(koerper)]
        return self._fertig(rev.add(ri), name, op, koerper)

    def loch_y(self, name, cx, cz, d, y0, y1, koerper):
        """Loch quer in y-Richtung von y0 bis y1, Mitte bei (cx, cz)."""
        sk = self._skizze(self.root.xZConstructionPlane, name)
        abb, n_vz = self._abbildung(sk, 'y')
        mitte = {'x': cx, 'z': cz}
        lage = []
        for k in ('u', 'v'):
            m, vz = abb[k]
            ausdruck = mitte[m] if vz > 0 else '-({})'.format(mitte[m])
            lage.append((ausdruck, self.wert(ausdruck)))
        (_, wu), (_, wv) = lage
        wd = self.wert(d)
        kreis = sk.sketchCurves.sketchCircles.addByCenterRadius(P(wu, wv), wd / 2)
        try:
            dd = sk.sketchDimensions.addDiameterDimension(kreis, P(wu + wd, wv + wd))
            dd.parameter.expression = d
            self._lage_binden(sk, kreis.centerSketchPoint, lage[0], lage[1])
        except:
            self.ungebunden.append(name)
        ext = self.root.features.extrudeFeatures
        ei = ext.createInput(sk.profiles.item(0), WEG)
        # Normale der Skizze in +y: Start bei y0; in -y: Start bei y1
        start = y0 if n_vz > 0 else '-({})'.format(y1)
        if abs(self.wert(start)) > EPS:
            ei.startExtent = adsk.fusion.OffsetStartDefinition.create(VI(start))
        ei.setDistanceExtent(False, VI('({}) - ({})'.format(y1, y0)))
        ei.participantBodies = [self.koerper(koerper)]
        return self._fertig(ext.add(ei), name, WEG, koerper)

    def extrudieren(self, profil, name, z0, z1, op, koerper):
        ext = self.root.features.extrudeFeatures
        ei = ext.createInput(profil, op)
        if abs(self.wert(z0)) > EPS:
            ei.startExtent = adsk.fusion.OffsetStartDefinition.create(VI(z0))
        ei.setDistanceExtent(False, VI('({}) - ({})'.format(z1, z0)))
        if op != NEU:
            ei.participantBodies = [self.koerper(koerper)]
        return self._fertig(ext.add(ei), name, op, koerper)

    @staticmethod
    def _fertig(feature, name, op, koerper):
        try:
            feature.name = name
        except:
            pass
        if op == NEU:
            feature.bodies.item(0).name = koerper
        return feature

    @staticmethod
    def _vieleck(sk, ecken):
        linien = sk.sketchCurves.sketchLines
        erste = letzte = linien.addByTwoPoints(ecken[0], ecken[1])
        for q in ecken[2:]:
            letzte = linien.addByTwoPoints(letzte.endSketchPoint, q)
        linien.addByTwoPoints(letzte.endSketchPoint, erste.startSketchPoint)

    @staticmethod
    def _abbildung(sk, achse):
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


# --- Teile ----------------------------------------------------------------------

def platten_bauen(b):
    """Beide Spanplatten mit der Bearbeitung von unten. Die Oberseite bleibt
    glatt, über Tasche und Kreisnut bleiben `rest` stehen."""
    for s, mitte, _, _ in STATIONEN:
        b.quader('Platte_' + s, '0 mm', 'platte_l',
                 '{} - platte_b / 2'.format(mitte), '{} + platte_b / 2'.format(mitte),
                 'z_u', '0 mm', NEU, 'Platte_' + s)
    # R: Tasche für die gekaufte Antenne, Zuleitungsnut vom Eckschacht zur Kante
    b.quader('Tasche_R', 'ant_x - tasche_h', 'ant_x + tasche_h',
             'mitte_r - tasche_h', 'mitte_r + tasche_h', 'z_u - 1 mm', '-rest', WEG, 'Platte_R')
    b.quader('Zuleitungsnut_R', 'zul_x_r - zul_b / 2', 'zul_x_r + zul_b / 2',
             'kante_r - 1 mm', 'mitte_r - tasche_h + fuell_ecke / 2', 'z_u - 1 mm', 'z_u + zul_t', WEG, 'Platte_R')
    # K: Kreisnut, Zuleitungsnut und Loch für den Dorn des Fräszirkels
    b.zylinder('Kreisnut_K', 'ant_x', '0 mm', 'ring_d + nut_b', 'z_u - 1 mm', '-rest', WEG, 'Platte_K',
               d_innen='ring_d - nut_b')
    b.quader('Zuleitungsnut_K', 'zul_x_k - zul_b / 2', 'zul_x_k + zul_b / 2',
             'kante_k - 1 mm', '-zul_y_k', 'z_u - 1 mm', 'z_u + zul_t', WEG, 'Platte_K')
    b.zylinder('Zirkelloch_K', 'ant_x', '0 mm', 'zentrum_d', 'z_u - 1 mm', 'z_u + zentrum_t', WEG, 'Platte_K')


def fuellstueck_bauen(b):
    """Antenne am Taschengrund, darunter das Füllstück: Platte mit ausgesparten
    Ecken (Fräserradius, Schacht für die Zuleitung), darauf der Kern im
    Inneren der Antenne. Er reicht bis an den Taschengrund und stützt die
    dünne Stelle. Unter der Wicklung bleibt Luft für einen Streifen Moosgummi."""
    A = 'REF_Antenne_R'
    b.quader(A, 'ant_x - ant_a / 2', 'ant_x + ant_a / 2', 'mitte_r - ant_a / 2', 'mitte_r + ant_a / 2',
             '-rest - ant_d', '-rest', NEU, A)
    b.quader(A + '_Mitte', 'ant_x - ant_a / 2 + ant_w', 'ant_x + ant_a / 2 - ant_w',
             'mitte_r - ant_a / 2 + ant_w', 'mitte_r + ant_a / 2 - ant_w',
             '-rest - ant_d - 1 mm', '-rest + 1 mm', WEG, A)
    F = 'Fuellstueck_R'
    b.quader(F + '_Arm_x', 'ant_x - fuell_h', 'ant_x + fuell_h', 'mitte_r - fuell_arm', 'mitte_r + fuell_arm',
             'z_u', 'fuell_oben', NEU, F)
    b.quader(F + '_Arm_y', 'ant_x - fuell_arm', 'ant_x + fuell_arm', 'mitte_r - fuell_h', 'mitte_r + fuell_h',
             'z_u', 'fuell_oben', DAZU, F)
    b.quader(F + '_Kern', 'ant_x - kern_h', 'ant_x + kern_h', 'mitte_r - kern_h', 'mitte_r + kern_h',
             'fuell_oben', 'kern_oben', DAZU, F)
    b.zylinder(F + '_Griffloch', 'ant_x', 'mitte_r', 'griff_d', 'z_u - 1 mm', 'kern_oben + 1 mm', WEG, F)


def spulentraeger_profil(b):
    """Querschnitt des Spulenträgers als (Radius, z) in cm. Oben der flache
    Flansch am Nutgrund, darunter der Wickelraum, nach außen offen. Der untere
    Flansch steigt unter 45° an: Gedruckt wird mit dem flachen Flansch nach
    unten, dann ist die Schräge der einzige Überhang. Der Steg reicht bis zur
    Plattenunterseite und hält die Wicklung am Nutgrund."""
    w = b.wert
    ri, ra, rs = w('sp_ri'), w('sp_ra'), w('sp_rs')
    z0, f, k, t = w('-rest'), w('sp_flansch'), w('sp_kanal'), w('sp_tiefe')
    zk, zu = z0 - w('sp_kopf'), w('sp_unten')
    return [(ri, z0), (ra, z0), (ra, z0 - f), (rs, z0 - f), (rs, z0 - f - k),
            (ra, z0 - f - k - t), (ra, zk), (rs, zk), (rs, zu), (ri, zu)]


def spulentraeger_bauen(b):
    S = 'Spulentraeger_K'
    b.drehteil(S, 'ant_x', spulentraeger_profil(b), NEU, S)
    # Kerbe im schrägen Flansch, dort gehen Anfang und Ende der Wicklung nach
    # unten in die Zuleitungsnut. Der Träger lässt sich in der Nut drehen.
    b.zylinder(S + '_Kerbe', 'ant_x - 0.6 * sp_ra', '-0.8 * sp_ra', 'sp_kerbe',
               'sp_unten - 1 mm', '-rest - sp_flansch', WEG, S)
    b.zylinder('REF_Spule_K', 'ant_x', '0 mm', '2 * (sp_rs + draht_b)',
               '-rest - sp_flansch - draht_b', '-rest - sp_flansch', NEU, 'REF_Spule_K',
               d_innen='2 * sp_rs')


def wickelkern_bauen(b):
    """Rad zum Wickeln: Der Spulenträger steckt auf dem Kranz und liegt auf der
    Lippe. Achse durch die Nabe, ein Stift im Kurbelloch dreht das Rad."""
    W, cx, cy = 'Wickelkern', 'ant_x', '-wk_y'
    innen = '2 * sp_ri - wk_spiel - 2 * wk_rand'
    b.zylinder(W + '_Lippe', cx, cy, '2 * sp_ra + 2 mm', 'z_u', 'z_u + wk_lippe', NEU, W, d_innen=innen)
    b.zylinder(W + '_Kranz', cx, cy, '2 * sp_ri - wk_spiel', 'z_u + wk_lippe', 'z_u + wk_lippe + wk_h',
               DAZU, W, d_innen=innen)
    b.quader(W + '_Speiche_x', 'ant_x - sp_ri + wk_rand', 'ant_x + sp_ri - wk_rand',
             '-wk_y - wk_speiche_b / 2', '-wk_y + wk_speiche_b / 2', 'z_u', 'z_u + wk_speiche_d', DAZU, W)
    b.quader(W + '_Speiche_y', 'ant_x - wk_speiche_b / 2', 'ant_x + wk_speiche_b / 2',
             '-wk_y - sp_ri + wk_rand', '-wk_y + sp_ri - wk_rand', 'z_u', 'z_u + wk_speiche_d', DAZU, W)
    b.zylinder(W + '_Nabe', cx, cy, 'wk_nabe_d', 'z_u', 'z_u + wk_nabe_h', DAZU, W)
    b.zylinder(W + '_Kurbelauge', 'ant_x + wk_kurbel_r', cy, 'wk_kurbel_d', 'z_u', 'z_u + wk_nabe_h', DAZU, W)
    b.zylinder(W + '_Achsloch', cx, cy, 'wk_loch', 'z_u - 1 mm', 'z_u + wk_nabe_h + 1 mm', WEG, W)
    b.zylinder(W + '_Kurbelloch', 'ant_x + wk_kurbel_r', cy, 'wk_loch',
               'z_u - 1 mm', 'z_u + wk_nabe_h + 1 mm', WEG, W)


def halter_bauen(b, s, kante, xz):
    """Elektronikhalter an der Plattenkante `kante`, Kabelaustritt bei x = xz.
    Er steht neben der Platte auf dem Boden und ist mit dem Flansch an die
    Kante geschraubt. Von hinten nach vorn: Lesemodul über dem Kabelschlitz,
    Kabelkanal, Batteriewanne, vordere Schraube."""
    H = 'Elektronikhalter_' + s
    zb = 'z_u + eh_boden'

    def X(a):                   # x relativ zum Kabelaustritt
        return '{} + ({})'.format(xz, a)

    def Y(v0, v1):              # y0, y1 aus dem Abstand v von der Plattenkante nach außen
        return '{} - ({})'.format(kante, v1), '{} - ({})'.format(kante, v0)

    x0, x1 = X('-schraube_2 - eh_ueber'), X('haube_a + 2 mm')
    b.quader(H + '_Boden', x0, x1, *Y('0 mm', 'eh_b'), 'z_u', zb, NEU, H)
    b.quader(H + '_Flansch', x0, x1, *Y('0 mm', 'eh_flansch'), zb, '-eh_oben', DAZU, H)

    # Modulhalter wie am Prüfstand: vier Eckpfosten, oben die Tasche für die
    # Platine ausgespart. Bauteilseite oben, mit Klebeband fixiert.
    x_seiten = [(X('-mod_y - mod_wand'), X('-mod_y + mod_auflage')),
                (X('mod_y - mod_auflage'), X('mod_y + mod_wand'))]
    v_seiten = [('mod_v - mod_y - mod_wand', 'mod_v - mod_y + mod_auflage'),
                ('mod_v + mod_y - mod_auflage', 'mod_v + mod_y + mod_wand')]
    for i, (xa, xb) in enumerate(x_seiten):
        for j, (va, vb) in enumerate(v_seiten):
            b.quader('{}_Ecke_{}{}'.format(H, i + 1, j + 1), xa, xb, *Y(va, vb),
                     zb, zb + ' + modul_hoehe + mod_kragen', DAZU, H)
    b.quader(H + '_Modultasche', X('-mod_y'), X('mod_y'), *Y('mod_v - mod_y', 'mod_v + mod_y'),
             zb + ' + modul_hoehe', zb + ' + modul_hoehe + mod_kragen + 1 mm', WEG, H)

    # Kabelschlitz: Die Zuleitung kommt am Boden aus der Nut der Platte, läuft
    # durch das Fenster im Flansch und steigt unter dem Modul auf.
    b.quader(H + '_Kabelschlitz', X('-schlitz_b / 2'), X('schlitz_b / 2'), *Y('-1 mm', 'schlitz_v'),
             'z_u - 1 mm', 'z_u + schlitz_h', WEG, H)

    # Batteriewanne: Der 9-V-Block liegt flach, Kontakte zum Modul hin
    b.quader(H + '_Wanne', X('-bat_abst - bat_xa'), X('-bat_abst + bat_xa'),
             *Y('mod_v - bat_ya', 'mod_v + bat_ya'), zb, zb + ' + bat_rand_h', DAZU, H)
    b.quader(H + '_Wanne_innen', X('-bat_abst - bat_xi'), X('-bat_abst + bat_xi'),
             *Y('mod_v - bat_yi', 'mod_v + bat_yi'), zb, zb + ' + bat_rand_h + 1 mm', WEG, H)
    b.quader(H + '_Wanne_Clip', X('-bat_abst + bat_xi - 1 mm'), X('-bat_abst + bat_xa + 1 mm'),
             *Y('mod_v - bat_clip_b / 2', 'mod_v + bat_clip_b / 2'),
             zb + ' + 2 mm', zb + ' + bat_rand_h + 1 mm', WEG, H)
    b.zylinder(H + '_Wanne_Loch', X('-bat_abst'), '{} - (mod_v)'.format(kante), 'bat_loch_d',
               'z_u - 1 mm', zb + ' + 1 mm', WEG, H)

    # Kabelkanal von der Wanne zur Haube, flach, mit Klebeband abgedeckt
    for n, (va, vb) in enumerate((('mod_v - kanal_b / 2 - rippe_b', 'mod_v - kanal_b / 2'),
                                  ('mod_v + kanal_b / 2', 'mod_v + kanal_b / 2 + rippe_b'))):
        b.quader('{}_Rippe_{}'.format(H, n + 1), X('-bat_abst + bat_xa'), X('-haube_a - 1.4 mm'),
                 *Y(va, vb), zb, zb + ' + rippe_h', DAZU, H)

    # Schrauben durch den Flansch in die Plattenkante, mittig in der Spanplatte
    for n, a in enumerate(('schraube_1', 'schraube_2')):
        b.loch_y('{}_Schraubloch_{}'.format(H, n + 1), X('-' + a), '-span_d / 2', 'schraube_d',
                 '{} - (eh_flansch + 1 mm)'.format(kante), '{} + 1 mm'.format(kante), H)

    # Haube über Modul und Kabelschlitz: Die Antennenanschlüsse führen im
    # Betrieb hohe Wechselspannung und müssen für die Katze unerreichbar sein.
    D = 'Haube_' + s
    zi = zb + ' + modul_hoehe + mod_pcb + mod_bauhoehe + 1 mm'
    b.quader(D, X('-haube_a'), X('haube_a'), *Y('mod_v - haube_a', 'mod_v + haube_a'),
             zb, 'haube_oben', NEU, D)
    b.quader(D + '_innen', X('-haube_i'), X('haube_i'), *Y('mod_v - haube_i', 'mod_v + haube_i'),
             zb + ' - 1 mm', zi, WEG, D)
    b.quader(D + '_Kabel', X('-haube_a - 1 mm'), X('-haube_i + 1 mm'),
             *Y('mod_v - haube_kabel / 2', 'mod_v + haube_kabel / 2'),
             zb + ' - 1 mm', zb + ' + haube_kabel_h', WEG, D)
    for n, v in enumerate(('mod_v - haube_schlitz_v', 'mod_v + haube_schlitz_v')):
        b.quader('{}_Schlitz_{}'.format(D, n + 1), X('-haube_schlitz_l / 2'), X('haube_schlitz_l / 2'),
                 *Y(v + ' - haube_schlitz_b / 2', v + ' + haube_schlitz_b / 2'),
                 'haube_oben - haube_decke - 1 mm', 'haube_oben + 1 mm', WEG, D)

    # Platzhalter: Lesemodul (Platine und Bauteile) und 9-V-Block
    M = 'REF_Lesemodul_' + s
    b.quader(M, X('-mod_b / 2'), X('mod_b / 2'), *Y('mod_v - mod_b / 2', 'mod_v + mod_b / 2'),
             zb + ' + modul_hoehe', zb + ' + modul_hoehe + mod_pcb', NEU, M)
    b.quader(M + '_Bauteile', X('-mod_b / 2 + 4 mm'), X('mod_b / 2 - 4 mm'),
             *Y('mod_v - mod_b / 2 + 4 mm', 'mod_v + mod_b / 2 - 4 mm'),
             zb + ' + modul_hoehe + mod_pcb', zb + ' + modul_hoehe + mod_pcb + mod_bauhoehe', DAZU, M)
    B = 'REF_Batterie_' + s
    b.quader(B, X('-bat_abst - bat_l / 2'), X('-bat_abst + bat_l / 2'),
             *Y('mod_v - bat_b / 2', 'mod_v + bat_b / 2'), zb, zb + ' + bat_t', NEU, B)


def napf_bauen(b):
    """Napf an der mittleren Marke, nur zur Kontrolle der Lage."""
    for s, mitte, _, _ in STATIONEN:
        b.zylinder('REF_Napf_' + s, 'ant_x + napf_schritt', mitte, 'napf_d', '0 mm', 'napf_h',
                   NEU, 'REF_Napf_' + s)


def chipwinkel_ecken(b):
    """Dreieck 30°/60°/90° mit Inkreisradius winkel_h, in cm. Der Inkreis
    berührt alle drei Seiten: Liegt die Chipmitte in seinem Mittelpunkt, ist
    sie auf jeder Auflagefläche gleich hoch."""
    r, x0, y0 = b.wert('winkel_h'), b.wert('wi_x'), b.wert('wi_y')
    kurz = 2 * r / (math.sqrt(3) - 1)
    return [(x0, y0), (x0 + kurz * math.sqrt(3), y0), (x0, y0 + kurz)]


def chipwinkel_bauen(b):
    """Der Chip liegt in einer Kreuznut im Inkreismittelpunkt: oben für
    2 x 12 mm, unten für 1,4 x 8 mm. Auf der langen Kathete liegt er waagerecht
    (bzw. senkrecht in der Quernut), auf der kurzen senkrecht, auf der
    Hypotenuse 30° (Quernut: 60°) geneigt."""
    C = 'Chipwinkel'
    b.prisma(C, chipwinkel_ecken(b), 'z_u', 'z_u + winkel_dicke', NEU, C)
    cx, cy, oben = 'wi_x + winkel_h', 'wi_y + winkel_h', 'z_u + winkel_dicke'
    for name, l, w, z0, z1 in (('gross', 'chip_g_l', 'chip_g_b', oben + ' - chip_g_b', oben + ' + 1 mm'),
                               ('klein', 'chip_k_l', 'chip_k_b', 'z_u - 1 mm', 'z_u + chip_k_b')):
        b.quader('{}_Nut_{}_laengs'.format(C, name), '{} - {} / 2'.format(cx, l), '{} + {} / 2'.format(cx, l),
                 '{} - {} / 2'.format(cy, w), '{} + {} / 2'.format(cy, w), z0, z1, WEG, C)
        b.quader('{}_Nut_{}_quer'.format(C, name), '{} - {} / 2'.format(cx, w), '{} + {} / 2'.format(cx, w),
                 '{} - {} / 2'.format(cy, l), '{} + {} / 2'.format(cy, l), z0, z1, WEG, C)


def alles_bauen(b):
    """Reihenfolge wie in run(). Läuft auch mit dem Aufzeichner in pruefen.py."""
    platten_bauen(b)
    fuellstueck_bauen(b)
    spulentraeger_bauen(b)
    wickelkern_bauen(b)
    for s, _, kante, xz in STATIONEN:
        halter_bauen(b, s, kante, xz)
    napf_bauen(b)
    chipwinkel_bauen(b)


def bohrlehre_bauen(app, design, b):
    """Lehre für die zwei Schrauben in der Plattenkante: Streifen so breit wie
    die Spanplatte dick ist, drei Löcher auf seiner Mittellinie. Das Loch am
    Ende gehört über die Mitte der Zuleitungsnut, die zwei anderen sind die
    Schrauben. Bündig an Ober- und Unterseite der Platte anlegen, anzeichnen,
    vorbohren."""
    root = b.root
    e_in = root.constructionPlanes.createInput()
    e_in.setByOffset(root.xYConstructionPlane, VI('z_u - 40 mm'))
    ebene = root.constructionPlanes.add(e_in)
    ebene.name = 'Ebene_Bohrlehre'
    ebene.isLightBulbOn = False
    y = b.wert('kante_k - eh_b / 2')
    punkte = [(b.wert('zul_x_k'), y), (b.wert('zul_x_k - schraube_1'), y),
              (b.wert('zul_x_k - schraube_2'), y)]
    return bohrlehre_erzeugen(app, design, root, ebene, punkte, 'Elektronikhalter',
                              loch_mm=3.0, dicke_mm=2.0, rand_mm=b.mm('span_d') / 2)


# --- Bericht ---------------------------------------------------------------------

def spule_windungen(d_mm, l_ziel=L_ZIEL, r_buendel_mm=2.0):
    """Startwert der Windungszahl einer Ringspule für l_ziel (WL-134: 580 µH),
    wie sim/feldmodell.py. Immer mit dem LCR-Meter abgleichen."""
    radius = d_mm / 2000.0
    l1 = 4e-7 * math.pi * radius * (math.log(8 * radius / (r_buendel_mm / 1000.0)) - 2)
    return math.sqrt(l_ziel / l1)


def abstand_rechtecke(a, c):
    """Kleinster Abstand zweier achsparalleler Rechtecke (x0, x1, y0, y1)."""
    dx = max(a[0] - c[1], c[0] - a[1], 0.0)
    dy = max(a[2] - c[3], c[2] - a[3], 0.0)
    return math.hypot(dx, dy)


def abstand_ring(r, cx, cy, radius):
    """Kleinster Abstand eines Rechtecks außerhalb des Rings zu dessen Kreislinie."""
    px = min(max(cx, r[0]), r[1])
    py = min(max(cy, r[2]), r[3])
    return math.hypot(px - cx, py - cy) - radius


def metallabstaende(b, s, mitte, kante, xz):
    """Abstand von Batterie, Lesemodul und Schraubenspitzen zur Wicklung in mm."""
    mm = b.mm
    k, x, v = mm(kante), mm(xz), mm('mod_v')
    bat = (x - mm('bat_abst') - mm('bat_l') / 2, x - mm('bat_abst') + mm('bat_l') / 2,
           k - v - mm('bat_b') / 2, k - v + mm('bat_b') / 2)
    mod = (x - mm('mod_b') / 2, x + mm('mod_b') / 2, k - v - mm('mod_b') / 2, k - v + mm('mod_b') / 2)
    spitze = k + 20 - mm('eh_flansch')              # Schraube 3,5 x 20 durch den Flansch
    schrauben = [(x - mm(a), x - mm(a), spitze, spitze) for a in ('schraube_1', 'schraube_2')]
    cx, cy = mm('ant_x'), mm(mitte)
    if s == 'R':
        h = mm('ant_a') / 2
        ant = (cx - h, cx + h, cy - h, cy + h)
        f = lambda r: abstand_rechtecke(r, ant)
    else:
        radius = mm('sp_rs + draht_b')
        f = lambda r: abstand_ring(r, cx, cy, radius)
    return f(bat), f(mod), min(f(r) for r in schrauben)


def hinweise_platten(b):
    mm = b.mm
    ok = lambda bedingung: '' if bedingung else '! '
    h = []
    h.append('{}Spanplatten: 2 x {:.0f} x {:.0f} x {:.0f} mm. Antennenmitte {:.0f} mm hinter der Vorderkante, '
             'mittig in der Breite. Alles von unten gefräst, {:.0f} mm tief, oben bleiben {:.0f} mm stehen'.format(
                 ok(mm('rest') >= 5 and mm('tasche_t') >= 10), mm('platte_l'), mm('platte_b'), mm('span_d'),
                 mm('ant_x'), mm('tasche_t'), mm('rest')))
    hinten = mm('platte_l - ant_x - 2 * napf_schritt - napf_d / 2')
    h.append('{}Napfmarken auf der Oberseite: Napfmitte {:.0f}, {:.0f} und {:.0f} mm hinter der Vorderkante '
             '(0, {:.0f} und {:.0f} mm hinter der Antennenmitte). Der Napf Ø {:.0f} bleibt an der hintersten '
             'Marke {:.0f} mm vor der Hinterkante'.format(
                 ok(hinten >= 5), mm('ant_x'), mm('ant_x + napf_schritt'), mm('ant_x + 2 * napf_schritt'),
                 mm('napf_schritt'), mm('2 * napf_schritt'), mm('napf_d'), hinten))
    # Platte R
    rand = mm('platte_b / 2 - tasche_h')
    h.append('{}Platte R: Tasche {:.0f} x {:.0f} mm (Antenne {:.0f} + {:.0f} je Seite), X {:.0f} bis {:.0f} ab '
             'Vorderkante, {:.0f} mm von beiden Längskanten. Eckenradius höchstens {:.0f} mm (Fräser bis '
             'Ø {:.0f})'.format(
                 ok(rand >= 30 and mm('fuell_ecke') >= 4), 2 * mm('tasche_h'), 2 * mm('tasche_h'), mm('ant_a'),
                 mm('tasche_luft'), mm('ant_x - tasche_h'), mm('ant_x + tasche_h'), rand,
                 mm('fuell_ecke'), 2 * mm('fuell_ecke')))
    schacht0, schacht1 = mm('ant_x - tasche_h'), mm('ant_x - tasche_h + fuell_ecke')
    n0, n1 = mm('zul_x_r - zul_b / 2'), mm('zul_x_r + zul_b / 2')
    h.append('{}Platte R: Zuleitungsnut {:.0f} x {:.0f} mm, Fräsermitte X {:.1f}, von der Kante am '
             'Elektronikhalter {:.0f} mm weit bis in die Tasche. Sie mündet in den Eckschacht '
             '(X {:.0f} bis {:.0f})'.format(
                 ok(schacht0 <= n0 and n1 <= schacht1 and mm('zul_t') < mm('tasche_t')),
                 mm('zul_b'), mm('zul_t'), mm('zul_x_r'), rand, schacht0, schacht1))
    luft_innen = mm('ant_a / 2 - ant_w - kern_h')
    h.append('{}Füllstück R: {:.0f} x {:.0f} x {:.1f} mm, Ecken {:.0f} mm ausgespart. Kern {:.0f} x {:.0f} mm, '
             '{:.1f} mm Luft zur Wicklung, {:.1f} mm unter dem Taschengrund. Unter der Antenne {:.0f} mm für '
             'Moosgummi. Antennenmitte {:.1f} mm unter der Plattenoberseite'.format(
                 ok(luft_innen >= 0.5 and mm('kern_h') <= mm('fuell_arm') + 1e-6 and mm('fuell_polster') >= 0
                    and mm('fuell_oben - z_u') >= 2 and mm('griff_d') < mm('kern_h')
                    and mm('fuell_spalt') >= 0.2 and mm('kern_spalt') >= 0),
                 2 * mm('fuell_h'), 2 * mm('fuell_h'), mm('kern_oben - z_u'), mm('fuell_ecke'),
                 2 * mm('kern_h'), 2 * mm('kern_h'), luft_innen, mm('kern_spalt'), mm('fuell_polster'),
                 mm('rest + ant_d / 2')))
    # Platte K
    rand_k = mm('platte_b / 2 - ring_d / 2 - nut_b / 2')
    h.append('{}Platte K: Kreisnut Ø {:.0f} (Nutmitte) x {:.0f} breit x {:.0f} tief, Mitte X {:.0f}. '
             'Fräszirkel: Radius {:.0f} bis Fräsermitte, außen Ø {:.0f}, innen Ø {:.0f}. {:.1f} mm bis zu den '
             'Längskanten. Zirkelloch Ø {:.0f} höchstens {:.0f} mm tief'.format(
                 ok(rand_k >= 25 and mm('zentrum_t') <= mm('span_d') - 8),
                 mm('ring_d'), mm('nut_b'), mm('tasche_t'), mm('ant_x'), mm('ring_d / 2'),
                 mm('ring_d + nut_b'), mm('ring_d - nut_b'), rand_k, mm('zentrum_d'), mm('zentrum_t')))
    # Die Ecken des Nutendes müssen in der Kreisnut liegen, sonst bleibt ein Steg
    ecken = [math.hypot(mm('zul_x_k') + vz * mm('zul_b') / 2 - mm('ant_x'), mm('zul_y_k')) for vz in (-1, 1)]
    in_nut = all(mm('ring_d - nut_b') / 2 - 0.01 <= e <= mm('ring_d + nut_b') / 2 + 0.01 for e in ecken)
    h.append('{}Platte K: Zuleitungsnut {:.0f} x {:.0f} mm, Fräsermitte X {:.0f}, von der Kante am '
             'Elektronikhalter {:.0f} mm weit, bis sie in die Kreisnut durchbricht'.format(
                 ok(in_nut and mm('zul_b') <= mm('nut_b') + 1e-6 and mm('sp_kopf') <= mm('tasche_t - zul_t') + 1.0),
                 mm('zul_b'), mm('zul_t'), mm('zul_x_k'), mm('platte_b / 2 - zul_y_k')))
    return h


def hinweise_spule(b):
    mm = b.mm
    ok = lambda bedingung: '' if bedingung else '! '
    h = []
    raum = (2 * mm('sp_kanal') + mm('sp_tiefe')) / 2 * mm('sp_tiefe')
    d_mitte = 2 * mm('sp_rs') + mm('draht_b')
    start = spule_windungen(mm('ring_d'))
    wickeln = int(math.ceil(start)) + 3
    draht = (mm('draht_d') + 0.03) ** 2 * wickeln           # Lackdraht quadratisch gepackt
    h.append('{}Spulenträger K: Ring Ø {:.1f} bis {:.1f} mm, {:.1f} mm dick, in der {:.0f} mm breiten Nut '
             '{:.1f} mm Luft je Seite. Wickelraum {:.1f} mm tief, am Steg {:.1f} mm, außen {:.1f} mm breit '
             '({:.1f} mm²), Höhe {:.1f} mm, Steg bis {:.1f} mm über der Plattenunterseite'.format(
                 ok(mm('sp_tiefe') >= 2 and mm('nut_spalt') >= 0.3 and mm('sp_steg') >= 0.8
                    and mm('sp_kopf') < mm('tasche_t') and mm('draht_b') <= mm('sp_tiefe')),
                 2 * mm('sp_ri'), 2 * mm('sp_ra'), mm('sp_ra - sp_ri'), mm('nut_b'), mm('nut_spalt'),
                 mm('sp_tiefe'), mm('sp_kanal'), mm('sp_kanal + sp_tiefe'), raum, mm('sp_kopf'), mm('sp_luft')))
    h.append('{}Wickeln: Startwert {:.0f} Windungen Kupferlackdraht {:.1f} mm für 580 µH (sim/feldmodell.py), '
             '{} wickeln und mit dem LCR-Meter auf die Induktivität der Originalantenne abnehmen. '
             'Mittlerer Ø der Wicklung {:.1f} mm, Draht ca. {:.0f} m mit Zuleitung, füllt {:.0f} % des '
             'Wickelraums. Mitte der Wicklung ca. {:.1f} mm unter der Plattenoberseite'.format(
                 ok(draht <= 0.7 * raum), start, mm('draht_d'), wickeln, d_mitte,
                 wickeln * math.pi * d_mitte / 1000.0 + 0.6, 100 * draht / raum,
                 mm('rest + sp_flansch + draht_b / 2')))
    kranz = 2 * mm('sp_ri') - mm('wk_spiel')
    h.append('{}Wickelkern: Kranz Ø {:.2f} im Spulenträger Ø {:.1f}, Rad Ø {:.0f} mm, Achs- und Kurbelloch '
             'Ø {:.1f}'.format(ok(mm('wk_h') >= mm('tasche_t - sp_luft') - 0.5 and mm('wk_spiel') >= 0.2),
                               kranz, 2 * mm('sp_ri'), 2 * mm('sp_ra') + 2, mm('wk_loch')))
    return h


def hinweise_halter(b):
    mm = b.mm
    ok = lambda bedingung: '' if bedingung else '! '
    h = []
    wanne_vorn = mm('bat_abst + bat_xa')
    h.append('{}Elektronikhalter (2 x): {:.0f} x {:.0f} x {:.0f} mm, Flansch {:.0f} mm hoch an der '
             'Plattenkante. Modultasche {:.1f} x {:.1f} mm über dem Kabelschlitz, Batteriewanne innen '
             '{:.1f} x {:.1f} mm, Kabelkanal {:.0f} mm lang'.format(
                 ok(mm('schraube_2') >= wanne_vorn + 6 and mm('schraube_1') >= mm('haube_a') + 6
                    and mm('schraube_1') <= mm('bat_abst - bat_xa') - 6
                    and mm('schlitz_b') < 2 * mm('mod_y - mod_auflage')
                    and mm('schlitz_h') >= mm('zul_t') and mm('bat_ya') <= mm('mod_v - eh_flansch')
                    and mm('rippe_h') <= mm('span_d / 2 - eh_boden') - 3),
                 mm('eh_l'), mm('eh_b'), mm('span_d - eh_oben'), mm('span_d - eh_oben'),
                 2 * mm('mod_y'), 2 * mm('mod_y'), 2 * mm('bat_xi'), 2 * mm('bat_yi'),
                 mm('bat_abst - bat_xa - haube_a')))
    h.append('{}Haube (2 x): {:.1f} x {:.1f} mm, {:.1f} mm hoch, endet {:.1f} mm über der Plattenoberseite. '
             'Lose aufgesetzt, mit einem Streifen Klebeband sichern'.format(
                 ok(mm('haube_luft') >= 0.2 and mm('haube_spiel') >= 0.3 and mm('haube_decke') >= 0.6
                    and mm('haube_kabel_h') > mm('rippe_h')),
                 2 * mm('haube_a'), 2 * mm('haube_a'), mm('haube_oben - z_u - eh_boden'), mm('haube_oben')))
    for s, mitte, kante, xz in STATIONEN:
        bat, mod, schraube = metallabstaende(b, s, mitte, kante, xz)
        vorn = mm(xz) - mm('schraube_2 + eh_ueber')
        h.append('{}Platte {}: Halter von X {:.0f} bis {:.0f}. Abstand zur Wicklung: Batterie {:.0f} mm '
                 '(mind. 150), Lesemodul {:.0f} mm, Schrauben 3,5 x 20 {:.0f} mm (mind. 55). Kante mittig '
                 '2,5 mm vorbohren'.format(
                     ok(bat >= 150 and schraube >= 55 and vorn >= 0 and mm(xz) + mm('haube_a') + 2 <= mm('platte_l')),
                     s, vorn, mm(xz) + mm('haube_a') + 2, bat, mod, schraube))
    # Zuleitung: Eckschacht bzw. Kerbe -> Nut -> Flansch -> hoch zur Platine -> Lötpunkt
    hoch = mm('eh_boden + modul_hoehe + mod_pcb')
    lang_r = mm('tasche_t') + mm('platte_b / 2 - tasche_h') + mm('eh_flansch') + hoch + mm('mod_b')
    lang_k = mm('tasche_t') + mm('platte_b / 2 - zul_y_k') + mm('eh_flansch') + hoch + mm('mod_b')
    h.append('Zuleitung bis zu den Antennenanschlüssen des Moduls: Platte R ca. {:.0f} mm ab der '
             'Antennenecke, Platte K ca. {:.0f} mm ab dem Spulenträger (beim Wickeln 250 mm stehen lassen). '
             'Leitung Batterie–Modul ca. {:.0f} mm, der Clip muss verlängert werden'.format(
                 round(lang_r, -1), round(lang_k, -1), round(mm('bat_abst') + 20, -1)))
    return h


def hinweise_druck(b):
    mm = b.mm
    ok = lambda bedingung: '' if bedingung else '! '
    grenze = BAURAUM_MM - 6
    kurz = 2 * mm('winkel_h') / (math.sqrt(3) - 1)
    teile = [('Füllstück R', 2 * mm('fuell_h'), 2 * mm('fuell_h')),
             ('Spulenträger K', 2 * mm('sp_ra'), 2 * mm('sp_ra')),
             ('Wickelkern', 2 * mm('sp_ra') + 2, 2 * mm('sp_ra') + 2),
             ('Elektronikhalter', mm('eh_l'), mm('eh_b')),
             ('Haube', 2 * mm('haube_a'), 2 * mm('haube_a')),
             ('Chipwinkel', kurz * math.sqrt(3), kurz)]
    zu_gross = [n for n, l, w in teile if max(l, w) > grenze]
    h = ['{}Druckteile auf dem A1 (größtes Maß {:.0f} mm, erlaubt {:.0f}): {}'.format(
        ok(not zu_gross), max(max(l, w) for _, l, w in teile), grenze,
        ', '.join('{} {:.0f} x {:.0f}'.format(n, l, w) for n, l, w in teile))]
    if zu_gross:
        h.append('! Zu groß für den A1: ' + ', '.join(zu_gross))
    h.append('Druck, alles PLA ohne Stützen: Füllstück mit der Unterseite nach unten. Spulenträger mit dem '
             'flachen Flansch nach unten (im Modell oben), der schräge Flansch ist ein 45°-Überhang. '
             'Wickelkern mit der Lippe nach unten. Elektronikhalter auf dem Boden. Haube auf der Decke, '
             'helles Filament, damit die LED des Moduls durchscheint. Chipwinkel auf einer Dreiecksfläche.')
    h.append('Chipwinkel: Katheten {:.1f} und {:.1f} mm, Chipmitte in jeder Lage {:.0f} mm über der '
             'Auflage. Lange Kathete unten: Chip waagerecht (Quernut: senkrecht). Hypotenuse unten: 30° '
             '(Quernut: 60°). Oben die Nut für 2 x 12 mm, unten für 1,4 x 8 mm, Chip mit Klebeband '
             'sichern.'.format(kurz * math.sqrt(3), kurz, mm('winkel_h')))
    return h


def hinweise_sammeln(b):
    """Bericht aus Parametern und Lagen, läuft auch ohne Fusion (pruefen.py).
    Zeilen mit '!' am Anfang sind Fehler."""
    h = hinweise_platten(b) + hinweise_spule(b) + hinweise_halter(b) + hinweise_druck(b)
    h.append('! Vor dem Fräsen und Drucken messen und eintragen: Antenne außen (ant_a = {:.0f} mm), '
             'Wicklungsbreite (ant_w = {:.0f}), Dicke (ant_d = {:.0f}), Länge der Zuleitung, Bauhöhe des '
             'Moduls (mod_bauhoehe = {:.0f}), Fräser-Ø für die Kreisnut (nut_b = {:.0f}).'.format(
                 b.mm('ant_a'), b.mm('ant_w'), b.mm('ant_d'), b.mm('mod_bauhoehe'), b.mm('nut_b')))
    h.append('! Sicherheit: Antennenanschlüsse und Lötstellen isolieren (dort liegen bis etwa 150 V '
             'Wechselspannung), Haube aufsetzen, Kabelkanal und Nuten mit Klebeband abdecken, Druckkanten '
             'entgraten. Nur unter Aufsicht testen. Napf aus Kunststoff oder Keramik.')
    h.append('Spulenträger und Chipwinkel hängen nicht an den Parametern: nach Änderungen an nut_b, '
             'nut_spalt, ring_d, rest, sp_* oder winkel_h oben im Skript eintragen und neu ausführen.')
    return h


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


def materialien_und_optik(app, design, root):
    """Material je Körper nach dem Namensanfang, Holzoptik und Durchsicht für
    die Spanplatten. Was beim Material nicht klappt, meldet der
    Validierungsbericht (Standardblock)."""
    for i in range(root.bRepBodies.count):
        k = root.bRepBodies.item(i)
        mat = next(m for praefix, m in MATERIAL_PRAEFIX if k.name.startswith(praefix))
        material_zuweisen(app, design, k, mat)
    try:
        holz = holzoptik_suchen(app, design)
    except:
        holz = None
    for s, _, _, _ in STATIONEN:
        try:
            platte = root.bRepBodies.itemByName('Platte_' + s)
            if holz:
                platte.appearance = holz
            platte.opacity = 0.6        # Antenne und Füllstück scheinen von oben durch
        except:
            pass


def stl_export(design, b):
    """Je Druckteil eine STL (Dateiname = Teilname). Gibt Hinweiszeilen
    zurück, bricht nie ab."""
    if not STL_EXPORT:
        return ['STL-Export aus. STL_EXPORT = True oben im Skript schreibt die Druckteile nach '
                + EXPORT_ORDNER]
    try:
        os.makedirs(EXPORT_ORDNER, exist_ok=True)
        em = design.exportManager
        for name, _ in DRUCKTEILE:
            datei = name[:-2] if name.startswith(('Elektronikhalter_', 'Haube_')) else name
            opts = em.createSTLExportOptions(b.koerper(name), os.path.join(EXPORT_ORDNER, datei + '.stl'))
            opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
            em.execute(opts)
        return ['STL: {} nach {}. Die Teile liegen so, wie sie eingebaut sind, im Slicer auf die '
                'Druckfläche legen'.format(
                    ', '.join('{} x {}'.format(n, name[:-2] if name.startswith(('Elektronikhalter_', 'Haube_'))
                                               else name) for name, n in DRUCKTEILE), EXPORT_ORDNER)]
    except:
        return ['! STL-Export fehlgeschlagen: ' + traceback.format_exc().strip().splitlines()[-1]]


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

        # 3) Geometrie
        b = Bauer(design, root)
        alles_bauen(b)
        bohrlehre_bauen(app, design, b)

        # 4) Material: Test drinnen -> PLA, Platten als Spanplatte
        materialien_und_optik(app, design, root)

        # 5) Ergebnis einpassen und Bericht ausgeben
        app.activeViewport.fit()
        hinweise = hinweise_sammeln(b)
        hinweise += stl_export(design, b)
        if b.ungebunden:
            hinweise.append('! Nicht parametrisch gebunden: ' + ', '.join(b.ungebunden))
        validierungs_bericht(app, design, ui, hinweise=hinweise)

    except:
        if ui:
            ui.messageBox('Skript fehlgeschlagen:\n{}'.format(
                traceback.format_exc()))
