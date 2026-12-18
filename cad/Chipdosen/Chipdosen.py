# Chipdosen.py – zwei kleine Dosen für die Test-Transponder (FDX-B, Glas)
#
# Wunsch des Entwicklers 27.11.2026: je eine kleine Dose für die beiden Testchips
# (2 x 12 mm und 1,4 x 8 mm), dicht verschlossen, damit die Chips nicht herausfallen.
#
# Erzeugt ein neues Dokument (Bauteil, mehrere Körper), je Chip:
#   - Chipdose_<Größe>: Unterteil mit einer Tasche in Form des Chips (längs) und darüber
#     einer flachen Vertiefung für den Deckel. Eine Kerbe an einem Ende zum Aufhebeln,
#     am anderen Ende eine Öse für eine Schnur.
#   - Deckel_<Größe>: Platte, die bündig in die Vertiefung gedrückt wird und mit
#     Klemmrippen hält (wie der Antennendeckel der Napfstation, dort passen die Werte).
#     Sie deckt die Tasche ganz ab, der Chip liegt allseitig eingeschlossen. Oben
#     eingraviert: die Größe und ein Kreuz, dessen langer Strich Lage und Länge des Chips
#     zeigt (Mitte = Chipmitte). So lässt sich auch mit dem Chip in der Dose messen.
#   - REF_Chip_<Größe>: nur Ansicht, nicht drucken
#
# Kein Metall: Kunststoff stört das 134,2-kHz-Feld nicht, die Dose kann beim Lesetest
# geschlossen bleiben. Der Deckel liegt im Modell neben der Dose (so wird gedruckt).
#
# Koordinaten (mm): x längs (Chipachse), y quer, z nach oben, Boden z = 0.
#
# Außerhalb von Fusion gestartet (python3 cad/Chipdosen/Chipdosen.py) rechnet das Skript
# nur die Maße und prüft Wände, Abstände und Gravur, ohne Geometrie.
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

SKRIPT_NAME = 'Chipdosen'      # = Dateiname des Skripts
REVISION = 2                   # bei jeder Änderung hochzählen
# r1: Erste Fassung (27.11.2026): zwei Dosen mit eingedrücktem Deckel (Klemmrippen),
#     Tasche in Chipform, Kerbe zum Aufhebeln, Öse, Gravur von Größe und Chiplage.
# r2: Neuer Materialblock (27.11.2026, gleich in allen Skripten, cad/standardbloecke.py).
#     In Fusion fand der alte Block kein Material, alle Körper blieben Stahl (Napfstation
#     Rev. 20). Jetzt Suche mit englischen und deutschen Namen, Dichte auf den Tabellenwert
#     gestellt und am Körper nachgemessen, Probleme mit "!" oben im Validierungsbericht,
#     Material und Dichte je Körper. Geometrie unverändert, nichts neu drucken.

# --- Chips ---------------------------------------------------------------------
# Nennmaße der Glastransponder (Ø x Länge). Mit der Schieblehre nachmessen: Viele
# "2 x 12" sind 2,12 x 12 mm, manche 12,5 mm lang; das Spiel der Tasche deckt das ab.
CHIPS = [
    {'name': '2x12',  'text': '2x12',  'd': 2.0, 'l': 12.0},
    {'name': '1_4x8', 'text': '1,4x8', 'd': 1.4, 'l': 8.0},
]

# --- Tasche (in Chipform, liegt unter dem Deckel) -------------------------------
TASCHE_SPIEL_B = 0.6           # Breite = Ø + Spiel (gedruckte Taschen werden etwas enger)
TASCHE_SPIEL_L = 1.5           # Länge = Länge + Spiel
TASCHE_SPIEL_T = 0.4           # Tiefe = Ø + Spiel, auf ganze Schichten aufgerundet
SCHICHT = 0.2                  # Schichthöhe beim Druck

# --- Dose ------------------------------------------------------------------------
BODEN = 1.6                    # unter der Tasche
WAND = 2.0                     # um die Vertiefung des Deckels
ECKE_R = 3.0                   # senkrechte Außenkanten
KANTE_OBEN_R = 0.8             # Oberkante außen
KANTE_UNTEN_R = 0.4            # Unterkanten gegen den Elefantenfuß
OESE_D = 3.0                   # Loch für eine Schnur (beim Messen kein Schlüsselring aus Metall)
OESE_WAND = 2.0                # Steg zur Vertiefung und zum Ende
GRIFF_B = 5.0                  # Kerbe am anderen Ende zum Aufhebeln: Breite
GRIFF_IN = 1.0                 # so weit reicht sie unter den Deckel
GRIFF_T = 0.8                  # so tief unter die Deckelunterseite (Fingernagel, Schraubendreher)

# --- Deckel (Rev. 3 der Napfstation: ANT_DECKEL_*, dort mit PETG bestätigt) --------
DECKEL_D = 2.0                 # Dicke = Tiefe der Vertiefung
DECKEL_B = 16.0                # Breite (Platz für die Gravur)
DECKEL_UEBER = 5.0             # so weit reicht der Deckel an jedem Ende über die Tasche
DECKEL_SPIEL = 0.15            # je Seite zwischen Deckel und Vertiefung
DECKEL_PRESS = 0.15            # so weit drücken die Rippen in die Wand der Vertiefung
RIPPE_D = 1.0                  # Durchmesser der Klemmrippen
RIPPEN_JE_SEITE = 2            # an jeder Längsseite
DECKEL_UNTEN_R = 0.3           # Unterkanten (Elefantenfuß, Einführung)

# --- Gravur auf dem Deckel -------------------------------------------------------
GRAVUR_T = 0.6                 # Tiefe
STRICH_B = 0.8                 # Strichbreite von Kreuz und Linie
KREUZ_Q = 2.4                  # Länge des Querstrichs (Chipmitte)
TEXT_H = 4.5                   # Schrifthöhe (fett)
TEXT_Y = 4.3                   # Mitte der Schrift neben dem Kreuz
SCHRIFT = 'Arial'

# --- Anordnung -------------------------------------------------------------------
ABSTAND = 6.0                  # zwischen den Teilen auf dem Druckbett
BAURAUM = 250.0                # A1: 256, mit Rand

MATERIAL_PRAEFIX = [('Chipdose_', 'PETG'), ('Deckel_', 'PETG'), ('REF_Chip', 'Glass')]


# =============================================================================
# Maße (ohne Fusion)
# =============================================================================

def _aufrunden(wert, raster):
    return math.ceil(wert / raster - 1e-6) * raster


def masse(chip):
    """Alle Maße einer Dose im eigenen Koordinatensystem (x ab dem Griffende, y Mitte)."""
    d, l = chip['d'], chip['l']
    m = {'chip': chip}
    tb = d + TASCHE_SPIEL_B
    tl = l + TASCHE_SPIEL_L
    tt = _aufrunden(d + TASCHE_SPIEL_T, SCHICHT)
    deckel_l = tl + 2 * DECKEL_UEBER
    vl, vb = deckel_l + 2 * DECKEL_SPIEL, DECKEL_B + 2 * DECKEL_SPIEL
    vx0, vx1 = WAND, WAND + vl                      # Vertiefung für den Deckel
    boden_v = BODEN + tt                           # Boden der Vertiefung = Deckelunterseite
    H = boden_v + DECKEL_D
    xm = (vx0 + vx1) / 2                           # Mitte von Tasche, Deckel und Chip
    oese_x = vx1 + OESE_WAND + OESE_D / 2
    L = oese_x + OESE_D / 2 + OESE_WAND
    B = vb + 2 * WAND
    k = RIPPE_D / 2 - DECKEL_PRESS                 # Rippenmitte so weit innerhalb der Vertiefung
    rippen_x = [xm - deckel_l / 2 + deckel_l * (i + 0.5) / RIPPEN_JE_SEITE for i in range(RIPPEN_JE_SEITE)]
    m.update({
        'L': L, 'B': B, 'H': H, 'xm': xm, 'boden_v': boden_v,
        'tasche': (xm - tl / 2, xm + tl / 2, -tb / 2, tb / 2, BODEN, boden_v),
        'tasche_bl_t': (tb, tl, tt),
        'vertiefung': (vx0, vx1, -vb / 2, vb / 2),
        'deckel': (vx0 + DECKEL_SPIEL, vx1 - DECKEL_SPIEL, -DECKEL_B / 2, DECKEL_B / 2),
        'deckel_h': DECKEL_D - 0.05,               # 0,05 mm zurück, steht nie über
        'rippen': [(x, s * (vb / 2 - k)) for x in rippen_x for s in (1, -1)],
        'griff': (-1.0, vx0 + DECKEL_SPIEL + GRIFF_IN, -GRIFF_B / 2, GRIFF_B / 2, boden_v - GRIFF_T, H + 1),
        'oese': (oese_x, 0.0),
        'chip_z': BODEN + d / 2,                   # Chipmitte über der Unterseite (Chip liegt auf)
    })
    return m


def text_breite(text, h):
    """Grobe, eher zu große Schätzung der Schriftbreite (Arial fett)."""
    schmal = sum(1 for c in text if c in ',.:;!|il1')
    return ((len(text) - schmal) * 0.78 + schmal * 0.39) * h


def anordnung():
    """Lage der Dosen (dx) und Deckel (dx, dy) auf dem Druckbett."""
    teile, x = [], 0.0
    for chip in CHIPS:
        m = masse(chip)
        dy_deckel = -(m['B'] / 2 + ABSTAND + DECKEL_B / 2)
        teile.append((m, x, dy_deckel))
        x += m['L'] + ABSTAND
    return teile


def pruefen():
    zeilen, fehler = [], []
    teile = anordnung()
    for m, dx, dy in teile:
        c = m['chip']
        d, l = c['d'], c['l']
        tb, tl, tt = m['tasche_bl_t']
        dx0, dx1, dy0, dy1 = m['deckel']
        deckel_l = dx1 - dx0
        tx0 = m['tasche'][0]
        zeilen.append('Chipdose_{}: {:.1f} x {:.1f} x {:.1f} mm, Tasche {:.1f} x {:.1f} x {:.1f} mm, '
                      'Deckel {:.1f} x {:.1f} x {:.2f} mm, {} Klemmrippen'.format(
                          c['name'], m['L'], m['B'], m['H'], tl, tb, tt, deckel_l, DECKEL_B, m['deckel_h'],
                          len(m['rippen'])))
        zeilen.append('  Chipmitte {:.1f} mm über der Unterseite, {:.1f} mm unter der Oberseite, '
                      'Chipachse längs der Dose'.format(m['chip_z'], m['H'] - m['chip_z']))
        # Chip passt in die Tasche, die Tasche ganz unter dem Deckel
        if tb - d < 0.4 or tt - d < 0.3 or tl - l < 1.0:
            fehler.append('{}: Tasche zu knapp für den Chip'.format(c['name']))
        if DECKEL_B / 2 - tb / 2 < 2.0 or tx0 - dx0 < 2.0:
            fehler.append('{}: Tasche reicht zu nah an den Deckelrand'.format(c['name']))
        # Spalt am Deckel kleiner als der Chip: nichts fällt heraus
        if DECKEL_SPIEL >= d / 2:
            fehler.append('{}: Spalt am Deckel zu groß'.format(c['name']))
        # Wände und Böden
        for name, wert, mindest in (('Boden unter der Tasche', BODEN, 1.2),
                                    ('Wand um den Deckel', WAND, 1.6),
                                    ('Steg Öse–Vertiefung', OESE_WAND, 1.6),
                                    ('Deckel unter der Gravur', DECKEL_D - GRAVUR_T, 1.2),
                                    ('Boden unter der Kerbe', m['griff'][4], 1.2)):
            if wert < mindest - 1e-9:
                fehler.append('{}: {} {:.2f} mm (mindestens {:.1f})'.format(c['name'], name, wert, mindest))
        # Kerbe darf die Tasche nicht erreichen
        if tx0 - m['griff'][1] < 2.0:
            fehler.append('{}: Kerbe zu nah an der Tasche ({:.1f} mm)'.format(c['name'], tx0 - m['griff'][1]))
        # Rippen nicht an der Kerbe (sie liegen an den Längsseiten)
        for x, y in m['rippen']:
            if abs(y) < GRIFF_B / 2 + RIPPE_D:
                fehler.append('{}: Klemmrippe an der Kerbe'.format(c['name']))
        # Gravur: Kreuz über dem Chip, Schrift daneben, alles im Deckel
        if l > deckel_l - 2.0:
            fehler.append('{}: Chiplinie länger als der Deckel'.format(c['name']))
        tw = text_breite(c['text'], TEXT_H)
        if tw > deckel_l - 2.0:
            fehler.append('{}: Schrift ca. {:.1f} mm breit, Deckel {:.1f} mm lang'.format(c['name'], tw, deckel_l))
        if TEXT_Y - TEXT_H / 2 < KREUZ_Q / 2 + 0.5:
            fehler.append('{}: Schrift berührt das Kreuz'.format(c['name']))
        if TEXT_Y + TEXT_H / 2 > DECKEL_B / 2 - 1.0:
            fehler.append('{}: Schrift zu nah am Deckelrand'.format(c['name']))
    breite = sum(m['L'] for m, _, _ in teile) + ABSTAND * (len(teile) - 1)
    tiefe = max(m['B'] / 2 + ABSTAND + DECKEL_B for m, _, _ in teile) + max(m['B'] / 2 for m, _, _ in teile)
    zeilen.append('Druckbett: {:.0f} x {:.0f} mm (alle Teile)'.format(breite, tiefe))
    if breite > BAURAUM or tiefe > BAURAUM:
        fehler.append('Teile passen nicht auf das Druckbett')
    zeilen.append('Deckel: Spalt {:.2f} mm je Seite, Klemmrippen Ø {:.1f} drücken {:.2f} mm in die Wand'.format(
        DECKEL_SPIEL, RIPPE_D, DECKEL_PRESS))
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


def _senkrecht(kante, tol=0.005):
    """True für Kanten parallel zu z (beide Endpunkte mit gleichem x und y)."""
    a, b = kante.startVertex.geometry, kante.endVertex.geometry
    return abs(a.x - b.x) < tol and abs(a.y - b.y) < tol and abs(a.z - b.z) > tol


def _kante_bei(kante, z=None, tol=0.05):
    """True, wenn beide Endpunkte der Kante auf der Höhe z (mm) liegen."""
    for p in (kante.startVertex.geometry, kante.endVertex.geometry):
        if z is not None and abs(p.z * 10 - z) > tol:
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
        return self._hoch(sk, kleinstes_profil(sk), name, z0, z1, op, koerper)

    def zylinder(self, name, cx, cy, d, z0, z1, op=None, koerper=None):
        sk = self.skizze(name)
        sk.sketchCurves.sketchCircles.addByCenterRadius(pt(cx, cy, 0), d / 20.0)
        return self._hoch(sk, kleinstes_profil(sk), name, z0, z1, op, koerper)

    def rundquader(self, name, x0, x1, y0, y1, z0, z1, r):
        """Quader mit gerundeten senkrechten Kanten, neuer Körper."""
        k = self.quader(name, x0, x1, y0, y1, z0, z1)
        self.kanten_runden(k, _senkrecht, r, name)
        return k

    def drehkoerper(self, name, punkte_xz):
        """Rotationskörper aus einem Halbschnitt in der xz-Ebene (y = 0, mm). Die Linie
        zwischen den ersten zwei Punkten ist die Drehachse."""
        sk = self.root.sketches.add(self.root.xZConstructionPlane)
        sk.name = name
        linien = sk.sketchCurves.sketchLines
        ps = [sk.modelToSketchSpace(pt(x, 0, z)) for x, z in punkte_xz]
        erste = vorige = None
        for i in range(len(ps)):
            start = vorige.endSketchPoint if vorige else ps[0]
            ende = erste.startSketchPoint if (erste and i == len(ps) - 1) else ps[(i + 1) % len(ps)]
            l = linien.addByTwoPoints(start, ende)
            erste = erste or l
            vorige = l
        ri = self.feats.revolveFeatures.createInput(kleinstes_profil(sk), erste, NEU)
        ri.setAngleExtent(False, VI('360 deg'))
        f = self.feats.revolveFeatures.add(ri)
        f.bodies.item(0).name = name
        return f.bodies.item(0)

    def text_gravieren(self, name, text, x0, x1, y0, y1, z_oben, tiefe, koerper):
        """Schrift (fett, mittig im Rechteck x0..x1, y0..y1) von oben in den Körper gravieren."""
        try:
            sk = self.skizze(name)
            ti = sk.sketchTexts.createInput2(text, TEXT_H / 10.0)
            ti.setAsMultiLine(pt(x0, y0, 0), pt(x1, y1, 0),
                              adsk.core.HorizontalAlignments.CenterHorizontalAlignment,
                              adsk.core.VerticalAlignments.MiddleVerticalAlignment, 0)
            ti.fontName = SCHRIFT
            ti.textStyle = adsk.fusion.TextStyles.TextStyleBold
            st = sk.sketchTexts.add(ti)
            self._hoch(sk, st, name, z_oben - tiefe, z_oben + 1, WEG, koerper)
        except:
            self.warnungen.append('Schrift "{}" nicht graviert, Deckel von Hand beschriften'.format(text))

    def abziehen(self, ziel, werkzeug):
        wz = adsk.core.ObjectCollection.create()
        wz.add(werkzeug)
        ci = self.feats.combineFeatures.createInput(ziel, wz)
        ci.operation = WEG
        ci.isKeepToolBodies = False
        self.feats.combineFeatures.add(ci)

    def _hoch(self, sk, profil, name, z0, z1, op, koerper):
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


def dose_bauen(b, m, dx):
    """Unterteil: gerundeter Block, Tasche, Vertiefung für den Deckel, Kerbe, Öse."""
    n = m['chip']['name']
    L, B, H = m['L'], m['B'], m['H']
    s = b.rundquader('Chipdose_' + n, dx, dx + L, -B / 2, B / 2, 0, H, ECKE_R)
    # Außenkanten zuerst runden, solange oben und unten nur der Außenrand liegt
    b.kanten_runden(s, lambda k: _kante_bei(k, z=H), KANTE_OBEN_R, 'Chipdose oben')
    b.kanten_runden(s, lambda k: _kante_bei(k, z=0), KANTE_UNTEN_R, 'Chipdose unten')
    vx0, vx1, vy0, vy1 = m['vertiefung']
    b.quader('Chipdose_Vertiefung', dx + vx0, dx + vx1, vy0, vy1, m['boden_v'], H + 1, WEG, s)
    x0, x1, y0, y1, z0, z1 = m['tasche']
    b.quader('Chipdose_Tasche', dx + x0, dx + x1, y0, y1, z0, z1 + 0.01, WEG, s)
    x0, x1, y0, y1, z0, z1 = m['griff']
    b.quader('Chipdose_Kerbe', dx + x0, dx + x1, y0, y1, z0, z1, WEG, s)
    ox, oy = m['oese']
    b.zylinder('Chipdose_Oese', dx + ox, oy, OESE_D, -1, H + 1, WEG, s)
    return s


def deckel_bauen(b, m, dx, dy):
    """Deckel mit Klemmrippen an den Längsseiten, Gravur oben. Liegt neben der Dose (Drucklage)."""
    c = m['chip']
    n = c['name']
    x0, x1, y0, y1 = m['deckel']
    h = m['deckel_h']
    dk = b.quader('Deckel_' + n, dx + x0, dx + x1, dy + y0, dy + y1, 0, h)
    for x, y in m['rippen']:
        b.zylinder('Deckel_Rippe', dx + x, dy + y, RIPPE_D, 0, h, DAZU, dk)
    b.kanten_runden(dk, lambda k: _kante_bei(k, z=0), DECKEL_UNTEN_R, 'Deckel unten')
    # Kreuz: langer Strich über dem Chip (Lage und Länge), Querstrich in der Chipmitte
    xm, l = dx + m['xm'], c['l']
    b.quader('Deckel_Chiplinie', xm - l / 2, xm + l / 2, dy - STRICH_B / 2, dy + STRICH_B / 2,
             h - GRAVUR_T, h + 1, WEG, dk)
    b.quader('Deckel_Chipmitte', xm - STRICH_B / 2, xm + STRICH_B / 2, dy - KREUZ_Q / 2, dy + KREUZ_Q / 2,
             h - GRAVUR_T, h + 1, WEG, dk)
    b.text_gravieren('Deckel_Schrift', c['text'], dx + x0 + 1, dx + x1 - 1,
                     dy + TEXT_Y - TEXT_H / 2 - 0.5, dy + TEXT_Y + TEXT_H / 2 + 0.5, h, GRAVUR_T, dk)
    return dk


def chip_bauen(b, m, dx):
    """REF_Chip: Glaszylinder in der Tasche, liegt auf dem Taschenboden."""
    c = m['chip']
    r, xm, zc = c['d'] / 2, dx + m['xm'], m['chip_z']
    return b.drehkoerper('REF_Chip_' + c['name'], [(xm - c['l'] / 2, zc), (xm + c['l'] / 2, zc),
                                                   (xm + c['l'] / 2, zc + r), (xm - c['l'] / 2, zc + r)])


def hinweise():
    z = [
        'Drucken (PETG wie die Napfstation, Schicht 0,2 mm, ohne Stützen): Dosen und Deckel wie modelliert, '
        'Unterseite aufs Bett, die Deckel mit der Gravur nach oben. REF_Chip nicht drucken.',
        'Chip längs in die Tasche legen, Deckel eindrücken, bis er bündig ist (Klemmrippen). Öffnen: an der '
        'Kerbe mit dem Fingernagel oder einem kleinen Schraubendreher heraushebeln, Chip auf ein Tuch kippen.',
        'Deckel zu stramm: DECKEL_PRESS auf 0,1 senken. Hält zu lose: auf 0,2 erhöhen (je Seite).',
        'Messen mit dem Chip in der Dose geht (Kunststoff dämpft 134,2 kHz nicht): Der lange Strich zeigt Lage '
        'und Länge des Chips, der Querstrich die Chipmitte. Für die Kreuznut des Prüfstands den Chip herausnehmen.',
        'Öse nur mit Schnur, beim Messen keinen Schlüsselring aus Metall daran.',
    ]
    return z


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

        for m, dx, dy in anordnung():
            dose_bauen(b, m, dx)
            deckel_bauen(b, m, dx, dy)
            chip_bauen(b, m, dx)

        for i in range(root.bRepBodies.count):
            k = root.bRepBodies.item(i)
            for praefix, mat in MATERIAL_PRAEFIX:
                if k.name.startswith(praefix):
                    material_zuweisen(app, design, k, mat)
                    break
        app.activeViewport.fit()
        validierungs_bericht(app, design, ui, zeilen + [''] + hinweise() + b.warnungen)

    except:
        if ui:
            ui.messageBox('Skript fehlgeschlagen:\n{}'.format(traceback.format_exc()))


if __name__ == '__main__' and adsk is None:
    z, f = pruefen()
    print('\n'.join(z))
    print('\n'.join('FEHLER: ' + x for x in f) if f else 'Prüfung bestanden')
    sys.exit(1 if f else 0)
