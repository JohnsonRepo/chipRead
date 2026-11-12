# ChipLeser_Katzentest.py – Halter für den Lesetest an einer Katze
#
# Erzeugt ein neues Dokument (Bauteil, ein Druckkörper):
#   - Katzentest: eine Grundplatte mit
#       * stehendem Antennenhalter wie am Prüfstand (Nut 100,5 mm lang),
#       * Halter für das Lesemodul der WL-134-Bauart (33 x 33 mm): vier
#         Eckauflagen, Bauteilseite oben, mit Klebeband fixiert,
#       * Köcher für eine 9-V-Blockbatterie, stehend, Kontakte oben,
#       * zwei Rippen an den Stegkanten: Versteifung und Kabelkanal für die
#         Antennenzuleitung.
#   Keine Messschiene, kein ESP32. Das Modul läuft allein an der Batterie,
#   die Lese-LED auf dem Modul zeigt eine Lesung an.
#
# Koordinaten: Antennenebene bei x = 0, die Katze ist bei +x, Modul und
# Batterie liegen bei -x hinter der Antenne. z = 0 ist die Plattenunterseite.
#
# Alle Maße sind User-Parameter (Ändern -> Parameter). Lage und Höhe der
# Quader und Zylinder hängen über Skizzenbemaßungen an den Parametern und
# bauen sich live um.
#
# Daneben gehört die gleichnamige .manifest-Datei.

import adsk.core, adsk.fusion, traceback

SKRIPT_NAME = 'ChipLeser_Katzentest'   # = Dateiname des Skripts
REVISION = 1                           # bei jeder Änderung hochzählen
# r1: Antennenhalter und Modulhalter aus ChipLeser_Pruefstand Rev. 6, dazu ein
#     Köcher für den 9-V-Block. Alles auf einer Platte.

BAURAUM_MM = 256.0                     # Bambu Lab A1
EPS = 1e-6                             # cm

# (Name, Ausdruck, Einheit, Kommentar). Kaufteilmaße sind Händler- bzw.
# Nutzerangaben und ungeprüft, bis sie am realen Teil gemessen sind.
PARAMETER = [
    # Spiele (druckgerecht.md), diametral
    ('spiel_press',  '0.05 mm', 'mm', 'Presspassung, diametral'),
    ('spiel_gleit',  '0.2 mm',  'mm', 'Gleitpassung, diametral'),
    ('spiel_locker', '0.4 mm',  'mm', 'Montagespiel: Antennennut, Modultasche, Batterieköcher'),
    # Antenne, Maße wie ChipLeser_Pruefstand Rev. 6
    ('nut_l', '100.5 mm', 'mm', 'Antennennut innen, Pfosten bis Pfosten (wie Prüfstand Rev. 6)'),
    ('ant_h', '97 mm',    'mm', 'Antenne außen, senkrecht eingesetzt (Händler, nachmessen)'),
    ('ant_d', '3 mm',     'mm', 'Antenne Dicke (wie Prüfstand, nachmessen)'),
    # Lesemodul WL-134-Bauart
    ('mod_b',       '33 mm',  'mm', 'Lesemodul Platine, Kantenlänge (Nutzerangabe 33 x 33 mm)'),
    ('modul_hoehe', '12 mm',  'mm', 'Plattenoberseite bis Unterseite Modulplatine'),
    ('mod_wand',    '2 mm',   'mm', 'Wand der Eckauflagen außen um die Platine'),
    ('mod_auflage', '3 mm',   'mm', 'Eckauflage unter der Platine (Rückseite liegt unten)'),
    ('mod_kragen',  '2.5 mm', 'mm', 'Eckwand über der Auflage (Platine 1,6 mm)'),
    # 9-V-Block, Höchstmaße nach IEC (6LR61 / 6F22), steht aufrecht im Köcher
    ('bat_b',       '26.5 mm', 'mm', '9-V-Block Breite (Höchstmaß)'),
    ('bat_t',       '17.5 mm', 'mm', '9-V-Block Dicke (Höchstmaß)'),
    ('bat_l',       '48.5 mm', 'mm', '9-V-Block Länge mit Kontakten (Höchstmaß)'),
    ('bat_tiefe',   '38 mm',   'mm', 'Tiefe des Köchers, der Rest der Batterie schaut oben heraus'),
    ('bat_wand',    '2.4 mm',  'mm', 'Wand des Köchers'),
    ('bat_griff_b', '14 mm',   'mm', 'Breite der Griffmulden in den breiten Wänden'),
    ('bat_griff_t', '16 mm',   'mm', 'Tiefe der Griffmulden ab Köcheroberkante'),
    ('bat_loch_d',  '12 mm',   'mm', 'Loch in der Platte zum Herausdrücken der Batterie'),
    # Grundplatte
    ('platte_d',    '3 mm',   'mm', 'Plattendicke'),
    ('platte_rand', '4 mm',   'mm', 'Plattenrand seitlich neben dem Antennenhalter'),
    ('fuss_vorn',   '20 mm',  'mm', 'Platte vor dem Antennenhalter (zur Katze hin), gegen Kippen'),
    ('steg_b',      '50 mm',  'mm', 'Breite der Platte hinter der Antenne'),
    ('rippe_b',     '3 mm',   'mm', 'Breite der Rippen an den Stegkanten'),
    ('rippe_h',     '6 mm',   'mm', 'Höhe der Rippen: Versteifung und Kabelkanal'),
    ('elek_abst',   '150 mm', 'mm', 'Antennenebene bis Modultasche (an die Länge der Zuleitung anpassen)'),
    ('abst_bat',    '6 mm',   'mm', 'Modulhalter bis Batterieköcher'),
    ('rand_hinten', '4 mm',   'mm', 'Plattenrand hinter dem Köcher'),
    # Antennenhalter
    ('halter_t',  '10 mm', 'mm', 'Dicke des Antennenhalters in Achsrichtung'),
    ('sockel_h',  '8 mm',  'mm', 'Sockelhöhe über der Platte'),
    ('nut_t',     '4 mm',  'mm', 'Tiefe der Antennennut in Sockel und Pfosten'),
    ('pfosten_b', '6 mm',  'mm', 'Pfostenbreite außerhalb der Antenne'),
    ('pfosten_h', '50 mm', 'mm', 'Pfostenhöhe ab Antennenunterkante (oben bleibt die Spule frei)'),
]

# Abgeleitete Größen – nicht direkt ändern, sie folgen den Parametern oben.
ABGELEITET = [
    ('ant_unten', 'platte_d + sockel_h - nut_t',           'Antennenunterkante (z)'),
    ('ant_mitte', 'ant_unten + ant_h / 2',                 'Antennenmitte (z)'),
    ('nut_y',     'nut_l / 2',                             'halbe Nutlänge'),
    ('platte_b',  '2 * (nut_y + pfosten_b + platte_rand)', 'Plattenbreite am Antennenhalter'),
    ('x_vorn',    'halter_t / 2 + fuss_vorn',              'Plattenende vorn, zur Katze (x)'),
    ('x_ueb',     '-(halter_t / 2 + 6 mm)',                'Übergang breite Platte / Steg (x)'),
    ('mod_x1',    '-elek_abst',                            'Modultasche, antennenseitig (x)'),
    ('mod_x0',    'mod_x1 - (mod_b + spiel_locker)',       'Modultasche, hinten (x)'),
    ('mod_y',     '(mod_b + spiel_locker) / 2',            'halbe Modultasche (y)'),
    ('bat_xa1',   'mod_x0 - mod_wand - abst_bat',          'Köcher außen, antennenseitig (x)'),
    ('bat_xi1',   'bat_xa1 - bat_wand',                    'Köcher innen, antennenseitig (x)'),
    ('bat_xi0',   'bat_xi1 - (bat_t + spiel_locker)',      'Köcher innen, hinten (x)'),
    ('bat_xa0',   'bat_xi0 - bat_wand',                    'Köcher außen, hinten (x)'),
    ('bat_xm',    '(bat_xi0 + bat_xi1) / 2',               'Köchermitte (x)'),
    ('bat_yi',    '(bat_b + spiel_locker) / 2',            'halbe Köcherbreite innen (y)'),
    ('bat_ya',    'bat_yi + bat_wand',                     'halbe Köcherbreite außen (y)'),
    ('bat_oben',  'platte_d + bat_tiefe',                  'Oberkante Köcher (z)'),
    ('bat_ueber', 'bat_l - bat_tiefe',                     'Überstand der Batterie über dem Köcher'),
    ('x_hinten',  'bat_xa0 - rand_hinten',                 'Plattenende hinten (x)'),
    ('gesamt_l',  'x_vorn - x_hinten',                     'Gesamtlänge'),
]

NEU = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
DAZU = adsk.fusion.FeatureOperations.JoinFeatureOperation
WEG = adsk.fusion.FeatureOperations.CutFeatureOperation

KOERPER = 'Katzentest'


def P(x_cm, y_cm):
    return adsk.core.Point3D.create(x_cm, y_cm, 0)


def VI(ausdruck):
    return adsk.core.ValueInput.createByString(ausdruck)


# --- Materialien (Standardblock, in jedem Skript identisch) ------------------
# Eigene Materialien: Name -> (Basis in Bibliothek, Basis-Dichte, Ziel-Dichte) in g/cm³
EIGENE_MATERIALIEN = {
    'PLA':  ('ABS Plastic', 1.06, 1.24),
    'PETG': ('ABS Plastic', 1.06, 1.27),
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

class Bauer:
    """Baut achsparallele Quader und senkrechte Zylinder aus Parameter-
    Ausdrücken. Jede Skizze liegt auf XY; Lage und Größe hängen über
    Bemaßungen an den Ausdrücken, die Höhe über Startversatz und Tiefe."""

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

    def quader(self, name, x0, x1, y0, y1, z0, z1, op, koerper):
        """op NEU: neuer Körper namens `koerper`; DAZU/WEG: wirkt nur auf `koerper`."""
        sk = self.root.sketches.add(self.root.xYConstructionPlane)
        sk.name = name
        x = [(x0, self.wert(x0)), (x1, self.wert(x1))]
        y = [(y0, self.wert(y0)), (y1, self.wert(y1))]
        linien = sk.sketchCurves.sketchLines.addTwoPointRectangle(
            P(x[0][1], y[0][1]), P(x[1][1], y[1][1]))
        try:
            self._rechteck_binden(sk, linien, x, y)
        except:
            self.ungebunden.append(name)
        return self.extrudieren(sk.profiles.item(0), name, z0, z1, op, koerper)

    def zylinder(self, name, cx, cy, d, z0, z1, op, koerper):
        sk = self.root.sketches.add(self.root.xYConstructionPlane)
        sk.name = name
        wx, wy, wd = self.wert(cx), self.wert(cy), self.wert(d)
        kreis = sk.sketchCurves.sketchCircles.addByCenterRadius(P(wx, wy), wd / 2)
        try:
            dd = sk.sketchDimensions.addDiameterDimension(
                kreis, P(wx + wd, wy + wd))
            dd.parameter.expression = d
            self._lage_binden(sk, kreis.centerSketchPoint, (cx, wx), (cy, wy))
        except:
            self.ungebunden.append(name)
        return self.extrudieren(sk.profiles.item(0), name, z0, z1, op, koerper)

    def extrudieren(self, profil, name, z0, z1, op, koerper):
        """profil: Profile, SketchText oder ObjectCollection von Profilen."""
        ext = self.root.features.extrudeFeatures
        ei = ext.createInput(profil, op)
        if abs(self.wert(z0)) > EPS:
            ei.startExtent = adsk.fusion.OffsetStartDefinition.create(VI(z0))
        ei.setDistanceExtent(False, VI('({}) - ({})'.format(z1, z0)))
        if op != NEU:
            ei.participantBodies = [self.koerper(koerper)]
        feature = ext.add(ei)
        try:
            feature.name = name
        except:
            pass
        if op == NEU:
            feature.bodies.item(0).name = koerper
        return feature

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


def halter_bauen(b):
    B = KOERPER
    # Grundplatte: breit am Antennenhalter, schmaler Steg nach hinten
    b.quader('Platte_vorn', 'x_ueb', 'x_vorn', '-platte_b / 2', 'platte_b / 2',
             '0 mm', 'platte_d', NEU, B)
    b.quader('Platte_Steg', 'x_hinten', 'x_ueb', '-steg_b / 2', 'steg_b / 2',
             '0 mm', 'platte_d', DAZU, B)

    # Antennenhalter wie am Prüfstand: Sockel + zwei Pfosten, darin eine
    # U-förmige Nut. Oben bleibt Platz für die Lötstelle der Zuleitung.
    b.quader('Antenne_Sockel', '-halter_t / 2', 'halter_t / 2',
             '-(nut_y + pfosten_b)', 'nut_y + pfosten_b',
             'platte_d', 'platte_d + sockel_h', DAZU, B)
    b.quader('Antenne_Pfosten_links', '-halter_t / 2', 'halter_t / 2',
             '-(nut_y + pfosten_b)', '-(nut_y - nut_t)',
             'platte_d', 'ant_unten + pfosten_h', DAZU, B)
    b.quader('Antenne_Pfosten_rechts', '-halter_t / 2', 'halter_t / 2',
             'nut_y - nut_t', 'nut_y + pfosten_b',
             'platte_d', 'ant_unten + pfosten_h', DAZU, B)
    b.quader('Antenne_Nut', '-(ant_d + spiel_locker) / 2', '(ant_d + spiel_locker) / 2',
             '-nut_y', 'nut_y', 'ant_unten', 'ant_unten + pfosten_h + 1 mm', WEG, B)

    # Rippen an den Stegkanten: versteifen den langen Steg, dazwischen liegt
    # die Antennenzuleitung.
    for name, ya, yb in (('Rippe_links', '-steg_b / 2', '-(steg_b / 2 - rippe_b)'),
                         ('Rippe_rechts', 'steg_b / 2 - rippe_b', 'steg_b / 2')):
        b.quader(name, 'x_hinten', '-halter_t / 2', ya, yb,
                 'platte_d', 'platte_d + rippe_h', DAZU, B)

    # Modulhalter wie am Prüfstand: vier Eckpfosten, oben die Tasche für die
    # Platine ausgespart. Bauteilseite oben, mit Klebeband fixiert.
    x_seiten = [('mod_x0 - mod_wand', 'mod_x0 + mod_auflage'),
                ('mod_x1 - mod_auflage', 'mod_x1 + mod_wand')]
    y_seiten = [('-mod_y - mod_wand', '-mod_y + mod_auflage'),
                ('mod_y - mod_auflage', 'mod_y + mod_wand')]
    for i, (xa, xb) in enumerate(x_seiten):
        for j, (ya, yb) in enumerate(y_seiten):
            b.quader('Modul_Ecke_{}{}'.format(i + 1, j + 1), xa, xb, ya, yb,
                     'platte_d', 'platte_d + modul_hoehe + mod_kragen', DAZU, B)
    b.quader('Modul_Tasche', 'mod_x0', 'mod_x1', '-mod_y', 'mod_y',
             'platte_d + modul_hoehe', 'platte_d + modul_hoehe + mod_kragen + 1 mm', WEG, B)

    # Batterieköcher: Der 9-V-Block steht aufrecht, Kontakte oben, breite
    # Seiten quer zur Achse. Griffmulden in den breiten Wänden, darunter ein
    # Loch zum Herausdrücken.
    b.quader('Batterie_Koecher', 'bat_xa0', 'bat_xa1', '-bat_ya', 'bat_ya',
             'platte_d', 'bat_oben', DAZU, B)
    b.quader('Batterie_Tasche', 'bat_xi0', 'bat_xi1', '-bat_yi', 'bat_yi',
             'platte_d', 'bat_oben + 1 mm', WEG, B)
    b.quader('Batterie_Griffmulden', 'bat_xa0 - 1 mm', 'bat_xa1 + 1 mm',
             '-bat_griff_b / 2', 'bat_griff_b / 2',
             'bat_oben - bat_griff_t', 'bat_oben + 1 mm', WEG, B)
    b.zylinder('Batterie_Ausdrueckloch', 'bat_xm', '0 mm', 'bat_loch_d',
               '0 mm', 'platte_d', WEG, B)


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
        halter_bauen(b)

        # 4) Material: Test drinnen -> PLA
        for i in range(root.bRepBodies.count):
            material_zuweisen(app, design, root.bRepBodies.item(i), 'PLA')

        # 5) Ergebnis einpassen und Bericht ausgeben
        app.activeViewport.fit()
        gesamt = b.mm('gesamt_l')
        hinweise = [
            'Platte {:.0f} x {:.0f} mm{}'.format(
                gesamt, b.mm('platte_b'),
                ' – passt auf den A1' if max(gesamt, b.mm('platte_b')) <= BAURAUM_MM - 4
                else ' – ZU GROSS für den A1!'),
            'Antennennut {:.1f} mm breit, {:.1f} mm lang (wie Prüfstand Rev. 6), '
            'Antennenmitte {:.1f} mm über der Plattenunterseite'.format(
                b.mm('ant_d + spiel_locker'), b.mm('nut_l'), b.mm('ant_mitte')),
            'Modultasche {:.1f} x {:.1f} mm, {:.0f} mm hinter der Antennenebene'.format(
                b.mm('mod_b + spiel_locker'), b.mm('mod_b + spiel_locker'), b.mm('elek_abst')),
            'Batterieköcher innen {:.1f} x {:.1f} mm, {:.0f} mm tief, '
            'die Batterie schaut {:.1f} mm heraus'.format(
                b.mm('bat_b + spiel_locker'), b.mm('bat_t + spiel_locker'),
                b.mm('bat_tiefe'), b.mm('bat_ueber')),
            '! Zuleitung der Antenne messen: Sie muss von der Antenne bis zum Modul '
            'reichen. Länge nicht ändern, sondern elek_abst = {:.0f} mm anpassen.'.format(
                b.mm('elek_abst')),
            '! Vor dem Test an der Katze: Lötstellen und Antennenanschlüsse isolieren '
            '(dort liegen bis etwa 150 V Wechselspannung), Zuleitung am Pfosten und '
            'zwischen den Rippen festkleben, Kanten entgraten.',
            'Anschluss: 9-V-Clip mit Plus an +5-9V und Minus an GND. TXD und RXD '
            'bleiben frei. Eine Lesung zeigt die LED auf dem Modul.',
            'Druck: flach auf der Plattenunterseite, ohne Stützen.',
        ]
        if b.ungebunden:
            hinweise.append('! Nicht parametrisch gebunden: ' + ', '.join(b.ungebunden))
        validierungs_bericht(app, design, ui, hinweise=hinweise)

    except:
        if ui:
            ui.messageBox('Skript fehlgeschlagen:\n{}'.format(
                traceback.format_exc()))
