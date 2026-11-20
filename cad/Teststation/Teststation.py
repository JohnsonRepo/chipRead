# Teststation.py – Druckteile der Teststation am Napf (docs/11)
#
# Erzeugt ein neues Dokument (Bauteil, mehrere Körper):
#   - Keil_p45, Keil_m45, Keil_p30, Keil_m30: Antennenträger für 45° und 30°,
#     p = napfseitige Kante oben (Fläche schaut zur Katze), m = katzenseitige
#     Kante oben. Der Keil steht vor der Spanplatte auf dem Boden, eine Lasche
#     liegt auf der Platte und sitzt mit zwei Passstiften in den gebohrten
#     Löchern. In der Schrägfläche die Nut für die Spule (wie in der Platte),
#     die Zuleitungsnut zur rechten Seite und weiter an der Seite hinunter, vier
#     Löcher für die Stifte des Deckels.
#   - Deckel: 1,2 mm über der Spule, mit vier Stiften (alle Keile gleich)
#   - Passstift (2x): Ø 4,9 mit Kopf, durch die Lasche in die Platte
#   - Modulbox mit Deckel für das Lesemodul ZC-134 neben der Platte
#   - Kabelleiste: Abdeckung für das Kabel auf dem Boden
#   - Bohrlehre_Passstifte (ausgeblendet): Lochbild der Passstifte zum Prüfen
#   - REF_Platte, REF_Napf: nur zur Ansicht, nicht drucken
#
# Koordinaten (mm): Ursprung an der Vorderkante der Platte (Seite der Katze),
# Mitte, Plattenoberseite. x zum Napf, y nach rechts aus Sicht der Katze, z nach
# oben. Der Boden liegt bei z = -PLATTE_D. Die Keile stehen nebeneinander in y,
# der erste an der Platte.
#
# Maße der Spule, der Nut und der Passstifte kommen aus laser.py im selben
# Ordner, damit Platte und Keil zusammenpassen. Außerhalb von Fusion gestartet
# (python3 cad/Teststation/Teststation.py) rechnet das Skript nur die Maße und
# prüft Abstände und Bauraum, ohne Geometrie.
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
REVISION = 1                   # bei jeder Änderung hochzählen
# r1: Keile ±30/±45°, Deckel, Passstifte, Modulbox, Kabelleiste, Bohrlehre.

BAURAUM_MM = 256.0             # Bambu Lab A1

# --- Maße aus laser.py (eine Quelle für Platte und Keil) ---------------------
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    import laser as L
    MASSE_AUS = 'laser.py'
except Exception:              # Fallback, falls Fusion das Modul nicht findet
    L = None
    MASSE_AUS = 'Ersatzwerte im Skript (laser.py nicht gefunden)'


def _m(name, ersatz):
    return getattr(L, name, ersatz) if L else ersatz


PLATTE_L = _m('PLATTE_L', 155.0)
PLATTE_B = _m('PLATTE_B', 135.0)
PLATTE_D = _m('PLATTE_D', 25.0)
NAPF_D = _m('NAPF_D', 130.0)
NAPF_U = _m('NAPF_U', 88.0)
SPULE_AUSSEN = _m('SPULE_AUSSEN', 100.0)
SPULE_INNEN = _m('SPULE_INNEN', 97.0)
SPULE_ECKRADIUS = _m('SPULE_ECKRADIUS', 4.0)
SPULE_VORN = _m('SPULE_VORN', 10.0)
NUT_SPIEL = _m('NUT_SPIEL', 0.25)
NUT_TIEFE = _m('NUT_TIEFE', 2.0)
ZULEITUNG_U = _m('ZULEITUNG_U', 98.0)
ZULEITUNG_B = _m('ZULEITUNG_B', 3.0)
STIFT_U = _m('STIFT_U', 17.0)
STIFT_V_ABSTAND = _m('STIFT_V_ABSTAND', 70.0)
STIFT_BOHRUNG = _m('STIFT_BOHRUNG', 5.0)

SEITE_MITTE = (SPULE_AUSSEN + SPULE_INNEN) / 2          # Mittellinie der Wicklung
R_MITTE = SPULE_ECKRADIUS - (SPULE_AUSSEN - SPULE_INNEN) / 4
NUT_B = (SPULE_AUSSEN - SPULE_INNEN) / 2 + 2 * NUT_SPIEL
# Zuleitung: Abstand von der katzenseitigen Außenkante der Spule
ZULEITUNG_AB_KATZE = ZULEITUNG_U - SPULE_VORN

# --- Spiele (druckgerecht.md) -------------------------------------------------
SPIEL_PRESS = 0.05
SPIEL_GLEIT = 0.2
SPIEL_LOCKER = 0.4

# --- Keil ---------------------------------------------------------------------
KEILE = [(45, 1), (45, -1), (30, 1), (30, -1)]   # (Winkel, Richtung)
RAND_FLAECHE = 9.0        # Schrägfläche: Spule plus dieser Rand je Seite
FLAECHE = SPULE_AUSSEN + 2 * RAND_FLAECHE        # Länge in Fallrichtung und Breite
LASCHE_L = STIFT_U + 4.0  # reicht bis 4 mm hinter die Passstifte
LASCHE_D = 3.0
VERRUNDUNG = 2.0          # alle Kanten des Keils (Katze)
KEIL_ABSTAND = 160.0      # Keile nebeneinander in y
DECKEL_D = 1.2
DECKEL_RAND = 1.0         # Deckel je Seite kleiner als die Fläche
DECKEL_STIFT_D = 3.0      # Loch im Keil, Stift = Loch - SPIEL_PRESS
DECKEL_STIFT_L = 4.0
DECKEL_STIFT_POS = SPULE_AUSSEN / 2 + 4.5        # Stifte außerhalb der Nut, an den Ecken
KANAL_TIEFE = 2.0         # Zuleitungsnut in Fläche und Seite

# --- Passstift ------------------------------------------------------------------
STIFT_D = STIFT_BOHRUNG - 0.1   # in der gebohrten 5-mm-Bohrung der Platte
STIFT_L = 12.0 + LASCHE_D       # 12 mm in der Platte
STIFT_KOPF_D = 8.0
STIFT_KOPF_H = 1.5

# --- Modulbox (ZC-134, Platine 33 x 33 mm, Bauteilhöhe geschätzt) -------------
MOD_B = 33.0
MOD_H = 16.0              # Innenhöhe: Platine, Bauteile, Stiftleisten (Annahme)
BOX_WAND = 2.0
BOX_BODEN = 2.0
BOX_DECKEL_D = 1.6
BOX_KRAGEN_H = 3.0
BOX_SCHLITZ = (5.0, 5.0)  # Antennenzuleitung: Breite, Tiefe ab Oberkante
BOX_KABEL = (6.0, 5.0)    # Kabel zum ESP32

# --- Kabelleiste ------------------------------------------------------------------
LEISTE_L, LEISTE_B, LEISTE_H = 200.0, 14.0, 6.0
LEISTE_KANAL = (8.0, 4.0)  # Breite, Höhe des Kanals von unten

MATERIAL_PRAEFIX = [('Keil_', 'PETG'), ('Deckel', 'PETG'), ('Passstift', 'PETG'),
                    ('Kabelleiste', 'PETG'), ('Modulbox', 'PLA'), ('Bohrlehre_', 'PLA'),
                    ('REF_Platte', 'Spanplatte'), ('REF_Napf', 'Aluminum 6061')]


# =============================================================================
# Reine Geometrie (ohne Fusion): Keilquerschnitt und Lage der Spule
# =============================================================================

class Keil:
    """Querschnitt in der xz-Ebene und Koordinaten auf der Schrägfläche.
    s = Weg auf der Fläche von der niedrigen Kante aufwärts, q = quer (y)."""

    def __init__(self, winkel, richtung):
        self.winkel, self.richtung = winkel, richtung
        t = math.radians(winkel)
        self.c, self.s_ = math.cos(t), math.sin(t)
        self.name = 'Keil_{}{}'.format('p' if richtung > 0 else 'm', winkel)
        lang = FLAECHE * self.c
        hoch = FLAECHE * self.s_
        boden = -PLATTE_D
        if richtung > 0:      # niedrige Kante zur Katze, auf Höhe der Plattenoberseite
            self.unten = (-lang, 0.0)
            self.e = (self.c, self.s_)            # Fallrichtung aufwärts
            self.n = (-self.s_, self.c)           # Normale nach außen
            self.polygon = [(-lang, boden), (0.0, boden), (0.0, hoch), (-lang, 0.0)]
        else:                 # niedrige Kante an der Platte, bündig mit der Lasche
            self.unten = (0.0, LASCHE_D)
            self.e = (-self.c, self.s_)
            self.n = (self.s_, self.c)
            self.polygon = [(-lang, boden), (0.0, boden), (0.0, LASCHE_D), (-lang, LASCHE_D + hoch)]
        # Zuleitung: gemessen von der katzenseitigen Außenkante der Spule
        mitte = FLAECHE / 2
        if richtung > 0:
            self.s_zuleitung = mitte - SPULE_AUSSEN / 2 + ZULEITUNG_AB_KATZE
        else:
            self.s_zuleitung = mitte + SPULE_AUSSEN / 2 - ZULEITUNG_AB_KATZE

    def punkt(self, s, q, dy=0.0):
        """Punkt auf der Schrägfläche -> Modellkoordinaten (x, y, z) in mm."""
        return (self.unten[0] + s * self.e[0], dy + q, self.unten[1] + s * self.e[1])

    def masse(self):
        xs = [p[0] for p in self.polygon] + [LASCHE_L]
        zs = [p[1] for p in self.polygon]
        s_lo = FLAECHE / 2 - SPULE_AUSSEN / 2
        s_hi = FLAECHE / 2 + SPULE_AUSSEN / 2
        return dict(
            laenge=max(xs) - min(xs), hoehe=max(zs) - min(zs), breite=FLAECHE,
            spule_unten=self.punkt(s_lo, 0)[2], spule_oben=self.punkt(s_hi, 0)[2],
            spule_mitte_x=self.punkt(FLAECHE / 2, 0)[0] - NAPF_U,
            vorsprung=-min(xs))


def rundes_rechteck_lokal(s0, q0, a, b, r):
    """Segmente eines runden Rechtecks in Flächenkoordinaten:
    [('linie', p0, p1) | ('bogen', p0, pm, p1)], gegen den Uhrzeigersinn."""
    r = max(0.0, min(r, a / 2, b / 2))
    ha, hb = a / 2, b / 2
    k = r * (1 - math.sqrt(0.5))
    seg = []
    ecken = [  # (Ende der Seite, Bogenmitte, Anfang der nächsten Seite)
        ((s0 + ha, q0 + hb - r), (s0 + ha - k, q0 + hb - k), (s0 + ha - r, q0 + hb)),
        ((s0 - ha + r, q0 + hb), (s0 - ha + k, q0 + hb - k), (s0 - ha, q0 + hb - r)),
        ((s0 - ha, q0 - hb + r), (s0 - ha + k, q0 - hb + k), (s0 - ha + r, q0 - hb)),
        ((s0 + ha - r, q0 - hb), (s0 + ha - k, q0 - hb + k), (s0 + ha, q0 - hb + r)),
    ]
    for i, (ende, mitte, weiter) in enumerate(ecken):
        anfang = ecken[i - 1][2]
        seg.append(('linie', anfang, ende))
        if r > 0:
            seg.append(('bogen', ende, mitte, weiter))
    return seg


def pruefen():
    """Abstände und Bauraum ohne Fusion. Gibt (zeilen, fehler) zurück."""
    zeilen, fehler = [], []
    zeilen.append('Maße aus {}'.format(MASSE_AUS))
    zeilen.append('Schrägfläche {:.0f} x {:.0f} mm, Nut {:.2f} breit, {:.1f} tief'.format(
        FLAECHE, FLAECHE, NUT_B, NUT_TIEFE))
    for w, r in KEILE:
        k = Keil(w, r)
        m = k.masse()
        zeilen.append('{}: {:.0f} x {:.0f} x {:.0f} mm (x, y, z), steht {:.0f} mm vor der Platte, '
                      'Spule {:.0f}-{:.0f} mm über der Platte, Mitte {:.0f} mm vor der Napfmitte'.format(
                          k.name, m['laenge'], m['breite'], m['hoehe'], m['vorsprung'],
                          m['spule_unten'], m['spule_oben'], -m['spule_mitte_x']))
        if max(m['laenge'], m['breite'], m['hoehe']) > BAURAUM_MM - 6:
            fehler.append('{} passt nicht auf den A1'.format(k.name))
        s = k.s_zuleitung
        if not (FLAECHE / 2 - SPULE_AUSSEN / 2 + 10 < s < FLAECHE / 2 + SPULE_AUSSEN / 2 - 10):
            fehler.append('{}: Zuleitung nicht an der geraden Seite der Spule'.format(k.name))
    # Lasche gegen Napf und Nut der Platte
    napf_vorn = NAPF_U - NAPF_D / 2
    if LASCHE_L > napf_vorn - 1:
        fehler.append('Lasche ({:.0f} mm) reicht unter den Napf ({:.0f} mm)'.format(LASCHE_L, napf_vorn))
    # Deckelstifte: Abstand zur Nut und zum Rand der Fläche (nach Verrundung)
    nut_aussen = SPULE_AUSSEN / 2 + NUT_SPIEL
    wand_nut = DECKEL_STIFT_POS - DECKEL_STIFT_D / 2 - nut_aussen
    wand_rand = FLAECHE / 2 - DECKEL_STIFT_POS - DECKEL_STIFT_D / 2
    bis_verrundung = wand_rand - VERRUNDUNG
    zeilen.append('Deckelstifte: {:.1f} mm Wand zur Nut, {:.1f} mm zur Seitenfläche, {:.1f} mm bis zur '
                  'Verrundung'.format(wand_nut, wand_rand, bis_verrundung))
    if wand_nut < 1.5 or wand_rand < 2.5 or bis_verrundung < 0.5:
        fehler.append('Deckelstifte zu dicht an Nut oder Rand')
    if FLAECHE > PLATTE_B:
        fehler.append('Keil breiter als die Platte')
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
    der Skizzenachsen auf Ebenen und Flächen keine Rolle spielt."""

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

    def segmente(self, sk, segmente, abbild):
        """Segmente aus rundes_rechteck_lokal, abbild: lokale (s, q) -> Modellpunkt.
        Bögen speichert Fusion immer gegen den Uhrzeigersinn; ob Anfang und Ende
        vertauscht sind, hängt von der Lage der Skizze ab. Deshalb werden die
        Stoßpunkte über die Lage gesucht und mit Koinzidenz verbunden."""
        sp = lambda p: sk.modelToSketchSpace(pt(*abbild(*p)))
        linien, boegen = sk.sketchCurves.sketchLines, sk.sketchCurves.sketchArcs
        koinz = sk.geometricConstraints
        erster = letzter = None
        for i, seg in enumerate(segmente):
            letzte = i == len(segmente) - 1
            if seg[0] == 'linie':
                a = letzter if letzter is not None else sp(seg[1])
                e = erster if (letzte and erster is not None) else sp(seg[2])
                l = linien.addByTwoPoints(a, e)
                if erster is None:
                    erster = l.startSketchPoint
                letzter = l.endSketchPoint
            else:
                a3, e3 = sp(seg[1]), sp(seg[3])
                bogen = boegen.addByThreePoints(a3, sp(seg[2]), e3)
                anfang, ende = naechster(bogen, a3), naechster(bogen, e3)
                if letzter is not None:
                    koinz.addCoincident(anfang, letzter)
                if erster is None:
                    erster = anfang
                if letzte:
                    koinz.addCoincident(ende, erster)
                letzter = ende

    def extrudieren(self, profil, abstand_mm, op, koerper=None, symmetrisch=False):
        ei = self.feats.extrudeFeatures.createInput(profil, op)
        if symmetrisch:
            ei.setSymmetricExtent(VI('{} mm'.format(abstand_mm)), True)
        else:
            ei.setDistanceExtent(False, VI('{} mm'.format(abstand_mm)))
        if koerper is not None:
            ei.participantBodies = [koerper]
        return self.feats.extrudeFeatures.add(ei)

    def einschneiden(self, profil, tiefe_mm, koerper, name):
        """Von einer Fläche aus in den Körper schneiden. Die Richtung der
        Skizzennormale ist nicht garantiert: erst nach innen versuchen, dann
        andersherum, und prüfen, dass Volumen wegfällt."""
        name_k = koerper.name
        vorher = koerper.volume
        for richtung in (adsk.fusion.ExtentDirections.NegativeExtentDirection,
                         adsk.fusion.ExtentDirections.PositiveExtentDirection):
            try:
                ei = self.feats.extrudeFeatures.createInput(profil, WEG)
                ei.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(
                    VI('{} mm'.format(tiefe_mm))), richtung)
                ei.participantBodies = [koerper]
                f = self.feats.extrudeFeatures.add(ei)
                if self.root.bRepBodies.itemByName(name_k).volume < vorher - 1e-6:
                    return f
                f.deleteMe()
            except:
                pass
        self.warnungen.append('Schnitt "{}" nicht gelungen'.format(name))
        return None

    def flaeche(self, koerper, normale, nahe=None):
        """Ebene Fläche mit dieser äußeren Normale; bei mehreren die nächste an `nahe` (mm)."""
        beste, abstand = None, None
        for i in range(koerper.faces.count):
            f = koerper.faces.item(i)
            if f.geometry.surfaceType != adsk.core.SurfaceTypes.PlaneSurfaceType:
                continue
            ok, n = f.evaluator.getNormalAtPoint(f.pointOnFace)
            if not ok or n.x * normale[0] + n.y * normale[1] + n.z * normale[2] < 0.999:
                continue
            d = 0.0 if nahe is None else f.centroid.distanceTo(pt(*nahe))
            if beste is None or d < abstand:
                beste, abstand = f, d
        return beste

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

    def quader(self, name, x0, x1, y0, y1, z0, z1, op=None, koerper=None):
        """Achsparalleler Quader (mm). op None = neuer Körper."""
        sk = self.skizze(self.root.xYConstructionPlane, name)
        sk.sketchCurves.sketchLines.addTwoPointRectangle(pt(x0, y0, 0), pt(x1, y1, 0))
        return self._hoch(sk, name, z0, z1, op, koerper)

    def zylinder(self, name, cx, cy, d, z0, z1, op=None, koerper=None):
        sk = self.skizze(self.root.xYConstructionPlane, name)
        sk.sketchCurves.sketchCircles.addByCenterRadius(pt(cx, cy, 0), d / 20.0)
        return self._hoch(sk, name, z0, z1, op, koerper)

    def _hoch(self, sk, name, z0, z1, op, koerper):
        profil = min((sk.profiles.item(i) for i in range(sk.profiles.count)),
                     key=lambda p: p.areaProperties().area)
        ei = self.feats.extrudeFeatures.createInput(profil, op if op is not None else NEU)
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

    def verrunden(self, koerper, radius_mm, name):
        try:
            kanten = adsk.core.ObjectCollection.create()
            for i in range(koerper.edges.count):
                kanten.add(koerper.edges.item(i))
            fi = self.feats.filletFeatures.createInput()
            fi.edgeSetInputs.addConstantRadiusEdgeSet(kanten, VI('{} mm'.format(radius_mm)), True)
            self.feats.filletFeatures.add(fi)
        except:
            self.warnungen.append('Verrundung "{}" nicht gelungen, Kanten von Hand brechen'.format(name))


def naechster(kurve, punkt):
    """Anfangs- oder Endpunkt der Skizzenkurve, je nachdem, welcher näher an `punkt` liegt."""
    a, e = kurve.startSketchPoint, kurve.endSketchPoint
    return a if a.geometry.distanceTo(punkt) <= e.geometry.distanceTo(punkt) else e


def kleinstes_profil(sk):
    return min((sk.profiles.item(i) for i in range(sk.profiles.count)),
               key=lambda p: p.areaProperties().area)


def keil_bauen(b, keil, dy):
    """Ein Keil an der Querposition dy (mm)."""
    root = b.root
    sk = b.skizze(b.ebene_xz(dy), 'Skizze_' + keil.name)
    b.polygon(sk, [(x, dy, z) for x, z in keil.polygon])
    f = b.extrudieren(kleinstes_profil(sk), FLAECHE, NEU, symmetrisch=True)
    koerper = f.bodies.item(0)
    koerper.name = keil.name
    b.verrunden(koerper, VERRUNDUNG, keil.name)

    # Lasche auf der Platte mit den Löchern für die Passstifte
    b.quader(keil.name + '_Lasche', -1, LASCHE_L, dy - FLAECHE / 2, dy + FLAECHE / 2, 0, LASCHE_D,
             DAZU, koerper)
    for q in (-STIFT_V_ABSTAND / 2, STIFT_V_ABSTAND / 2):
        b.zylinder(keil.name + '_Stiftloch', STIFT_U, dy + q, STIFT_BOHRUNG + SPIEL_GLEIT,
                   -1, LASCHE_D + 1, WEG, koerper)

    # Schrägfläche: Nut für die Spule, Zuleitungsnut, Löcher für den Deckel
    mitte = (keil.unten[0] + keil.e[0] * FLAECHE / 2, dy, keil.unten[1] + keil.e[1] * FLAECHE / 2)
    schraeg = b.flaeche(koerper, (keil.n[0], 0.0, keil.n[1]), mitte)
    if schraeg is None:
        b.warnungen.append('{}: Schrägfläche nicht gefunden, keine Nut'.format(keil.name))
        return koerper
    abbild = lambda s, q: keil.punkt(s, q, dy)
    s0 = FLAECHE / 2
    sk = b.skizze(schraeg, keil.name + '_Nut')
    for d in (-NUT_B / 2, NUT_B / 2):
        b.segmente(sk, rundes_rechteck_lokal(s0, 0, SEITE_MITTE + 2 * d, SEITE_MITTE + 2 * d, R_MITTE + d),
                   abbild)
    b.einschneiden(kleinstes_profil(sk), NUT_TIEFE, koerper, keil.name + ' Nut')

    sz = keil.s_zuleitung
    q_innen = SPULE_AUSSEN / 2 - NUT_B / 2
    sk = b.skizze(b.flaeche(koerper, (keil.n[0], 0.0, keil.n[1]), mitte), keil.name + '_Zuleitung')
    b.polygon(sk, [abbild(sz - ZULEITUNG_B / 2, q_innen), abbild(sz + ZULEITUNG_B / 2, q_innen),
                   abbild(sz + ZULEITUNG_B / 2, FLAECHE / 2 + 2), abbild(sz - ZULEITUNG_B / 2, FLAECHE / 2 + 2)])
    b.einschneiden(kleinstes_profil(sk), KANAL_TIEFE, koerper, keil.name + ' Zuleitung')

    # an der rechten Seite senkrecht hinunter zum Boden
    x_k, _, z_k = keil.punkt(sz, 0)
    seite = b.flaeche(koerper, (0.0, 1.0, 0.0), (x_k, dy + FLAECHE / 2, -PLATTE_D / 2))
    if seite is not None:
        sk = b.skizze(seite, keil.name + '_Kanal')
        y = dy + FLAECHE / 2
        b.polygon(sk, [(x_k - ZULEITUNG_B / 2, y, -PLATTE_D - 1), (x_k + ZULEITUNG_B / 2, y, -PLATTE_D - 1),
                       (x_k + ZULEITUNG_B / 2, y, z_k + 1), (x_k - ZULEITUNG_B / 2, y, z_k + 1)])
        b.einschneiden(kleinstes_profil(sk), KANAL_TIEFE, koerper, keil.name + ' Kanal')
    else:
        b.warnungen.append('{}: rechte Seitenfläche nicht gefunden, kein Kabelkanal'.format(keil.name))

    sk = b.skizze(b.flaeche(koerper, (keil.n[0], 0.0, keil.n[1]), mitte), keil.name + '_Deckellöcher')
    for qs in (-1, 1):
        for qq in (-1, 1):
            m = abbild(s0 + qs * DECKEL_STIFT_POS, qq * DECKEL_STIFT_POS)
            sk.sketchCurves.sketchCircles.addByCenterRadius(sk.modelToSketchSpace(pt(*m)),
                                                            DECKEL_STIFT_D / 20.0)
    profile = adsk.core.ObjectCollection.create()
    for i in range(sk.profiles.count):
        profile.add(sk.profiles.item(i))
    b.einschneiden(profile, DECKEL_STIFT_L + 1, koerper, keil.name + ' Deckellöcher')
    return koerper


def kleinteile_bauen(b, x0, y0):
    """Deckel, Passstifte, Modulbox, Kabelleiste, Bohrlehre: liegen ab (x0, y0) flach auf z = 0."""
    teile = []
    # Deckel: liegt mit den Stiften nach oben (so wird er gedruckt)
    dk = FLAECHE - 2 * DECKEL_RAND
    cx, cy = x0 + dk / 2, y0 + dk / 2
    sk = b.skizze(b.root.xYConstructionPlane, 'Deckel')
    b.segmente(sk, rundes_rechteck_lokal(cx, cy, dk, dk, 6.0), lambda s, q: (s, q, 0))
    f = b.extrudieren(kleinstes_profil(sk), DECKEL_D, NEU)
    deckel = f.bodies.item(0)
    deckel.name = 'Deckel'
    for qs in (-1, 1):
        for qq in (-1, 1):
            b.zylinder('Deckel_Stift', cx + qs * DECKEL_STIFT_POS, cy + qq * DECKEL_STIFT_POS,
                       DECKEL_STIFT_D - SPIEL_PRESS, DECKEL_D, DECKEL_D + DECKEL_STIFT_L, DAZU, deckel)
    teile.append(deckel)

    # Passstifte: Kopf unten (so gedruckt), Schaft nach oben
    x = x0 + dk + 20
    for i in range(2):
        st = b.zylinder('Passstift_{}'.format(i + 1), x + i * 15, y0 + 10, STIFT_KOPF_D, 0, STIFT_KOPF_H)
        b.zylinder('Passstift_Schaft', x + i * 15, y0 + 10, STIFT_D, STIFT_KOPF_H, STIFT_KOPF_H + STIFT_L,
                   DAZU, st)
        teile.append(st)

    # Modulbox
    innen = MOD_B + SPIEL_LOCKER
    aussen = innen + 2 * BOX_WAND
    bx, by = x, y0 + 30
    box = b.quader('Modulbox', bx, bx + aussen, by, by + aussen, 0, BOX_BODEN + MOD_H)
    b.quader('Modulbox_Innen', bx + BOX_WAND, bx + BOX_WAND + innen, by + BOX_WAND, by + BOX_WAND + innen,
             BOX_BODEN, BOX_BODEN + MOD_H + 1, WEG, box)
    oben = BOX_BODEN + MOD_H
    sb, st_ = BOX_SCHLITZ
    b.quader('Modulbox_Schlitz_Antenne', bx - 1, bx + BOX_WAND + 1, by + aussen / 2 - sb / 2,
             by + aussen / 2 + sb / 2, oben - st_, oben + 1, WEG, box)
    kb, kt = BOX_KABEL
    b.quader('Modulbox_Schlitz_Kabel', bx + aussen - BOX_WAND - 1, bx + aussen + 1, by + aussen / 2 - kb / 2,
             by + aussen / 2 + kb / 2, oben - kt, oben + 1, WEG, box)
    teile.append(box)
    # Deckel der Box: Platte mit Kragen, der innen in die Box greift
    dx = bx + aussen + 10
    bd = b.quader('Modulbox_Deckel', dx, dx + aussen, by, by + aussen, 0, BOX_DECKEL_D)
    kr = innen - SPIEL_LOCKER
    b.quader('Modulbox_Kragen', dx + (aussen - kr) / 2, dx + (aussen + kr) / 2, by + (aussen - kr) / 2,
             by + (aussen + kr) / 2, BOX_DECKEL_D, BOX_DECKEL_D + BOX_KRAGEN_H, DAZU, bd)
    b.quader('Modulbox_Kragen_innen', dx + (aussen - kr) / 2 + 1.6, dx + (aussen + kr) / 2 - 1.6,
             by + (aussen - kr) / 2 + 1.6, by + (aussen + kr) / 2 - 1.6, BOX_DECKEL_D,
             BOX_DECKEL_D + BOX_KRAGEN_H + 1, WEG, bd)
    teile.append(bd)

    # Kabelleiste: liegt über dem Kabel, Kanal von unten
    ly = y0 + 30 + aussen + 15
    le = b.quader('Kabelleiste', x0, x0 + LEISTE_L, ly, ly + LEISTE_B, 0, LEISTE_H)
    kb, kh = LEISTE_KANAL
    b.quader('Kabelleiste_Kanal', x0 - 1, x0 + LEISTE_L + 1, ly + (LEISTE_B - kb) / 2, ly + (LEISTE_B + kb) / 2,
             -1, kh, WEG, le)
    teile.append(le)
    return teile


def bohrlehre_bauen(b):
    """Lochbild der Passstifte auf der Platte, mit Anschlag an der Vorderkante. Ausgeblendet."""
    halb = STIFT_V_ABSTAND / 2 + 15
    lehre = b.quader('Bohrlehre_Passstifte', 0, STIFT_U + 10, -halb, halb, 0, 3)
    b.quader('Bohrlehre_Anschlag', -3, 0, -halb, halb, -6, 3, DAZU, lehre)
    for q in (-STIFT_V_ABSTAND / 2, STIFT_V_ABSTAND / 2):
        b.zylinder('Bohrlehre_Loch', STIFT_U, q, STIFT_BOHRUNG, -1, 4, WEG, lehre)
    lehre.isLightBulbOn = False
    return lehre


def referenz_bauen(b):
    platte = b.quader('REF_Platte', 0, PLATTE_L, -PLATTE_B / 2, PLATTE_B / 2, -PLATTE_D, 0)
    napf = b.zylinder('REF_Napf', NAPF_U, 0, NAPF_D, 0, 30)
    b.zylinder('REF_Napf_innen', NAPF_U, 0, NAPF_D - 4, 2, 31, WEG, napf)
    return [platte, napf]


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

        for i, (w, r) in enumerate(KEILE):
            keil_bauen(b, Keil(w, r), i * KEIL_ABSTAND)
        referenz_bauen(b)
        bohrlehre_bauen(b)
        kleinteile_bauen(b, -FLAECHE - 160, len(KEILE) * KEIL_ABSTAND)

        for i in range(root.bRepBodies.count):
            k = root.bRepBodies.item(i)
            for praefix, mat in MATERIAL_PRAEFIX:
                if k.name.startswith(praefix):
                    material_zuweisen(app, design, k, mat)
                    break
        app.activeViewport.fit()

        hinweise = zeilen + [
            '',
            'Drucken: Keile auf der LINKEN Seitenfläche liegend (Kanal oben), PETG, 15 % Infill, ohne Stützen.',
            'Deckel flach mit den Stiften nach oben, Passstifte mit dem Kopf nach unten.',
            'Annahmen, vor dem Druck prüfen: Eckradius der Spule {:.1f} mm, Zuleitung {:.0f} mm von der '
            'katzenseitigen Spulenkante (laser.py), Modul-Innenhöhe {:.0f} mm.'.format(
                SPULE_ECKRADIUS, ZULEITUNG_AB_KATZE, MOD_H),
            'Spule in der Nut probehalber erst an der Passprobe aus laser.py prüfen.',
            'REF_Platte und REF_Napf nur zur Ansicht, nicht drucken. Bohrlehre ausgeblendet.',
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
