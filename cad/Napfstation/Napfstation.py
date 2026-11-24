# Napfstation.py – gedruckter Teststand am Napf mit VL53L0X (docs/12)
#
# Vorgabe 23.11.2026: Die ganze Station wird gedruckt, keine Spanplatte. Rechteckige
# Antenne 100 x 100 mm (97er des ZC-134), runde Napfablage Ø 80 mm als kleine Mulde,
# dazu ein Entfernungssensor VL53L0X. Erste Fassung: Antenne flach, nicht geneigt.
#
# Erzeugt ein neues Dokument (Bauteil, mehrere Körper):
#   - Sockel_flach: flache Platte, oben die Napfmulde, unten eine Nut für die Antenne
#     (von unten eingelegt, oben bleibt die Fläche glatt) und ein Kanal für die Zuleitung.
#     Die Antenne liegt nicht mittig unter dem Napf, sondern ANTENNE_VERSATZ zur Katze
#     hin versetzt (sim/teststation.py, Teil 3: dort liest sie besser).
#   - Elektronikbox hinter dem Napf: Lesemodul, ESP32, 9-V-Akku, NP-F750. In der
#     Vorderwand ein Schacht für den VL53L0X, der über den Napf zur Katze schaut.
#     Zwei Laschen am Boden greifen unter den Sockel (Zapfen in Taschen), so steht die
#     Box immer gleich zum Napf. Ein späterer geneigter Sockel bekommt dieselben Taschen.
#   - Elektronikbox_Deckel, Sensor_Distanz_10 und _20 (heben den Sensor im Schacht)
#   - REF_Antenne, REF_Napf, REF_VL53L0X und Platzhalter der Elektronik: nur Ansicht
#
# Koordinaten (mm): x ab der Vorderkante des Sockels (Seite der Katze) nach hinten,
# y nach links aus Sicht der Katze (rechtshändig wie Fusion, Mitte y = 0), z nach oben,
# Boden z = 0.
#
# Außerhalb von Fusion gestartet (python3 cad/Napfstation/Napfstation.py) rechnet das
# Skript nur die Maße und prüft Abstände und Bauraum, ohne Geometrie.
#
# Daneben gehört die gleichnamige .manifest-Datei.

import math
import sys
import traceback

try:
    import adsk.core
    import adsk.fusion
except ImportError:            # außerhalb von Fusion: nur Maßprüfung
    adsk = None

SKRIPT_NAME = 'Napfstation'    # = Dateiname des Skripts
REVISION = 2                   # bei jeder Änderung hochzählen
# r1: Erste Fassung (Vorgabe 23.11.2026): Antenne flach in einer Nut unter dem Sockel,
#     Napfmulde Ø 80, Box hinter dem Napf mit Schacht für den VL53L0X.
# r2: Sockellänge richtet sich auch nach Antenne, Sammelkanal und Taschen. Mit kleinem
#     ANTENNE_VERSATZ (0 = mittig unter dem Napf) war der Sockel sonst zu kurz. Prüfung
#     auch zwischen Sammelkanal und Taschen. Beim Standard (40 mm) ändert sich nichts.

BAURAUM_MM = 256.0             # Bambu Lab A1

# --- Antenne (97er des ZC-134, Maße vom 20.11.2026) ----------------------------
SPULE_AUSSEN = 100.0
SPULE_INNEN = 97.0
SPULE_DICKE = 1.8              # hohe Drahtspule, liegt flach
SPULE_ECKRADIUS = 5.0          # außen, gemessen
NUT_SPIEL = 0.2                # je Seite
NUT_LUFT = 0.3                 # über der Spule

# --- Napf ---------------------------------------------------------------------
MULDE_D = 80.0                 # Vorgabe: runde Napfablage Ø 80
MULDE_T = 3.0                  # "kleine Vertiefung"
ANTENNE_VERSATZ = 40.0         # Antennenmitte so weit vor der Napfmitte (zur Katze)
NAPF_H = 40.0                  # Annahme, nur für Ansicht und Sensorhöhe

# --- Sockel -------------------------------------------------------------------
SOCKEL_B = 130.0
SOCKEL_H = 7.0
RAND_VORN = 10.0               # Vorderkante bis Antennennut
RAND_HINTEN = 10.0             # Napfmulde bis Hinterkante
TASCHE_STEG = 2.0              # Steg zwischen Sammelkanal und Taschen der Laschen
ECKE_R = 6.0                   # senkrechte Ecken
KANTE_R = 1.5                  # Oberkanten (Katze)
SAMMEL_B = 4.0                 # Kanal hinter der Nut, nimmt die Zuleitung an jeder Stelle auf
KANAL_B, KANAL_T = 6.0, 2.5    # Kanal für die Zuleitung zur Box
KANAL_Y = -25.0

# --- Spiele (druckgerecht.md) -------------------------------------------------
SPIEL_LOCKER = 0.4

# --- Elektronikbox ------------------------------------------------------------
BOX_LUFT = 0.3                 # Sockel bis Box
BOX_WAND = 2.4
BOX_BODEN = 2.0
BOX_INNEN_X = 86.0             # Tiefe innen; Breite = Sockelbreite
BOX_H = 78.0
BOX_ECKE_R = 3.0
LASCHE_L, LASCHE_B, LASCHE_D = 15.0, 20.0, 3.0   # greift so weit unter den Sockel
LASCHE_Y = 45.0
ZAPFEN_D = 5.0
DECKEL_D = 2.0
KRAGEN_H, KRAGEN_B = 3.0, 1.6

# --- VL53L0X ------------------------------------------------------------------
# Annahme, ungeprüft: Breakout 18 x 13 mm (z. B. GY-VL53L0XV2 oder AZ-Delivery), 6-polige
# Stiftleiste an einer 18-mm-Kante, Stifte nach hinten. Vor dem Druck nachmessen.
SENSOR_PLATINE = (18.0, 13.0, 1.6)   # Breite (waagerecht), Höhe, Dicke
SENSOR_STIFTLEISTE = 6 * 2.54 + 0.3  # Breite der Stiftleiste bzw. der Dupont-Stecker
SENSOR_GRIFF = 1.0             # so weit greifen Vorderwand und Schienen über die Platinenkante
SENSOR_SPIEL = 0.25            # je Seite zwischen Platine und Schacht
SENSOR_SCHLITZ_SPIEL = 0.4     # zur Dicke
SENSOR_SCHIENE = 1.6           # Schiene hinter der Platine
SENSOR_WANGE = 2.0             # seitliche Wand des Schachts
SENSOR_MITTE_MIN = 35.0        # Sensormitte über dem Boden ohne Distanzstück
DISTANZEN = (10.0, 20.0)       # Distanzstücke, einzeln oder zusammen

# --- Platzhalter der Elektronik (Schätzungen, vor dem Druck mit den Teilen vergleichen)
# Name, (x ab Innenseite der Vorderwand, y, z ab Boxboden), Größe (x, y, z)
ELEKTRONIK = [
    ('REF_Lesemodul', (8.0, 15.0), (33.0, 33.0, 16.0)),      # ZC-134, 33 x 33 (Nutzerangabe)
    ('REF_ESP32', (8.0, -61.0), (31.4, 58.4, 15.0)),         # ideaspark 58,4 x 31,4 (Nutzerangabe)
    ('REF_NPF750', (45.0, -61.0), (39.0, 71.0, 39.0)),       # dahinter ca. 22 mm frei für USB
    ('REF_9V_Akku', (45.0, 34.0), (17.5, 26.5, 48.5)),       # stehend
]
USB_FREI = 22.0                # hinter dem NP-F750 (in +y) für den USB-Stecker

MATERIAL_PRAEFIX = [('Sockel', 'PETG'), ('Elektronikbox', 'PETG'), ('Sensor_Distanz', 'PETG'),
                    ('REF_Antenne', 'Copper'), ('REF_Napf', 'Ceramic'), ('REF_', 'ABS Plastic')]


# =============================================================================
# Maße (ohne Fusion)
# =============================================================================

def masse():
    nut_a = SPULE_AUSSEN + 2 * NUT_SPIEL
    nut_i = SPULE_INNEN - 2 * NUT_SPIEL
    nut_t = SPULE_DICKE + NUT_LUFT
    xa = RAND_VORN + nut_a / 2                     # Antennenmitte
    xb = xa + ANTENNE_VERSATZ                      # Napfmitte
    sammel_ende = xa + nut_a / 2 + SAMMEL_B
    # Sockel reicht hinter die Napfmulde und hinter Sammelkanal und Taschen der Laschen
    L = max(xb + MULDE_D / 2 + RAND_HINTEN,
            sammel_ende + TASCHE_STEG + LASCHE_L + SPIEL_LOCKER - BOX_LUFT)
    m = dict(nut_a=nut_a, nut_i=nut_i, nut_t=nut_t, nut_r_a=SPULE_ECKRADIUS + NUT_SPIEL,
             nut_r_i=max(0.5, SPULE_ECKRADIUS - (SPULE_AUSSEN - SPULE_INNEN) / 2 - NUT_SPIEL),
             xa=xa, xb=xb, L=L, mulde_boden=SOCKEL_H - MULDE_T)
    # Antenne liegt oben in der Nut an
    m['antenne_z'] = (nut_t - SPULE_DICKE, nut_t)
    m['antenne_mitte_z'] = nut_t - SPULE_DICKE / 2
    m['sammel_x'] = (xa + nut_a / 2 - 1.0, sammel_ende)
    m['kanal_x'] = (m['sammel_x'][0], L + 1)
    # Box
    x0 = L + BOX_LUFT
    m['box_x'] = (x0, x0 + 2 * BOX_WAND + BOX_INNEN_X)
    m['xf'] = x0 + BOX_WAND                        # Innenseite der Vorderwand
    m['innen_y'] = SOCKEL_B / 2 - BOX_WAND
    # Laschen, Taschen, Zapfen
    m['zapfen_x'] = x0 - LASCHE_L / 2
    m['tasche_x'] = (x0 - LASCHE_L - SPIEL_LOCKER, L + 1)
    m['tasche_d'] = LASCHE_D + 0.2
    # Sensor
    w, h, d = SENSOR_PLATINE
    m['schlitz_x'] = (m['xf'], m['xf'] + d + SENSOR_SCHLITZ_SPIEL)
    m['schiene_x'] = (m['schlitz_x'][1], m['schlitz_x'][1] + SENSOR_SCHIENE)
    m['schlitz_y'] = w / 2 + SENSOR_SPIEL
    m['wange_y'] = m['schlitz_y'] + SENSOR_WANGE
    m['fenster_y'] = w / 2 - SENSOR_GRIFF
    m['z_stop'] = SENSOR_MITTE_MIN - h / 2
    m['kanal_oben'] = BOX_H - KRAGEN_H - 0.5       # Schacht endet unter dem Kragen des Deckels
    m['sensor_mitten'] = sorted({SENSOR_MITTE_MIN + s for s in
                                 [0.0] + list(DISTANZEN) + [sum(DISTANZEN)]})
    m['sensor_abstand'] = m['schlitz_x'][0] - xb   # Sensor bis Napfmitte, waagerecht
    m['napf_rand'] = m['mulde_boden'] + NAPF_H
    m['durchlass_y'] = (KANAL_Y - 5.0, KANAL_Y + 5.0)
    return m


def _rechteck_abstand(a, b):
    """Abstand zweier achsparalleler Rechtecke ((x0, x1), (y0, y1)), 0 bei Überlappung."""
    dx = max(0.0, max(a[0][0], b[0][0]) - min(a[0][1], b[0][1]))
    dy = max(0.0, max(a[1][0], b[1][0]) - min(a[1][1], b[1][1]))
    return math.hypot(dx, dy)


def _kreis_rechteck_abstand(cx, cy, r, rect):
    (x0, x1), (y0, y1) = rect
    dx = max(x0 - cx, 0.0, cx - x1)
    dy = max(y0 - cy, 0.0, cy - y1)
    return math.hypot(dx, dy) - r


def elektronik_quader(m):
    """Platzhalter der Elektronik als ((x0, x1), (y0, y1), (z0, z1)) im Modell."""
    aus = []
    for name, (dx, y), (sx, sy, sz) in ELEKTRONIK:
        aus.append((name, (m['xf'] + dx, m['xf'] + dx + sx), (y, y + sy), (BOX_BODEN, BOX_BODEN + sz)))
    return aus


def pruefen():
    """Abstände und Bauraum ohne Fusion. Gibt (zeilen, fehler) zurück."""
    m = masse()
    zeilen, fehler = [], []
    w, h, d = SENSOR_PLATINE
    L, xa, xb = m['L'], m['xa'], m['xb']
    zeilen.append('Sockel {:.0f} x {:.0f} x {:.0f} mm, Napfmulde Ø {:.0f} mm, {:.0f} mm tief, Mitte {:.0f} mm '
                  'hinter der Vorderkante'.format(L, SOCKEL_B, SOCKEL_H, MULDE_D, MULDE_T, xb))
    zeilen.append('Antenne flach, Mitte {:.0f} mm hinter der Vorderkante = {:.0f} mm vor der Napfmitte, '
                  '{:.1f} mm unter dem Napfboden'.format(xa, ANTENNE_VERSATZ, m['mulde_boden'] - m['antenne_mitte_z']))
    # Antennennut im Sockel
    nut = ((xa - m['nut_a'] / 2, xa + m['nut_a'] / 2), (-m['nut_a'] / 2, m['nut_a'] / 2))
    rand = min(nut[0][0], L - nut[0][1], SOCKEL_B / 2 - m['nut_a'] / 2)
    if rand < 5:
        fehler.append('Antennennut nur {:.1f} mm vom Rand'.format(rand))
    unter_mulde = m['mulde_boden'] - m['nut_t']
    if unter_mulde < 1.5:
        fehler.append('Über der Antenne unter der Mulde nur {:.1f} mm'.format(unter_mulde))
    zeilen.append('Über der Antenne {:.1f} mm Material, unter der Mulde {:.1f} mm'.format(
        SOCKEL_H - m['nut_t'], unter_mulde))
    if m['mulde_boden'] - KANAL_T < 1.2:
        fehler.append('Kanal der Zuleitung zu dicht unter der Mulde')
    # Mulde im Sockel
    if min(xb - MULDE_D / 2, L - xb - MULDE_D / 2, SOCKEL_B / 2 - MULDE_D / 2) < 6:
        fehler.append('Napfmulde zu dicht am Rand')
    # Taschen für die Laschen: nicht unter der Mulde, nicht an Nut oder Kanal
    for vz in (1, -1):
        tasche = (m['tasche_x'], tuple(sorted((vz * LASCHE_Y - LASCHE_B / 2 - 0.2, vz * LASCHE_Y + LASCHE_B / 2 + 0.2))))
        if _kreis_rechteck_abstand(xb, 0, MULDE_D / 2, tasche) < 2:
            fehler.append('Tasche für die Lasche liegt unter der Napfmulde')
        if _rechteck_abstand(tasche, nut) < 2:
            fehler.append('Tasche für die Lasche schneidet die Antennennut')
        if _rechteck_abstand(tasche, (m['sammel_x'], nut[1])) < TASCHE_STEG - 1e-6:
            fehler.append('Tasche für die Lasche zu dicht am Sammelkanal')
        if _rechteck_abstand(tasche, (m['kanal_x'], (KANAL_Y - KANAL_B / 2, KANAL_Y + KANAL_B / 2))) < 2:
            fehler.append('Tasche für die Lasche schneidet den Kanal')
        if tasche[1][1] > SOCKEL_B / 2 - 3 or tasche[1][0] < -SOCKEL_B / 2 + 3:
            fehler.append('Tasche zu dicht an der Seitenkante')
    if m['tasche_d'] > SOCKEL_H - 2.5:
        fehler.append('Tasche zu tief für den Sockel')
    # Box und Sensor
    zeilen.append('Elektronikbox {:.0f} x {:.0f} x {:.0f} mm hinter dem Napf, innen {:.0f} x {:.0f} x {:.0f} mm'.format(
        m['box_x'][1] - m['box_x'][0], SOCKEL_B, BOX_H, BOX_INNEN_X, 2 * m['innen_y'], BOX_H - BOX_BODEN))
    if w - 2 * SENSOR_GRIFF < SENSOR_STIFTLEISTE:
        fehler.append('Stiftleiste des VL53L0X passt nicht zwischen die Schienen '
                      '({:.1f} < {:.1f} mm)'.format(w - 2 * SENSOR_GRIFF, SENSOR_STIFTLEISTE))
    hoechste_oberkante = m['z_stop'] + sum(DISTANZEN) + h
    if hoechste_oberkante > m['kanal_oben'] - 1:
        fehler.append('Mit beiden Distanzstücken steht der VL53L0X über dem Schacht')
    if m['z_stop'] < BOX_BODEN + 3:
        fehler.append('Sensor zu tief für den Schacht')
    zeilen.append('VL53L0X schaut waagerecht über den Napf zur Katze, {:.0f} mm hinter der Napfmitte. '
                  'Sensormitte {} mm über dem Boden (ohne, mit 10, 20, 10 + 20 mm Distanz)'.format(
                      m['sensor_abstand'], ' / '.join('{:.0f}'.format(z) for z in m['sensor_mitten'])))
    frei = [z for z in m['sensor_mitten'] if z - h / 2 > m['napf_rand'] + 3]
    zeilen.append('Napfrand bei {:.0f} mm (Napf {:.0f} mm hoch angenommen): Sensor frei über dem Rand ab '
                  '{} mm'.format(m['napf_rand'], NAPF_H, '{:.0f}'.format(frei[0]) if frei else '–'))
    if not frei:
        fehler.append('Keine Sensorhöhe über dem Napfrand')
    # Schacht gegen Durchlass der Zuleitung
    if not (m['durchlass_y'][1] < -m['wange_y'] - 2 or m['durchlass_y'][0] > m['wange_y'] + 2):
        fehler.append('Durchlass der Zuleitung trifft den Sensorschacht')
    # Elektronik in der Box
    innen = ((m['xf'], m['box_x'][1] - BOX_WAND), (-m['innen_y'], m['innen_y']))
    schacht = ((m['xf'], m['schiene_x'][1]), (-m['wange_y'], m['wange_y']))
    durchlass = ((m['xf'], m['xf'] + 6), m['durchlass_y'])
    quader = elektronik_quader(m)
    for i, (name, qx, qy, qz) in enumerate(quader):
        if qx[0] < innen[0][0] or qx[1] > innen[0][1] or qy[0] < innen[1][0] or qy[1] > innen[1][1]:
            fehler.append('{} passt nicht in die Box'.format(name))
        if qz[1] > m['kanal_oben']:
            fehler.append('{} ist höher als die Box'.format(name))
        for ding, r in (('den Sensorschacht', schacht), ('den Durchlass der Zuleitung', durchlass)):
            if _rechteck_abstand((qx, qy), r) < 1:
                fehler.append('{} stößt an {}'.format(name, ding))
        for name2, qx2, qy2, _ in quader[i + 1:]:
            if _rechteck_abstand((qx, qy), (qx2, qy2)) < 1:
                fehler.append('{} und {} überschneiden sich'.format(name, name2))
    npf = [q for q in quader if q[0] == 'REF_NPF750'][0]
    neun = [q for q in quader if q[0] == 'REF_9V_Akku'][0]
    if neun[2][0] - npf[2][1] < USB_FREI - 0.01:
        fehler.append('Hinter dem NP-F750 kein Platz für den USB-Stecker')
    # Bauraum
    teile = {
        'Sockel_flach': (L, SOCKEL_B, SOCKEL_H),
        'Elektronikbox': (m['box_x'][1] - m['box_x'][0] + LASCHE_L, SOCKEL_B, BOX_H),
    }
    for name, g in teile.items():
        if max(g[0], g[1]) > BAURAUM_MM - 6:
            fehler.append('{} passt nicht auf den A1'.format(name))
    gesamt = m['box_x'][1]
    zeilen.append('Gesamt {:.0f} x {:.0f} mm, Box {:.0f} mm hoch'.format(gesamt, SOCKEL_B, BOX_H))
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


def _senkrecht(kante, tol=0.005):
    """True für Kanten parallel zu z (beide Endpunkte mit gleichem x und y)."""
    a, b = kante.startVertex.geometry, kante.endVertex.geometry
    return abs(a.x - b.x) < tol and abs(a.y - b.y) < tol and abs(a.z - b.z) > tol


def _kante_bei(kante, z=None, x=None, y=None, tol=0.05):
    """True, wenn beide Endpunkte der Kante auf den angegebenen Koordinaten (mm) liegen."""
    for p in (kante.startVertex.geometry, kante.endVertex.geometry):
        for soll, ist in ((z, p.z), (x, p.x), (y, p.y)):
            if soll is not None and abs(ist * 10 - soll) > tol:
                return False
    return True


def kleinstes_profil(sk):
    return min((sk.profiles.item(i) for i in range(sk.profiles.count)),
               key=lambda p: p.areaProperties().area)


class Bauer:
    def __init__(self, design, root):
        self.design, self.root = design, root
        self.feats = root.features
        self.warnungen = []

    def skizze(self, name):
        sk = self.root.sketches.add(self.root.xYConstructionPlane)
        sk.name = name
        return sk

    def quader(self, name, x0, x1, y0, y1, z0, z1, op=None, koerper=None):
        """Achsparalleler Quader (mm). op None = neuer Körper."""
        sk = self.skizze(name)
        sk.sketchCurves.sketchLines.addTwoPointRectangle(pt(x0, y0, 0), pt(x1, y1, 0))
        return self._hoch(sk, name, z0, z1, op, koerper)

    def zylinder(self, name, cx, cy, d, z0, z1, op=None, koerper=None):
        sk = self.skizze(name)
        sk.sketchCurves.sketchCircles.addByCenterRadius(pt(cx, cy, 0), d / 20.0)
        return self._hoch(sk, name, z0, z1, op, koerper)

    def rundquader(self, name, x0, x1, y0, y1, z0, z1, r):
        """Quader mit gerundeten senkrechten Kanten, neuer Körper."""
        k = self.quader(name, x0, x1, y0, y1, z0, z1)
        self.kanten_runden(k, _senkrecht, r, name)
        return k

    def ring(self, name, cx, cy, aussen, innen, r_aussen, r_innen, z0, z1):
        """Quadratischer Rahmen mit gerundeten Ecken (Form der Antenne), neuer Körper."""
        a = self.rundquader(name, cx - aussen / 2, cx + aussen / 2, cy - aussen / 2, cy + aussen / 2, z0, z1, r_aussen)
        i = self.rundquader(name + '_innen', cx - innen / 2, cx + innen / 2, cy - innen / 2, cy + innen / 2,
                            z0 - 1, z1 + 1, r_innen)
        self.abziehen(a, i)
        return a

    def abziehen(self, ziel, werkzeug):
        wz = adsk.core.ObjectCollection.create()
        wz.add(werkzeug)
        ci = self.feats.combineFeatures.createInput(ziel, wz)
        ci.operation = WEG
        ci.isKeepToolBodies = False
        self.feats.combineFeatures.add(ci)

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


def sockel_bauen(b, m):
    L, xa, xb = m['L'], m['xa'], m['xb']
    s = b.rundquader('Sockel_flach', 0, L, -SOCKEL_B / 2, SOCKEL_B / 2, 0, SOCKEL_H, ECKE_R)
    # Napfmulde oben
    b.zylinder('Sockel_Mulde', xb, 0, MULDE_D, m['mulde_boden'], SOCKEL_H + 1, WEG, s)
    # Antennennut unten (Form der Spule mit Spiel), Antenne wird von unten eingelegt
    nut = b.ring('Sockel_Nut', xa, 0, m['nut_a'], m['nut_i'], m['nut_r_a'], m['nut_r_i'], -1, m['nut_t'])
    b.abziehen(s, nut)
    # Zuleitung: Sammelkanal hinter der Nut über die ganze Seite, Kanal zur Hinterkante
    b.quader('Sockel_Sammelkanal', m['sammel_x'][0], m['sammel_x'][1], -m['nut_a'] / 2, m['nut_a'] / 2,
             -1, m['nut_t'], WEG, s)
    b.quader('Sockel_Kanal', m['kanal_x'][0], m['kanal_x'][1], KANAL_Y - KANAL_B / 2, KANAL_Y + KANAL_B / 2,
             -1, KANAL_T, WEG, s)
    # Taschen für die Laschen der Box, darin je ein Zapfen
    for vz in (1, -1):
        b.quader('Sockel_Tasche', m['tasche_x'][0], m['tasche_x'][1], vz * LASCHE_Y - LASCHE_B / 2 - 0.2,
                 vz * LASCHE_Y + LASCHE_B / 2 + 0.2, -1, m['tasche_d'], WEG, s)
        b.zylinder('Sockel_Zapfen', m['zapfen_x'], vz * LASCHE_Y, ZAPFEN_D, 0, m['tasche_d'] + 0.01, DAZU, s)
    # Oberkanten und Rand der Mulde runden (Katze)
    b.kanten_runden(s, lambda k: _kante_bei(k, z=SOCKEL_H), KANTE_R, 'Sockel oben')
    return s


def box_bauen(b, m):
    x0, x1 = m['box_x']
    yi = m['innen_y']
    w, h, d = SENSOR_PLATINE
    box = b.rundquader('Elektronikbox', x0, x1, -SOCKEL_B / 2, SOCKEL_B / 2, 0, BOX_H, BOX_ECKE_R)
    b.quader('Elektronikbox_Innen', m['xf'], x1 - BOX_WAND, -yi, yi, BOX_BODEN, BOX_H + 1, WEG, box)
    # Schacht für den VL53L0X innen an der Vorderwand: Wangen, Schienen hinter der Platine,
    # unten ein Anschlag. Die Platine wird von oben eingeschoben, Stifte nach hinten.
    sx0, sx1 = m['schlitz_x']
    for vz in (1, -1):
        y_a, y_b = sorted((vz * m['schlitz_y'], vz * m['wange_y']))
        b.quader('Elektronikbox_Schacht_Wange', sx0 - 0.01, m['schiene_x'][1], y_a, y_b,
                 BOX_BODEN - 0.01, m['kanal_oben'], DAZU, box)
        y_a, y_b = sorted((vz * m['fenster_y'], vz * (m['schlitz_y'] + 0.01)))
        b.quader('Elektronikbox_Schacht_Schiene', m['schiene_x'][0], m['schiene_x'][1], y_a, y_b,
                 BOX_BODEN - 0.01, m['kanal_oben'], DAZU, box)
    b.quader('Elektronikbox_Schacht_Anschlag', sx0 - 0.01, m['schiene_x'][1], -m['wange_y'], m['wange_y'],
             BOX_BODEN - 0.01, m['z_stop'], DAZU, box)
    # Fenster in der Vorderwand, über alle Höhen des Sensors
    b.quader('Elektronikbox_Fenster', x0 - 1, sx0 + 0.01, -m['fenster_y'], m['fenster_y'],
             m['z_stop'] + SENSOR_GRIFF, m['kanal_oben'], WEG, box)
    # Durchlass der Antennenzuleitung unten in Vorderwand und Boden
    b.quader('Elektronikbox_Durchlass', x0 - 1, m['xf'] + 6, m['durchlass_y'][0], m['durchlass_y'][1],
             -1, 10, WEG, box)
    # Laschen unter den Sockel, mit Loch für den Zapfen
    for vz in (1, -1):
        b.quader('Elektronikbox_Lasche', x0 - LASCHE_L, x0 + 0.5, vz * LASCHE_Y - LASCHE_B / 2,
                 vz * LASCHE_Y + LASCHE_B / 2, 0, LASCHE_D, DAZU, box)
        b.zylinder('Elektronikbox_Laschenloch', m['zapfen_x'], vz * LASCHE_Y, ZAPFEN_D + SPIEL_LOCKER,
                   -1, LASCHE_D + 1, WEG, box)

    # Deckel neben der Box: Platte mit Kragen, der innen in die Box greift
    dy = SOCKEL_B + 20
    deckel = b.rundquader('Elektronikbox_Deckel', x0, x1, dy - SOCKEL_B / 2, dy + SOCKEL_B / 2, 0, DECKEL_D,
                          BOX_ECKE_R)
    k = SPIEL_LOCKER / 2
    xa0, xa1 = m['xf'] + k, x1 - BOX_WAND - k
    ya0, ya1 = dy - yi + k, dy + yi - k
    b.quader('Elektronikbox_Kragen', xa0, xa1, ya0, ya1, DECKEL_D - 0.01, DECKEL_D + KRAGEN_H, DAZU, deckel)
    b.quader('Elektronikbox_Kragen_innen', xa0 + KRAGEN_B, xa1 - KRAGEN_B, ya0 + KRAGEN_B, ya1 - KRAGEN_B,
             DECKEL_D, DECKEL_D + KRAGEN_H + 1, WEG, deckel)

    # Distanzstücke: so breit und dick wie die Platine, flach neben der Box
    xd = x0
    for hd in DISTANZEN:
        b.quader('Sensor_Distanz_{:.0f}'.format(hd), xd, xd + w - 0.3, -SOCKEL_B / 2 - 20 - hd,
                 -SOCKEL_B / 2 - 20, 0, d - 0.1)
        xd += w + 10
    return box, deckel


def referenz_bauen(b, m):
    nut_t = m['nut_t']
    b.ring('REF_Antenne', m['xa'], 0, SPULE_AUSSEN, SPULE_INNEN, SPULE_ECKRADIUS,
           max(0.5, SPULE_ECKRADIUS - (SPULE_AUSSEN - SPULE_INNEN) / 2), nut_t - SPULE_DICKE, nut_t)
    z0 = m['mulde_boden']
    napf = b.zylinder('REF_Napf', m['xb'], 0, MULDE_D - 1, z0, z0 + NAPF_H)
    b.zylinder('REF_Napf_innen', m['xb'], 0, MULDE_D - 7, z0 + 3, z0 + NAPF_H + 1, WEG, napf)
    w, h, d = SENSOR_PLATINE
    sx0 = m['schlitz_x'][0] + SENSOR_SCHLITZ_SPIEL / 2
    b.quader('REF_VL53L0X', sx0, sx0 + d, -w / 2, w / 2, m['z_stop'], m['z_stop'] + h)
    for name, qx, qy, qz in elektronik_quader(m):
        b.quader(name, qx[0], qx[1], qy[0], qy[1], qz[0], qz[1])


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

        sockel_bauen(b, m)
        box_bauen(b, m)
        referenz_bauen(b, m)

        for i in range(root.bRepBodies.count):
            k = root.bRepBodies.item(i)
            for praefix, mat in MATERIAL_PRAEFIX:
                if k.name.startswith(praefix):
                    material_zuweisen(app, design, k, mat)
                    break
        for name in ('Sockel_flach', 'Elektronikbox'):
            try:
                root.bRepBodies.itemByName(name).opacity = 0.4      # Antenne und Inhalt sichtbar
            except:
                pass
        app.activeViewport.fit()

        w, h, d = SENSOR_PLATINE
        hinweise = zeilen + [
            '',
            'Drucken (PETG, ohne Stützen): Sockel und Box wie modelliert (Unterseite aufs Bett), Deckel mit '
            'dem Kragen nach oben, Distanzstücke flach.',
            'Antenne: von unten in die Nut legen, Zuleitung hinten in den Sammelkanal und durch den Kanal zur '
            'Box. Mit 3–4 Streifen Klebeband über der Nut sichern.',
            'Box hinter den Sockel stellen, Sockel auf die Laschen absenken: Die Zapfen greifen in die Löcher.',
            'VL53L0X ({:.0f} x {:.0f} mm angenommen, nachmessen): Stiftleiste oben, Stifte nach hinten, '
            'Sensor zur Katze, von oben in den Schacht schieben. Höher mit den Distanzstücken darunter.'.format(w, h),
            'Annahmen, vor dem Druck prüfen: Elektronik in der Box (REF_-Quader), Napf {:.0f} mm hoch, '
            'Napffuß höchstens Ø {:.0f} mm.'.format(NAPF_H, MULDE_D - 0.5),
            'REF_-Körper nicht drucken.',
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
