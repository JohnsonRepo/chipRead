# Teststation.py – Druckteile der Teststation am Napf (docs/11)
#
# Aufbau (Vorgabe 20.11.2026, Fusion-Skizze des Entwicklers): Die Abdeckung steckt
# mit ihren Wänden in einer gelaserten Rechtecknut der Spanplatte. Oben ist sie glatt
# und hat einen Rand für eine Silikonmatte, darauf steht der Napf. Innen hat sie zwei
# parallele Schrägen (45°), dazwischen sitzt die Spule (97er-Antenne des ZC-134, hohle
# Drahtspule 100 x 100 x 1,8 mm) über ihre ganze Länge. Die untere Spulenkante steckt
# in einer gelaserten Grube der Platte (20 mm tief: Schacht für die untere Wicklung,
# Treppen unter den Seiten), die obere stößt fast an die Decke: Die Spule ist eingeklemmt.
# An der rechten Seite hängt die Elektronikbox (Spax in die Plattenkante).
#
# Erzeugt ein neues Dokument (Bauteil, mehrere Körper):
#   - Abdeckung_vorn:   Spule steigt zur Katze an (hohe Kante vorn), Grube 1
#   - Abdeckung_hinten: Spule steigt nach hinten an (hohe Kante hinten), Grube 2,
#                       im Modell neben die Platte gerückt
#   - Elektronikbox und Elektronikbox_Deckel: Lesemodul, ESP32, 9-V-Akku, NP-F750
#   - REF_Platte (mit Nut und Gruben), REF_Spule, REF_Napf: nur zur Ansicht
#
# Koordinaten (mm): x ab der Vorderkante der Platte (Seite der Katze) zum Napf,
# y nach rechts aus Sicht der Katze (Plattenmitte y = 0), z nach oben,
# Plattenoberseite z = 0, Boden z = -PLATTE_D.
#
# Lage der Spule, Gruben und Nut kommen aus laser.py im selben Ordner (lage()),
# damit Platte und Druckteile zusammenpassen. Außerhalb von Fusion gestartet
# (python3 cad/Teststation/Teststation.py) rechnet das Skript nur die Maße und
# prüft Abstände und Bauraum, ohne Geometrie.
#
# Daneben gehört die gleichnamige .manifest-Datei.

import importlib.util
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
REVISION = 9                   # bei jeder Änderung hochzählen
# r1: Keile ±30/±45° vor der Platte (verworfen 20.11.2026).
# r2: Haube mit Schürze und drehbarem Einsatz, gerade Schlitze (verworfen 20.11.2026).
# r3: Nach der Fusion-Skizze des Entwicklers: Abdeckung steckt in einer Rechtecknut,
#     Schrägschlitz für die Spule in der Abdeckung, Treppe für die untere Spulenkante,
#     je Kipprichtung eine Abdeckung. Box ohne Flansch direkt an der Plattenkante.
# r4: laser.py bei jedem Lauf aus dem Skriptordner laden. Fusion behält Module
#     zwischen den Läufen, "import laser" lieferte eine alte Fassung ohne lage().
# r5: Maße nach dem Materialtest (laser.py): 0,8 mm je Durchgang, Treppe 3,2 mm
#     (4 Stufen), Rechtecknut 1,6 mm. Decke innen damit bei 69,1 mm.
# r6: Spule 20 mm tiefer in der Platte (Vorgabe 20.11.2026, 45° bleibt): Grube aus
#     Schacht, Ecken und Treppen unter den Seiten (laser.py). Abdeckung und Napf sinken
#     mit, Decke innen bei 52,3 mm. REF_Platte zeigt die neue Grube.
# r7: Passprobe 20.11.2026 (Schacht 4,5 mm breit, nur 10 mm tief): Schacht 2 mm,
#     40 Stufen zu 0,5 mm (laser.py). Eckradius 5 mm gemessen. Decke 0,5 mm über der
#     Spule. Mit GRUBE_TIEFE_GEMESSEN in laser.py folgen Spule, Abdeckung und Napf der
#     gemessenen Tiefe. Stufenprofil ohne doppelte Punkte (Fusion bricht sonst ab).
# r8: Fräsnut statt Schacht (Vorschlag des Entwicklers 20.11.2026, laser.py
#     GRUBE_FRAESEN): REF_Platte zeigt je Grube die gefräste Nut (6 mm, runde Enden) und
#     nur die Stufen, die der Laser daneben ausräumt.
# r9: Neuer Materialblock (27.11.2026, gleich in allen Skripten, cad/standardbloecke.py).
#     In Fusion fand der alte Block kein Material, alle Körper blieben Stahl (Napfstation
#     Rev. 20). Jetzt Suche mit englischen und deutschen Namen, Dichte auf den Tabellenwert
#     gestellt und am Körper nachgemessen, Probleme mit "!" oben im Validierungsbericht,
#     Material und Dichte je Körper. Geometrie unverändert, nichts neu drucken.

BAURAUM_MM = 256.0             # Bambu Lab A1


def _laser_laden():
    """laser.py aus dem Ordner dieses Skripts frisch laden. Nicht über import: Fusion
    hält den Python-Interpreter zwischen den Läufen am Leben, ein früher geladenes
    Modul namens laser (alte Fassung oder ein anderes Skript) bliebe sonst stehen."""
    pfad = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'laser.py')
    if not os.path.isfile(pfad):
        raise RuntimeError('laser.py fehlt neben Teststation.py ({}). Beide Dateien in denselben '
                           'Ordner legen.'.format(pfad))
    spec = importlib.util.spec_from_file_location('chipread_teststation_laser', pfad)
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    for name in ('lage', 'TREPPEN', 'TREPPE_V', 'RING_RAND', 'fraesnut', 'rest_u'):
        if not hasattr(modul, name):
            raise RuntimeError('{} hat kein {}: alte laser.py? Ordner aus dem Repo neu kopieren.'.format(pfad, name))
    return modul


L = _laser_laden()             # Maße und Lage der Spule, eine Quelle für Platte und Druck

PLATTE_L, PLATTE_B, PLATTE_D = L.PLATTE_L, L.PLATTE_B, L.PLATTE_D
YM = PLATTE_B / 2

# --- Spiele (druckgerecht.md) -------------------------------------------------
SPIEL_LOCKER = 0.4

# --- Abdeckung ----------------------------------------------------------------
WAND = 2.0                # Wand in der Rechtecknut (Nut 2,4 mm)
WAND_LUFT_UNTEN = 0.2     # Wand endet so weit über dem Grund der Nut
DECKE = 4.0               # glatte Oberseite, trägt Matte und Napf
RAND_H = 4.0              # Rand um die Silikonmatte
RAND_B = 2.4
DECKE_LUFT = 0.5          # obere Spulenkante bis zur Decke (die Spule hält Schlitz plus Schacht)
SCHLITZ_SPIEL = 0.15      # je Seite zwischen Spule und Schräge
SCHRAEGE_D = 2.4          # Dicke der beiden Schrägen
SCHLITZ_Y_SPIEL = 0.3     # Spule bis zur Wange
WANGE = 2.4               # Wangen schließen den Schlitz seitlich
FENSTER_RAND = 12.0       # rechte Wange nur unten und oben so hoch, dazwischen Fenster für die Zuleitung
KABEL_X = (20.0, 70.0)    # Durchlass für die Zuleitung, rechte Wand
KABEL_Z = 12.0
VERSATZ_HINTEN = 200.0    # Abdeckung_hinten im Modell so weit in +y daneben

# --- Elektronikbox ------------------------------------------------------------
# Innenmaße für NP-F750 (ca. 70 x 38 x 38), 9-V-Block (48,5 x 26,5 x 17,5),
# Lesemodul ZC-134 (33 x 33, ca. 16 hoch) und ESP32-Board (ca. 60 x 32 x 15).
# Alles Schätzungen, vor dem Druck mit den echten Teilen vergleichen.
BOX_INNEN = (150.0, 64.0, 45.0)   # x, y, z
BOX_WAND = 2.4
BOX_BODEN = 2.0
BOX_LUFT = 0.4            # Box bis zur Plattenkante
SPAX_X = (25.0, 77.5, 130.0)
SPAX_LOCH = 4.5           # Spax 4 x 30, Mitte der Plattendicke
DECKEL_D = 2.0
KRAGEN_H = 3.0

MATTE_D = 2.0             # nur für die Ansicht und die Napfhöhe (Annahme)
NAPF_D, NAPF_H = 130.0, 30.0

MATERIAL_PRAEFIX = [('Abdeckung', 'PETG'), ('Elektronikbox', 'PETG'),
                    ('REF_Platte', 'Spanplatte'), ('REF_Napf', 'Aluminum 6061'), ('REF_Spule', 'Copper')]


# =============================================================================
# Maße (ohne Fusion)
# =============================================================================

def masse():
    lv = L.lage('vorn')
    innen_h = lv['hoechster_punkt'] + DECKE_LUFT
    wand_aussen = L.RING_RAND + (L.RING_BREITE - WAND) / 2
    m = dict(
        innen_h=innen_h, decke_z=innen_h + DECKE, oben_z=innen_h + DECKE + RAND_H,
        wand_x=(wand_aussen, PLATTE_L - wand_aussen), wand_y=YM - wand_aussen,
        wand_z0=-(L.RING_TIEFE - WAND_LUFT_UNTEN),
        y_schlitz=L.SPULE_AUSSEN / 2 + SCHLITZ_Y_SPIEL,
        box_y0=YM + BOX_LUFT,
    )
    m['y_wange'] = m['y_schlitz'] + WANGE
    m['box_y1'] = m['box_y0'] + 2 * BOX_WAND + BOX_INNEN[1]
    m['box_z1'] = -PLATTE_D + BOX_BODEN + BOX_INNEN[2]
    m['spax_z'] = -PLATTE_D / 2
    m['napf_unten'] = m['decke_z'] + MATTE_D
    m['matte'] = (PLATTE_L - 2 * RAND_B, PLATTE_B - 2 * RAND_B)
    return m


def _clip(poly, achse, wert, behalte_groesser):
    """Sutherland-Hodgman: Polygon (Liste von (x, z)) an der Geraden achse = wert schneiden."""
    i_a = 0 if achse == 'x' else 1
    rein = (lambda p: p[i_a] >= wert - 1e-9) if behalte_groesser else (lambda p: p[i_a] <= wert + 1e-9)
    aus = []
    for i in range(len(poly)):
        a, b = poly[i - 1], poly[i]
        if rein(b):
            if not rein(a):
                t = (wert - a[i_a]) / (b[i_a] - a[i_a])
                aus.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
            aus.append(b)
        elif rein(a):
            t = (wert - a[i_a]) / (b[i_a] - a[i_a])
            aus.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
    return aus


def band(lage, d0, d1, z0=0.0, z1=None, m=None):
    """Streifen parallel zur Spulenebene, von d0 bis d1 entlang n (ab der Mittelebene der
    Spule), geschnitten auf z0..z1 und auf den Innenraum zwischen den Wänden."""
    m = m or masse()
    z1 = m['innen_h'] + 0.5 if z1 is None else z1
    s, n = lage['s'], lage['n']
    u0, zz = lage['u0'], lage['z0']
    p = lambda d, t: (u0 + d * n[0] + t * s[0], zz + d * n[1] + t * s[1])
    poly = [p(d0, -30), p(d1, -30), p(d1, 160), p(d0, 160)]
    poly = _clip(poly, 'z', z0, True)
    poly = _clip(poly, 'z', z1, False)
    poly = _clip(poly, 'x', m['wand_x'][0] + WAND - 0.5, True)
    poly = _clip(poly, 'x', m['wand_x'][1] - WAND + 0.5, False)
    return poly


def schraegen(lage, m=None):
    """(Schräge unten, Schräge oben, Schlitz) als Polygone in der xz-Ebene."""
    h = L.SPULE_DICKE / 2
    a = h + SCHLITZ_SPIEL
    return (band(lage, -a - SCHRAEGE_D, -a, m=m), band(lage, a, a + SCHRAEGE_D, m=m), band(lage, -a, a, m=m))


def _vereinfachen(punkte, eps=1e-4):
    """Geschlossenes Polygon ohne doppelte und ohne Punkte auf einer Geraden
    (Fusion lehnt Linien der Länge null ab)."""
    p = []
    for q in punkte:
        if not p or abs(q[0] - p[-1][0]) > eps or abs(q[1] - p[-1][1]) > eps:
            p.append(q)
    if len(p) > 1 and abs(p[0][0] - p[-1][0]) <= eps and abs(p[0][1] - p[-1][1]) <= eps:
        p.pop()
    geaendert = True
    while geaendert and len(p) > 3:
        geaendert = False
        for i in range(len(p)):
            a, b, c = p[i - 1], p[i], p[(i + 1) % len(p)]
            if abs((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])) <= eps:
                del p[i]
                geaendert = True
                break
    return p


def pruefen():
    """Abstände und Bauraum ohne Fusion. Gibt (zeilen, fehler) zurück."""
    m = masse()
    zeilen, fehler = [], []
    zeilen.append('Spule {:.0f}° geneigt, oberste Kante {:.1f} mm über der Platte, Decke innen bei {:.1f} mm, '
                  'Grube {:.1f} mm tief{}'.format(L.KIPPWINKEL, L.lage('vorn')['hoechster_punkt'], m['innen_h'],
                                                  L.lage('vorn')['tiefe'],
                                                  ' (gemessen)' if L.GRUBE_TIEFE_GEMESSEN else ''))
    zeilen.append('Napf steht {:.0f} mm über der Platte, {:.0f} mm über dem Boden (Matte {:.0f} mm angenommen)'.format(
        m['napf_unten'], m['napf_unten'] + PLATTE_D, MATTE_D))
    for ziffer, l in L.TREPPEN:
        unten, oben, schlitz = schraegen(l, m)
        if len(unten) < 3 or len(oben) < 3:
            fehler.append('Grube {}: Schräge leer'.format(ziffer))
            continue
        z_u = min(p[1] for p in unten)
        zeilen.append('Abdeckung für Grube {} (hohe Kante {}): Schlitz von z = {:.1f} bis {:.1f} mm, '
                      'Spulenmitte {:.0f} mm hinter der Vorderkante, {:.0f} mm hoch'.format(
                          ziffer, l['richtung'], min(p[1] for p in schlitz), max(p[1] for p in schlitz),
                          l['mitte_u'], l['mitte_z']))
        if z_u > 0.01:
            fehler.append('Grube {}: untere Schräge erreicht die Platte nicht'.format(ziffer))
        # Spule darf nicht in die Wände ragen
        h = L.SPULE_DICKE / 2
        xs = [l['u0'] + d * l['n'][0] + t * l['s'][0] for d in (-h, h) for t in (0, L.SPULE_AUSSEN)]
        if min(xs) < m['wand_x'][0] + WAND + 0.5 or max(xs) > m['wand_x'][1] - WAND - 0.5:
            fehler.append('Grube {}: Spule stößt an die Wand'.format(ziffer))
    if m['y_wange'] > m['wand_y'] - WAND - 1:
        fehler.append('Wangen stoßen an die Seitenwände')
    teile = {
        'Abdeckung': (PLATTE_L, PLATTE_B, m['oben_z'] - m['wand_z0']),
        'Elektronikbox': (PLATTE_L, m['box_y1'] - m['box_y0'], m['box_z1'] + PLATTE_D),
    }
    for name, g in teile.items():
        zeilen.append('{}: {:.0f} x {:.0f} x {:.0f} mm'.format(name, *g))
        if max(g) > BAURAUM_MM - 6:
            fehler.append('{} passt nicht auf den A1'.format(name))
    zeilen.append('Matte: auf {:.0f} x {:.0f} mm zuschneiden, Rand {:.0f} mm hoch'.format(*m['matte'], RAND_H))
    if not (-PLATTE_D + 6 < m['spax_z'] < -6):
        fehler.append('Spax-Löcher zu dicht an Ober- oder Unterseite der Platte')
    if NAPF_D > min(m['matte']):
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
        if len(punkte_xz) < 3:
            self.warnungen.append('{}: leeres Profil, übersprungen'.format(name))
            return None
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


def abdeckung_bauen(b, m, name, lage, dy):
    """Eine Abdeckung für die Spulenlage `lage`, um dy in y verschoben."""
    wx0, wx1 = m['wand_x']
    wy = m['wand_y']
    h = m['innen_h']
    # Decke über die ganze Platte, Rand für die Matte
    ab = b.quader(name, 0, PLATTE_L, dy - YM, dy + YM, h, m['oben_z'])
    b.quader(name + '_Mattenfeld', RAND_B, PLATTE_L - RAND_B, dy - YM + RAND_B, dy + YM - RAND_B,
             m['decke_z'], m['oben_z'] + 1, WEG, ab)
    # Wände, die in der Rechtecknut stecken
    b.quader(name + '_Wand', wx0, wx1, dy - wy, dy + wy, m['wand_z0'], h + 0.5, DAZU, ab)
    b.quader(name + '_Wand_innen', wx0 + WAND, wx1 - WAND, dy - wy + WAND, dy + wy - WAND,
             m['wand_z0'] - 1, h, WEG, ab)
    # Schrägen oben und unten, über die Breite der Spule mit den Wangen
    unten, oben, schlitz = schraegen(lage, m)
    for teil, poly in (('Schraege_unten', unten), ('Schraege_oben', oben)):
        b.profil_xz(name + '_' + teil, poly, dy - m['y_wange'], dy + m['y_wange'], DAZU, ab)
    # Wangen schließen den Schlitz seitlich. Rechts nur unten und oben, dazwischen ein
    # Fenster, durch das die Zuleitung der Spule nach außen kommt.
    b.profil_xz(name + '_Wange_links', schlitz, dy - m['y_wange'], dy - m['y_schlitz'], DAZU, ab)
    for teil, z0, z1 in (('unten', 0.0, FENSTER_RAND), ('oben', h - FENSTER_RAND, h + 0.5)):
        stueck = _clip(_clip(schlitz, 'z', z0, True), 'z', z1, False)
        b.profil_xz(name + '_Wange_rechts_' + teil, stueck, dy + m['y_schlitz'], dy + m['y_wange'], DAZU, ab)
    # Durchlass für die Zuleitung in der rechten Wand
    b.quader(name + '_Kabel', KABEL_X[0], KABEL_X[1], dy + wy - WAND - 1, dy + wy + 1,
             m['wand_z0'] - 1, KABEL_Z, WEG, ab)
    # Oberkante des Rands und senkrechte Außenecken runden (Katze)
    b.kanten_runden(ab, lambda k: _kante_bei(k, z=m['oben_z']), 0.8, name + ' Rand oben')
    b.kanten_runden(ab, lambda k: any(_kante_bei(k, x=xx, y=yy) for xx in (0, PLATTE_L)
                                      for yy in (dy - YM, dy + YM)), 3.0, name + ' Außenecken')
    return ab


def box_bauen(b, m):
    y0, y1 = m['box_y0'], m['box_y1']
    z0, z1 = -PLATTE_D, m['box_z1']
    box = b.quader('Elektronikbox', 0, PLATTE_L, y0, y1, z0, z1)
    b.quader('Elektronikbox_Innen', BOX_WAND, PLATTE_L - BOX_WAND, y0 + BOX_WAND, y1 - BOX_WAND,
             z0 + BOX_BODEN, z1 + 1, WEG, box)
    for x in SPAX_X:
        b.loch_y('Elektronikbox_Spax', x, m['spax_z'], SPAX_LOCH, y0 - 1, y0 + BOX_WAND + 1, box)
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
        # +x der flachen Spule soll in Richtung s zeigen, Ursprung auf die untere Kante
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
    platte = b.quader('REF_Platte', 0, PLATTE_L, -YM, YM, -PLATTE_D, 0)
    # Rechtecknut
    r0, r1 = L.RING_RAND, L.RING_RAND + L.RING_BREITE
    b.quader('REF_Nut_aussen', r0, PLATTE_L - r0, -YM + r0, YM - r0, -L.RING_TIEFE, 1, WEG, platte)
    innen = b.quader('REF_Nut_Insel', r1, PLATTE_L - r1, -YM + r1, YM - r1, -L.RING_TIEFE, 0)
    try:
        werkzeuge = adsk.core.ObjectCollection.create()
        werkzeuge.add(innen)
        ci = b.feats.combineFeatures.createInput(platte, werkzeuge)
        ci.operation = DAZU
        b.feats.combineFeatures.add(ci)
    except:
        b.warnungen.append('REF_Platte: Nut nur angedeutet')
    # Gruben: Schacht bzw. Fräsnut, Ecken als Quader, Treppen unter den Seiten als
    # Stufenprofil (gleiche Daten wie der G-Code, rest_u zieht die Fräsnut ab)
    for ziffer, l in L.TREPPEN:
        platte = b.root.bRepBodies.itemByName('REF_Platte')
        dg, bd = l['durchgaenge'], l['baender']
        boden = dg[-1]['z_u']
        if L.GRUBE_FRAESEN:
            u_lo, u_hi, v_lo, v_hi = L.fraesnut(l, L.MV)
            b.quader('REF_Fraesnut_' + ziffer, u_lo, u_hi, v_lo - L.MV, v_hi - L.MV, boden, 0.01, WEG, platte)
            for vv in (v_lo, v_hi):
                b.zylinder('REF_Fraesnut_' + ziffer, (u_lo + u_hi) / 2, vv - L.MV, L.FRAESER_D, boden, 0.01, WEG, platte)
        else:
            lo, hi = dg[0]['mitte']
            b.quader('REF_Schacht_' + ziffer, lo, hi, -bd['mitte'][1], bd['mitte'][1], boden, 0.01, WEG, platte)
        for lo, hi in L.rest_u(*dg[0]['ecke'], l=l):
            for vz in (1, -1):
                v0, v1 = sorted((vz * bd['ecke'][0], vz * bd['ecke'][1]))
                b.quader('REF_Ecke_' + ziffer, lo, hi, v0, v1, boden, 0.01, WEG, platte)
        # Stufen: je Durchgang das Stück, das der Laser unter der Seite ausräumt
        stufen = []
        for d in dg:
            st = L.rest_u(*d['seite'], l=l)
            if not st:
                break
            stufen.append((min(a for a, _ in st), max(c for _, c in st), d['z_o'], d['z_u']))
        if not stufen:
            continue
        links = [(lo, z) for lo, _, z_o, z_u in stufen for z in (z_o, z_u)]
        rechts = [(hi, z) for _, hi, z_o, z_u in reversed(stufen) for z in (z_u, z_o)]
        profil = _vereinfachen([(links[0][0], 0.01)] + links + rechts + [(rechts[-1][0], 0.01)])
        for vz in (1, -1):
            v0, v1 = sorted((vz * bd['seite'][0], vz * bd['seite'][1]))
            b.profil_xz('REF_Treppe_' + ziffer, profil, v0, v1, WEG, platte)
    napf = b.zylinder('REF_Napf', PLATTE_L / 2, 0, NAPF_D, m['napf_unten'], m['napf_unten'] + NAPF_H)
    b.zylinder('REF_Napf_innen', PLATTE_L / 2, 0, NAPF_D - 4, m['napf_unten'] + 2, m['napf_unten'] + NAPF_H + 1,
               WEG, napf)
    spule_bauen(b, L.lage('vorn'))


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
        abdeckung_bauen(b, m, 'Abdeckung_vorn', L.lage('vorn'), 0.0)
        abdeckung_bauen(b, m, 'Abdeckung_hinten', L.lage('hinten'), VERSATZ_HINTEN)
        box_bauen(b, m)

        for i in range(root.bRepBodies.count):
            k = root.bRepBodies.item(i)
            for praefix, mat in MATERIAL_PRAEFIX:
                if k.name.startswith(praefix):
                    material_zuweisen(app, design, k, mat)
                    break
        try:
            root.bRepBodies.itemByName('Abdeckung_vorn').opacity = 0.35   # Spule sichtbar
        except:
            pass
        app.activeViewport.fit()

        hinweise = zeilen + [
            '',
            'Drucken (PETG, ohne Stützen): Abdeckungen kopfüber auf dem Rand, die Schrägen stehen dann 45° '
            'über; Box auf dem Boden, Deckel flach.',
            'Zusammenbau: Abdeckung kopfüber, Spule von unten in den Schlitz schieben, bis sie an der Decke '
            'anstößt, Zuleitung durch das Fenster rechts, Abdeckung aufsetzen: Die Wände gehen in die Nut, '
            'die untere Spulenkante in die Grube.',
            'Box: 3 Spax 4 x 30 von innen in die Plattenkante, vorbohren Ø 2,5.',
            'Annahmen, vor dem Druck prüfen: Innenmaße der Box für NP-F750, 9-V-Block, Modul und ESP32 '
            '({:.0f} x {:.0f} x {:.0f} mm), Matte {:.0f} mm dick.'.format(*BOX_INNEN, MATTE_D),
            'Grube erst in der Passprobe aus laser.py prüfen. REF_-Körper nicht drucken.',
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
