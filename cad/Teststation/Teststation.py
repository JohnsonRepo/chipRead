# Teststation.py – Druckteile der Teststation am Napf (docs/11)
#
# Aufbau (Vorgabe 20.11.2026): Die Spule (97er-Antenne des ZC-134, hohle Drahtspule
# 100 x 100 x 1,8 mm) steht um 45° geneigt mit der unteren Kante in einem gelaserten
# Schlitz der Spanplatte. Ein Einsatz hält sie, die Abdeckung klemmt den Einsatz auf
# die Platte, ist oben glatt und hat einen Rand für eine Silikonmatte. Darauf steht
# der Napf. An der rechten Seite hängt die Elektronikbox (Spax in die Plattenkante).
#
# Erzeugt ein neues Dokument (Bauteil, mehrere Körper):
#   - Abdeckung: Haube über die ganze Platte, mit Schürze um die Plattenkante,
#     glatter Decke und Rand für die Matte, Anschlagwand hinter dem Einsatz,
#     Durchlass für die Zuleitung zur Box an der rechten Seite
#   - Einsatz_45: zwei Wangen mit 45°-Nut für die Seiten der Spule, zwei Stege
#     unten. Um 180° gedreht gilt er für die andere Kipprichtung:
#       Schlitz 1 (Mitte): hohe Kante vorn, zur Katze
#       Schlitz 2 (vorn):  hohe Kante hinten, unter dem Napf
#   - Elektronikbox und Elektronikbox_Deckel: Lesemodul, ESP32, 9-V-Akku, NP-F750
#   - REF_Platte, REF_Spule, REF_Napf: nur zur Ansicht, nicht drucken
#
# Koordinaten (mm): x ab der Vorderkante der Platte (Seite der Katze) zum Napf,
# y nach rechts aus Sicht der Katze (Plattenmitte y = 0), z nach oben,
# Plattenoberseite z = 0, Boden z = -PLATTE_D. Der Einsatz steht für Schlitz 1.
#
# Die Lage der geneigten Spule und der Schlitze kommt aus laser.py im selben
# Ordner (lage()), damit Platte und Druckteile zusammenpassen. Außerhalb von
# Fusion gestartet (python3 cad/Teststation/Teststation.py) rechnet das Skript
# nur die Maße und prüft Abstände und Bauraum, ohne Geometrie.
#
# Daneben gehört die gleichnamige .manifest-Datei.

import math
import os
import sys
import traceback

try:
    import adsk.core
    import adsk.fusion
except ImportError:            # außerhalb von Fusion: nur Maßprüfung
    adsk = None

SKRIPT_NAME = 'Teststation'    # = Dateiname des Skripts
REVISION = 2                   # bei jeder Änderung hochzählen
# r1: Keile ±30/±45° vor der Platte (verworfen 20.11.2026).
# r2: Neuer Aufbau nach Vorgabe: Spule 45° unter dem Napf, Schlitz in der Platte,
#     drehbarer Einsatz, Abdeckung mit Rand für die Silikonmatte, Elektronikbox
#     an der Seite mit Spax.

BAURAUM_MM = 256.0             # Bambu Lab A1

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import laser as L              # Maße und Lage der Spule, eine Quelle für Platte und Druck

LAGE_VORN = L.lage('vorn')     # Schlitz 1
LAGE_HINTEN = L.lage('hinten') # Schlitz 2
PLATTE_L, PLATTE_B, PLATTE_D = L.PLATTE_L, L.PLATTE_B, L.PLATTE_D
YM = PLATTE_B / 2

# --- Spiele (druckgerecht.md) -------------------------------------------------
SPIEL_GLEIT = 0.2
SPIEL_LOCKER = 0.4

# --- Abdeckung ----------------------------------------------------------------
HAUBE_WAND = 2.4
HAUBE_SPIEL = 0.2         # je Seite um die Platte
SCHUERZE = 8.0            # so weit greift die Haube über die Plattenkante
DECKE = 4.0               # glatte Oberseite, trägt Matte und Napf
RAND_H = 4.0              # Rand um die Silikonmatte
EINSATZ_LUFT_OBEN = 1.5   # Spule bis zur Decke
KLEMMUNG = 0.2            # Einsatz so viel höher als der Innenraum: wird geklemmt
ANSCHLAG_LUFT = 1.0       # Einsatz bis zur Anschlagwand
KABEL_X = (20.0, 70.0)    # Durchlass für die Zuleitung, rechte Seite
KABEL_Z = 12.0            # Höhe des Durchlasses über der Platte

# --- Einsatz ------------------------------------------------------------------
NUT_SPIEL = 0.4           # Nut in der Wange: Dicke der Spule + Spiel (gesamt)
NUT_TIEFE_SPIEL = 0.3     # Wange bis zur Spule, innen und außen
WANGE_WAND = 2.4          # Wand hinter der Nut
WANGE_OBEN = 12.0         # Auflage der Decke oben auf jeder Wange
STEG_H = 6.0
STEG_HINTEN_LUFT = 1.1    # Steg hinter der Spule bis zur Spule (bei z = 0)

# --- Elektronikbox ------------------------------------------------------------
# Innenmaße für NP-F750 (ca. 70 x 38 x 38), 9-V-Block (48,5 x 26,5 x 17,5),
# Lesemodul ZC-134 (33 x 33, ca. 16 hoch) und ESP32-Board (ca. 60 x 32 x 15).
# Alles Schätzungen, vor dem Druck mit den echten Teilen vergleichen.
BOX_INNEN = (150.0, 64.0, 45.0)   # x, y, z
BOX_WAND = 2.4
BOX_BODEN = 2.0
BOX_LUFT = 0.4            # Box bis zur Abdeckung
FLANSCH_D = 3.0           # Flansch zwischen Box und Plattenkante, unter der Schürze
SPAX_X = (25.0, 77.5, 130.0)
SPAX_LOCH = 4.5           # Spax 4 x 30
DECKEL_D = 2.0
KRAGEN_H = 3.0

MATTE_D = 2.0             # nur für die Ansicht und die Napfhöhe (Annahme)
NAPF_D, NAPF_H = 130.0, 30.0

MATERIAL_PRAEFIX = [('Abdeckung', 'PETG'), ('Einsatz', 'PETG'), ('Elektronikbox', 'PETG'),
                    ('REF_Platte', 'Spanplatte'), ('REF_Napf', 'Aluminum 6061'), ('REF_Spule', 'Copper')]


# =============================================================================
# Maße (ohne Fusion)
# =============================================================================

def masse():
    lv = LAGE_VORN
    innen_h = math.ceil((lv['hoechster_punkt'] + EINSATZ_LUFT_OBEN) * 2) / 2   # auf 0,5 mm
    e_vorn, e_hinten = lv['einsatz']
    y_innen = L.SPULE_AUSSEN / 2 - L.SPULE_BUENDEL - NUT_TIEFE_SPIEL
    y_nut = L.SPULE_AUSSEN / 2 + NUT_TIEFE_SPIEL
    m = dict(
        innen_h=innen_h,
        einsatz_h=innen_h + KLEMMUNG,
        haube_x=(-HAUBE_SPIEL - HAUBE_WAND, PLATTE_L + HAUBE_SPIEL + HAUBE_WAND),
        haube_y=YM + HAUBE_SPIEL + HAUBE_WAND,
        innen_x=(-HAUBE_SPIEL, PLATTE_L + HAUBE_SPIEL), innen_y=YM + HAUBE_SPIEL,
        decke_z=innen_h + DECKE, oben_z=innen_h + DECKE + RAND_H,
        e_vorn=e_vorn, e_hinten=e_hinten,
        anschlag_x=(e_hinten + ANSCHLAG_LUFT, e_hinten + ANSCHLAG_LUFT + HAUBE_WAND),
        y_innen=y_innen, y_nut=y_nut, y_aussen=y_nut + WANGE_WAND,
        box_y0=YM + HAUBE_SPIEL + HAUBE_WAND + BOX_LUFT,
    )
    m['box_y1'] = m['box_y0'] + 2 * BOX_WAND + BOX_INNEN[1]
    m['box_z1'] = -PLATTE_D + BOX_BODEN + BOX_INNEN[2]
    m['spax_z'] = (-PLATTE_D + -SCHUERZE) / 2
    m['napf_unten'] = m['decke_z'] + MATTE_D
    return m


def wange_polygon(m):
    """Umriss einer Wange in der xz-Ebene (Einsatz für Schlitz 1, hohe Kante vorn)."""
    return [(m['e_hinten'], 0.0), (m['e_vorn'], 0.0), (m['e_vorn'], m['einsatz_h']),
            (m['e_vorn'] + WANGE_OBEN, m['einsatz_h'])]


def nut_polygon(lage, verlaengerung=120.0):
    """Band um die Spulenebene (Dicke + Spiel), von unterhalb der Platte bis über den Einsatz."""
    s, n = lage['s'], lage['n']
    h = (L.SPULE_DICKE + NUT_SPIEL) / 2
    u0, z0 = lage['u0'], lage['z0']
    a = (u0 - 5 * s[0], z0 - 5 * s[1])
    b = (u0 + verlaengerung * s[0], z0 + verlaengerung * s[1])
    return [(a[0] - h * n[0], a[1] - h * n[1]), (a[0] + h * n[0], a[1] + h * n[1]),
            (b[0] + h * n[0], b[1] + h * n[1]), (b[0] - h * n[0], b[1] - h * n[1])]


def _abstand_linie(p, a, b):
    """Vorzeichenbehafteter Abstand von p zur Geraden a -> b (positiv links)."""
    dx, dz = b[0] - a[0], b[1] - a[1]
    return ((p[0] - a[0]) * dz - (p[1] - a[1]) * dx) / math.hypot(dx, dz)


def pruefen():
    """Abstände und Bauraum ohne Fusion. Gibt (zeilen, fehler) zurück."""
    m = masse()
    lv = LAGE_VORN
    zeilen, fehler = [], []
    zeilen.append('Spule {:.0f}° geneigt, oberste Kante {:.1f} mm über der Platte, Innenhöhe der '
                  'Abdeckung {:.1f} mm, Einsatz {:.1f} mm (klemmt {:.1f} mm)'.format(
                      L.KIPPWINKEL, lv['hoechster_punkt'], m['innen_h'], m['einsatz_h'], KLEMMUNG))
    zeilen.append('Napf steht {:.0f} mm über der Platte, {:.0f} mm über dem Boden (Matte {:.0f} mm angenommen)'.format(
        m['napf_unten'], m['napf_unten'] + PLATTE_D, MATTE_D))
    for name, l in (('Schlitz 1, hohe Kante vorn', LAGE_VORN), ('Schlitz 2, hohe Kante hinten', LAGE_HINTEN)):
        zeilen.append('{}: Schlitz x = {:.2f}-{:.2f}, Spulenmitte {:.0f} mm hinter der Vorderkante, '
                      '{:.0f} mm über der Platte'.format(name, l['schlitz'][0], l['schlitz'][1],
                                                          l['mitte_u'], l['mitte_z']))

    # Spule liegt mit Abstand in der Wange
    p1, _, _, p4 = wange_polygon(m)
    s, n, h = lv['s'], lv['n'], L.SPULE_DICKE / 2
    oben_hinten = (lv['u0'] + L.SPULE_AUSSEN * s[0] + h * n[0], lv['z0'] + L.SPULE_AUSSEN * s[1] + h * n[1])
    rand_oben = -_abstand_linie(oben_hinten, p1, p4)
    # Rückseite der Spule bei z = 0
    unten_hinten = (lv['u0'] + h * n[0], lv['z0'] + h * n[1])
    u_bei_null = unten_hinten[0] + (0 - unten_hinten[1]) * s[0] / s[1]
    rand_unten = -_abstand_linie((u_bei_null, 0.0), p1, p4)
    zeilen.append('Spule in der Wange: {:.1f} mm Fleisch oben, {:.1f} mm unten'.format(rand_oben, rand_unten))
    if min(rand_oben, rand_unten) < 3:
        fehler.append('Wange zu schmal um die Spule')
    steg_x = u_bei_null + STEG_HINTEN_LUFT
    if steg_x > m['e_hinten'] - 3:
        fehler.append('Hinterer Steg zu schmal')
    if lv['oben_z'] + h > m['innen_h'] - 0.5:
        fehler.append('Spule stößt an die Decke')
    if m['e_vorn'] < -HAUBE_SPIEL + 0.5:
        fehler.append('Einsatz steht über die Plattenkante')
    if m['y_aussen'] > m['innen_y'] - 1:
        fehler.append('Einsatz breiter als die Abdeckung innen')

    # Bauraum
    teile = {
        'Abdeckung': (m['haube_x'][1] - m['haube_x'][0], 2 * m['haube_y'], SCHUERZE + m['oben_z']),
        'Einsatz_45': (m['e_hinten'] - m['e_vorn'], 2 * m['y_aussen'], m['einsatz_h']),
        'Elektronikbox': (PLATTE_L, m['box_y1'] - m['box_y0'] + FLANSCH_D, m['box_z1'] + PLATTE_D),
    }
    for name, g in teile.items():
        zeilen.append('{}: {:.0f} x {:.0f} x {:.0f} mm'.format(name, *g))
        if max(g) > BAURAUM_MM - 6:
            fehler.append('{} passt nicht auf den A1'.format(name))
    zeilen.append('Matte: auf {:.0f} x {:.0f} mm zuschneiden, Rand {:.0f} mm hoch'.format(
        m['innen_x'][1] - m['innen_x'][0], 2 * m['innen_y'], RAND_H))
    if not (-PLATTE_D + 5 < m['spax_z'] < -SCHUERZE - 3):
        fehler.append('Spax-Löcher zu dicht an Schürze oder Boden')
    if NAPF_D > 2 * m['innen_y']:
        fehler.append('Napf passt nicht in den Rand')
    return zeilen, fehler


# =============================================================================
# Fusion
# =============================================================================

if adsk:
    NEU = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
    DAZU = adsk.fusion.FeatureOperations.JoinFeatureOperation
    WEG = adsk.fusion.FeatureOperations.CutFeatureOperation


def pt(x, y, z):
    """mm -> Point3D (cm)"""
    return adsk.core.Point3D.create(x / 10.0, y / 10.0, z / 10.0)


def VI(ausdruck):
    return adsk.core.ValueInput.createByString(ausdruck)


# --- Materialien (Standardblock, in jedem Skript identisch) ------------------
# Eigene Materialien: Name -> (Basis in Bibliothek, Basis-Dichte, Ziel-Dichte) in g/cm³
EIGENE_MATERIALIEN = {
    'PLA':  ('ABS Plastic', 1.06, 1.24),
    'PETG': ('ABS Plastic', 1.06, 1.27),
    # nur in diesem Skript:
    'Spanplatte': ('ABS Plastic', 1.06, 0.65),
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
    """Skizzen aus Modellpunkten (mm) über modelToSketchSpace, damit die Lage
    der Skizzenachsen auf Ebenen keine Rolle spielt."""

    def __init__(self, design, root):
        self.design, self.root = design, root
        self.feats = root.features
        self.warnungen = []

    def skizze(self, ebene, name):
        sk = self.root.sketches.add(ebene)
        sk.name = name
        return sk

    def polygon(self, sk, punkte):
        """Geschlossener Linienzug aus Modellpunkten (x, y, z) in mm."""
        linien = sk.sketchCurves.sketchLines
        ps = [sk.modelToSketchSpace(pt(*p)) for p in punkte]
        erste = vorige = None
        for i in range(len(ps)):
            start = vorige.endSketchPoint if vorige else ps[0]
            if i == len(ps) - 1:
                l = linien.addByTwoPoints(start, erste.startSketchPoint)
            else:
                l = linien.addByTwoPoints(start, ps[i + 1])
            erste = erste or l
            vorige = l

    def ebene_xz(self, y_mm):
        """Konstruktionsebene parallel zu XZ bei y = y_mm (Vorzeichen geprüft)."""
        ebenen = self.root.constructionPlanes
        if abs(y_mm) < 1e-9:
            return self.root.xZConstructionPlane
        for vz in (1, -1):
            pi = ebenen.createInput()
            pi.setByOffset(self.root.xZConstructionPlane, VI('{} mm'.format(vz * y_mm)))
            e = ebenen.add(pi)
            if abs(e.geometry.origin.y * 10 - y_mm) < 0.01:
                e.isLightBulbOn = False
                return e
            e.deleteMe()
        raise RuntimeError('Ebene bei y = {} mm nicht anlegbar'.format(y_mm))

    def profil_xz(self, name, punkte_xz, y0, y1, op=None, koerper=None):
        """Polygon in der xz-Ebene, in y von y0 bis y1 extrudiert (symmetrisch um die Mitte)."""
        ym, laenge = (y0 + y1) / 2, abs(y1 - y0)
        sk = self.skizze(self.ebene_xz(ym), name)
        self.polygon(sk, [(x, ym, z) for x, z in punkte_xz])
        ei = self.feats.extrudeFeatures.createInput(kleinstes_profil(sk), op if op is not None else NEU)
        ei.setSymmetricExtent(VI('{} mm'.format(laenge)), True)
        if koerper is not None:
            ei.participantBodies = [koerper]
        f = self.feats.extrudeFeatures.add(ei)
        if op is None:
            f.bodies.item(0).name = name
            return f.bodies.item(0)
        return f

    def quader(self, name, x0, x1, y0, y1, z0, z1, op=None, koerper=None):
        """Achsparalleler Quader (mm). op None = neuer Körper."""
        sk = self.skizze(self.root.xYConstructionPlane, name)
        sk.sketchCurves.sketchLines.addTwoPointRectangle(pt(x0, y0, 0), pt(x1, y1, 0))
        return self._hoch(sk, name, z0, z1, op, koerper)

    def zylinder(self, name, cx, cy, d, z0, z1, op=None, koerper=None):
        sk = self.skizze(self.root.xYConstructionPlane, name)
        sk.sketchCurves.sketchCircles.addByCenterRadius(pt(cx, cy, 0), d / 20.0)
        return self._hoch(sk, name, z0, z1, op, koerper)

    def loch_y(self, name, cx, cz, d, y0, y1, koerper):
        """Waagerechtes Loch in y-Richtung von y0 bis y1."""
        ym = (y0 + y1) / 2
        sk = self.skizze(self.ebene_xz(ym), name)
        sk.sketchCurves.sketchCircles.addByCenterRadius(sk.modelToSketchSpace(pt(cx, ym, cz)), d / 20.0)
        ei = self.feats.extrudeFeatures.createInput(kleinstes_profil(sk), WEG)
        ei.setSymmetricExtent(VI('{} mm'.format(abs(y1 - y0))), True)
        ei.participantBodies = [koerper]
        return self.feats.extrudeFeatures.add(ei)

    def _hoch(self, sk, name, z0, z1, op, koerper):
        ei = self.feats.extrudeFeatures.createInput(kleinstes_profil(sk), op if op is not None else NEU)
        if abs(z0) > 1e-9:
            ei.startExtent = adsk.fusion.OffsetStartDefinition.create(VI('{} mm'.format(z0)))
        ei.setDistanceExtent(False, VI('{} mm'.format(z1 - z0)))
        if koerper is not None:
            ei.participantBodies = [koerper]
        f = self.feats.extrudeFeatures.add(ei)
        if op is None:
            f.bodies.item(0).name = name
            return f.bodies.item(0)
        return f

    def kanten_runden(self, koerper, auswahl, radius_mm, name):
        """Rundet die Kanten, für die auswahl(kante) True liefert."""
        try:
            kanten = adsk.core.ObjectCollection.create()
            for i in range(koerper.edges.count):
                k = koerper.edges.item(i)
                if auswahl(k):
                    kanten.add(k)
            if kanten.count == 0:
                return
            fi = self.feats.filletFeatures.createInput()
            fi.edgeSetInputs.addConstantRadiusEdgeSet(kanten, VI('{} mm'.format(radius_mm)), True)
            self.feats.filletFeatures.add(fi)
        except:
            self.warnungen.append('Verrundung "{}" nicht gelungen, Kanten von Hand brechen'.format(name))


def kleinstes_profil(sk):
    return min((sk.profiles.item(i) for i in range(sk.profiles.count)),
               key=lambda p: p.areaProperties().area)


def _kante_bei(kante, z=None, x=None, y=None, tol=0.05):
    """True, wenn beide Endpunkte der Kante auf den angegebenen Koordinaten (mm) liegen."""
    for p in (kante.startVertex.geometry, kante.endVertex.geometry):
        for soll, ist in ((z, p.z), (x, p.x), (y, p.y)):
            if soll is not None and abs(ist * 10 - soll) > tol:
                return False
    return True


def abdeckung_bauen(b, m):
    x0, x1 = m['haube_x']
    xi0, xi1 = m['innen_x']
    ya, yi = m['haube_y'], m['innen_y']
    haube = b.quader('Abdeckung', x0, x1, -ya, ya, -SCHUERZE, m['oben_z'])
    b.quader('Abdeckung_Innenraum', xi0, xi1, -yi, yi, -SCHUERZE - 1, m['innen_h'], WEG, haube)
    b.quader('Abdeckung_Mattenfeld', xi0, xi1, -yi, yi, m['decke_z'], m['oben_z'] + 1, WEG, haube)
    ax0, ax1 = m['anschlag_x']
    b.quader('Abdeckung_Anschlag', ax0, ax1, -yi - 0.5, yi + 0.5, 0, m['innen_h'] + 0.5, DAZU, haube)
    b.quader('Abdeckung_Kabel', KABEL_X[0], KABEL_X[1], yi - 1, ya + 1, -SCHUERZE - 1, KABEL_Z, WEG, haube)
    # Oberkante des Rands und senkrechte Außenecken runden (Katze)
    b.kanten_runden(haube, lambda k: _kante_bei(k, z=m['oben_z']), 0.8, 'Rand oben')
    b.kanten_runden(haube, lambda k: any(_kante_bei(k, x=xx, y=yy) for xx in (x0, x1) for yy in (-ya, ya)),
                    3.0, 'Außenecken')
    return haube


def einsatz_bauen(b, m):
    wange = wange_polygon(m)
    nut = nut_polygon(LAGE_VORN)
    einsatz = None
    for seite in (1, -1):
        y0, y1 = seite * m['y_innen'], seite * m['y_aussen']
        if einsatz is None:
            einsatz = b.profil_xz('Einsatz_45', wange, y0, y1)
        else:
            b.profil_xz('Einsatz_Wange_links', wange, y0, y1, DAZU, einsatz)
    # Stege unten, vor und hinter der Spule
    lv = LAGE_VORN
    h = L.SPULE_DICKE / 2
    unten_hinten = (lv['u0'] + h * lv['n'][0], lv['z0'] + h * lv['n'][1])
    u_null = unten_hinten[0] - unten_hinten[1] * lv['s'][0] / lv['s'][1]
    b.quader('Einsatz_Steg_hinten', u_null + STEG_HINTEN_LUFT, m['e_hinten'], -m['y_aussen'], m['y_aussen'],
             0, STEG_H, DAZU, einsatz)
    b.quader('Einsatz_Steg_vorn', m['e_vorn'], m['e_vorn'] + 6.0, -m['y_aussen'], m['y_aussen'],
             0, STEG_H, DAZU, einsatz)
    # Nut für die Seiten der Spule, zur Innenseite der Wange offen
    for seite in (1, -1):
        b.profil_xz('Einsatz_Nut', nut, seite * (m['y_innen'] - 1.0), seite * m['y_nut'], WEG, einsatz)
    return einsatz


def box_bauen(b, m):
    y0, y1 = m['box_y0'], m['box_y1']
    z0, z1 = -PLATTE_D, m['box_z1']
    box = b.quader('Elektronikbox', 0, PLATTE_L, y0, y1, z0, z1)
    b.quader('Elektronikbox_Innen', BOX_WAND, PLATTE_L - BOX_WAND, y0 + BOX_WAND, y1 - BOX_WAND,
             z0 + BOX_BODEN, z1 + 1, WEG, box)
    # Flansch unter der Schürze bis an die Plattenkante
    b.quader('Elektronikbox_Flansch', 10, PLATTE_L - 10, YM, y0 + 0.5, z0 + 1, -SCHUERZE - 1, DAZU, box)
    for x in SPAX_X:
        b.loch_y('Elektronikbox_Spax', x, m['spax_z'], SPAX_LOCH, YM - 1, y0 + BOX_WAND + 1, box)
    # Durchlass für die Zuleitung, gegenüber dem Durchlass der Abdeckung
    b.quader('Elektronikbox_Kabel', KABEL_X[0], KABEL_X[1], y0 - 1, y0 + BOX_WAND + 1, -2, z1 + 1, WEG, box)

    # Deckel neben der Box: Platte mit Kragen, der innen in die Box greift
    dy = y1 - y0 + 20
    deckel = b.quader('Elektronikbox_Deckel', 0, PLATTE_L, y0 + dy, y1 + dy, 0, DECKEL_D)
    k = SPIEL_LOCKER / 2
    xa0, xa1 = BOX_WAND + k, PLATTE_L - BOX_WAND - k
    ya0, ya1 = y0 + BOX_WAND + k + dy, y1 - BOX_WAND - k + dy
    b.quader('Elektronikbox_Kragen', xa0, xa1, ya0, ya1, DECKEL_D, DECKEL_D + KRAGEN_H, DAZU, deckel)
    b.quader('Elektronikbox_Kragen_innen', xa0 + 1.6, xa1 - 1.6, ya0 + 1.6, ya1 - 1.6, DECKEL_D,
             DECKEL_D + KRAGEN_H + 1, WEG, deckel)
    return box, deckel


def spule_bauen(b, lage):
    """Spule als dünner Rahmen, flach gebaut und dann in die Lage gedreht (nur Ansicht)."""
    a, i = L.SPULE_AUSSEN, L.SPULE_INNEN
    d = L.SPULE_DICKE
    sp = b.quader('REF_Spule', 0, a, -a / 2, a / 2, -d / 2, d / 2)
    b.quader('REF_Spule_innen', (a - i) / 2, (a + i) / 2, -i / 2, i / 2, -d, d, WEG, sp)
    try:
        # +x der flachen Spule soll in Fallrichtung s zeigen, Ursprung auf die untere Kante
        s = lage['s']
        winkel = math.atan2(-s[1], s[0])        # Drehung um +y: x -> (cos w, 0, -sin w)
        mat = adsk.core.Matrix3D.create()
        mat.setToRotation(winkel, adsk.core.Vector3D.create(0, 1, 0), adsk.core.Point3D.create(0, 0, 0))
        mat.translation = adsk.core.Vector3D.create(lage['u0'] / 10.0, 0, lage['z0'] / 10.0)
        menge = adsk.core.ObjectCollection.create()
        menge.add(sp)
        try:
            mi = b.feats.moveFeatures.createInput2(menge)
            mi.defineAsFreeMove(mat)
        except:
            mi = b.feats.moveFeatures.createInput(menge, mat)
        b.feats.moveFeatures.add(mi)
        hoch = b.root.bRepBodies.itemByName('REF_Spule').boundingBox.maxPoint.z * 10
        if abs(hoch - lage['hoechster_punkt']) > 1.0:
            b.warnungen.append('REF_Spule liegt nicht wie berechnet (oben {:.1f} statt {:.1f} mm), '
                               'nur Ansicht'.format(hoch, lage['hoechster_punkt']))
    except:
        b.warnungen.append('REF_Spule ließ sich nicht drehen, nur Ansicht')
    return sp


def referenz_bauen(b, m):
    b.quader('REF_Platte', 0, PLATTE_L, -YM, YM, -PLATTE_D, 0)
    napf = b.zylinder('REF_Napf', PLATTE_L / 2, 0, NAPF_D, m['napf_unten'], m['napf_unten'] + NAPF_H)
    b.zylinder('REF_Napf_innen', PLATTE_L / 2, 0, NAPF_D - 4, m['napf_unten'] + 2, m['napf_unten'] + NAPF_H + 1,
               WEG, napf)
    spule_bauen(b, LAGE_VORN)
    # Schlitze in der Referenzplatte
    platte = b.root.bRepBodies.itemByName('REF_Platte')
    for lage in (LAGE_VORN, LAGE_HINTEN):
        lo, hi = lage['schlitz']
        b.quader('REF_Schlitz', lo, hi, L.SCHLITZ_V[0] - YM, L.SCHLITZ_V[1] - YM, -L.SCHLITZ_TIEFE, 1,
                 WEG, platte)


def run(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface
        zeilen, fehler = pruefen()
        if fehler:
            ui.messageBox('Maße passen nicht:\n' + '\n'.join(fehler), SKRIPT_NAME)
            return

        doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        try:
            doc.name = '{}_r{}'.format(SKRIPT_NAME, REVISION)
        except RuntimeError:
            pass
        design = adsk.fusion.Design.cast(app.activeProduct)
        design.designType = adsk.fusion.DesignTypes.ParametricDesignType
        root = design.rootComponent
        b = Bauer(design, root)
        m = masse()

        referenz_bauen(b, m)
        einsatz_bauen(b, m)
        abdeckung_bauen(b, m)
        box_bauen(b, m)

        for i in range(root.bRepBodies.count):
            k = root.bRepBodies.item(i)
            for praefix, mat in MATERIAL_PRAEFIX:
                if k.name.startswith(praefix):
                    material_zuweisen(app, design, k, mat)
                    break
        # Abdeckung halb durchsichtig, damit Einsatz und Spule zu sehen sind
        try:
            root.bRepBodies.itemByName('Abdeckung').opacity = 0.35
        except:
            pass
        app.activeViewport.fit()

        hinweise = zeilen + [
            '',
            'Drucken (PETG, ohne Stützen): Abdeckung kopfüber auf dem Rand, Einsatz stehend auf den Stegen, '
            'Box auf dem Boden, Deckel flach.',
            'Einsatz für Schlitz 2 (hohe Kante hinten) um 180° drehen, sonst gleich.',
            'Box: 3 Spax 4 x 30 von innen durch Wand und Flansch in die Plattenkante, vorbohren Ø 2,5.',
            'Annahmen, vor dem Druck prüfen: Innenmaße der Box für NP-F750, 9-V-Block, Modul und ESP32 '
            '({:.0f} x {:.0f} x {:.0f} mm), Matte {:.0f} mm dick.'.format(*BOX_INNEN, MATTE_D),
            'Spule erst in der Passprobe aus laser.py prüfen. REF_-Körper nicht drucken.',
        ] + b.warnungen
        validierungs_bericht(app, design, ui, hinweise)
    except:
        if ui:
            ui.messageBox('Fehler:\n{}'.format(traceback.format_exc()))


if __name__ == '__main__' and adsk is None:
    z, f = pruefen()
    print('\n'.join(z))
    print('\n'.join('FEHLER: ' + x for x in f) if f else 'Prüfung bestanden')
    sys.exit(1 if f else 0)
