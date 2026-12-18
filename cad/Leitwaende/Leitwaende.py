# Leitwaende.py – Leitwände und Kabelkanal für die Spulenhalterung (Rev. 3, 03.12.2026)
#
# Wunsch des Entwicklers (03.12.2026, Fotos vom Aufbau): Die Antennenzuleitung zwischen dem Spulenrahmen
# und der Box der Napfstation soll verdeckt sein, und zwei Wände sollen die Katzen zwingen, durch den
# Rahmen zum Napf zu gehen. Entschieden: Wände komplett gedruckt, sie knicken hinter dem Napf ab und
# treffen sich (geschlossener Gang), ein Dach ist vorbereitet, aber noch nicht gebaut.
#
#   Draufsicht (Katze kommt von oben, x quer, y in Laufrichtung, Maße in mm)
#
#                         Katze
#                           |
#                           v
#      Klemme  ##=======================================##  Klemme      Kanal (Leitung darunter)
#      links   ##            Spulenrahmen 36 tief       ##  rechts ===================[Haube]|Box|
#              |  Standfuß []                  [] Standfuß |                                 |   |
#              |               ( Napfsockel )             |   Seitenwand: Haut 1,6 mm innen,
#              |              (     Napf     )            |   Stege 12 mm außen, Sichtschlitze
#              |               (            )             |   10 mm breit (keine Pfote passt durch)
#              |__________________________________________|
#                   Rückwand links    |  Rückwand rechts       (in der Mitte verschraubt)
#
# Gedruckt werden (PETG, alles ohne Stützen):
#   - Wand_<seite>_seite_unten/_oben, Wand_<seite>_hinten_unten/_oben (8 Platten, je Seite ein Winkel aus
#     Seitenwand und halber Rückwand, zwei Reihen à 205 mm). Glatte Innenseite aufs Bett, die Stege außen
#     zeigen nach oben. Verschraubt werden die Stege Rücken an Rücken mit M4 aus Polyamid (metallfrei).
#   - Rahmenklemme_<seite>_unten/_oben: umfassen den senkrechten Schenkel des Rahmens vorn, außen und
#     hinten und sind mit der Vorderkante der Seitenwand verschraubt. Die untere deckt zusätzlich die Ecke
#     des Rahmens ab (Eckschacht): Dort kommt die Zuleitung aus dem Rahmen, sie läuft im Schacht nach unten
#     und rechts durch einen Schlitz unten in der Klemme in den Kabelkanal. Aufrecht drucken.
#   - Kabelkanal_1 (mit Zunge, die durch den Schlitz in den Eckschacht greift) und Kabelkanal_2 (mit Haube,
#     die zwischen die Schwalbenschwanzleisten der Box greift und die Leitung bis zum Loch Ø 8 in der
#     Seitenwand der Box hochführt). Flach auf dem Boden, Rampen auf beiden Seiten, Leitungsnut unten.
#
#   Querschnitt Kabelkanal                Ecke rechts unten, von vorn
#
#          ______                          Rahmen ─╮   Backe der Klemme
#         /  12  \       8 hoch                    │ ╲╲╲ ┃┃ Steg
#        /        \                         Leitung│  ╲╲ ┃┃ Wand
#       /___┌──┐___\                          ↓ ───┘   ╲ ┃┃
#           Nut 6 × 4                     Eckschacht    ┃┃
#       ←── 40 ──→                         ══Zunge══════╋┫ Schlitz ═══ Kabelkanal
#
# Außerhalb von Fusion gestartet (python3 cad/Leitwaende/Leitwaende.py) prüft das Skript die Maße gegen
# die Spulenhalterung, den A1-Bauraum, Überschneidungen aller Teile mit dem Rahmen, der Box und den
# Schrauben (Köpfe, Muttern, Schäfte durch die Löcher) und schätzt die Masse. --zeichnung schreibt
# Draufsicht, Ansichten und einen Schnitt mit dem Weg der Leitung als SVG nach cad/Leitwaende/ansichten.svg.
# trockenlauf.py daneben führt run() gegen eine nachgebaute Fusion-API aus.
#
# Daneben gehört die gleichnamige .manifest-Datei.

import math
import os
import sys
import traceback

try:
    import adsk.core
    import adsk.fusion
except ImportError:            # außerhalb von Fusion: nur Prüfung und Zeichnung
    adsk = None

SKRIPT_NAME = 'Leitwaende'       # = Dateiname des Skripts
REVISION = 4                     # bei jeder Änderung hochzählen
# r1: Erste Fassung (03.12.2026): zwei Winkelwände (Seite + halbe Rückwand) aus je vier gedruckten Platten,
#     Rahmenklemmen mit Eckschacht, Kabelkanal in zwei Teilen mit Haube an der Box, Dach vorbereitet (Löcher
#     in den oberen Stegen).
# r2: Loch in der Box gemessen (03.12.2026): 28 mm hinter der Vorderkante, 33 mm hoch (vorher 29 / 30 angenommen).
#     Haube 44 statt 40 mm hoch, damit ihr Hohlraum über das Loch reicht, 1 statt 1,5 mm hinter der vorderen Leiste.
# r3: Box steht 30 cm neben dem Rahmen (Angabe des Entwicklers 03.12.2026), BOX_ABSTAND 300 statt 325 mm.
# r4: Eckadapter (Wunsch des Entwicklers 04.12.2026, Foto: Kabelkanal gedruckt, zwischen seinem Ende und der Ecke des
#     Rahmens liegt die Leitung offen). Schalter WAENDE: False baut statt Wänden und Klemmen nur den Eckadapter, die
#     untere Klemme mit Eckschacht und Schlitz für die Zunge, ohne Flansch und Löcher, gehalten von einem Kabelbinder
#     um den senkrechten Schenkel (Führung an der Außenwand).

WAENDE = False                   # True: Leitwände mit Rahmenklemmen. False: nur Eckadapter und Kabelkanal
STL_EXPORT = False               # True: schreibt die Druckteile als STL in EXPORT_ORDNER
EXPORT_ORDNER = os.path.expanduser('~/Desktop/FusionExport/Leitwaende')

# --- Koordinaten der Station (mm) ---------------------------------------------------------------
# x quer (Mitte des Rahmens = 0, + = rechts aus Sicht der hineingehenden Katze, dort steht die Box),
# y in Laufrichtung (0 = Rückseite des Rahmens, + zum Napf, der Rahmen liegt bei y = -36 … 0),
# z nach oben ab Boden.

# --- Spulenhalterung Rev. 5 (aus abgeleitete_masse(), wird beim Prüfen nachgerechnet) ------------
RAHMEN_X = 184.4                 # Außenseite der senkrechten Schenkel (hx_out)
RAHMEN_X_INNEN = 173.1           # Innenkante, lichter Durchgang 346 mm (hx_in)
RAHMEN_T = 36.0                  # Tiefe in Laufrichtung (H_total)
RAHMEN_UNTEN = 31.6              # Unterkante über dem Boden (foot_drop + lug_extra)
RAHMEN_STOSS = 211.0             # Stoß an den Seiten mit der Verbindermuffe (RAHMEN_UNTEN + hy_out)
RAHMEN_OBEN = 402.4              # Oberkante (obere Teile Rev. 5, hy_out oben 191,4)
ECKE_X = 142.0                   # Eckmittelpunkte (cx)
ECKE_R = 42.4                    # Außenradius der Ecken (r_frame_out)
ECKE_R_INNEN = 31.1              # Innenradius (r_frame_in)
MUFFE = (10.4, 14.0)             # Verbindermuffe: steht so weit vor (boss_extra), flach je Seite des Stoßes (boss_flat)
LASCHE = (93.72, 7.6, 9.0)       # Laschen der Standfüße unten/oben: x (s_foot_x), Höhe (lug_extra), halbe Breite
FUSS = (16.0, 68.0, 24.0, 6.5)   # Standfuß: Dicke, halbe Spannweite, Bodenfreiheit (foot_drop), Backenwand

# --- Leitwände -----------------------------------------------------------------------------------
GANG_TIEFE = 230.0               # innen von der Rahmenrückseite bis zur Rückwand. Bis 236 mm ist jede
                                 # Seitenwand eine Platte je Reihe, darüber zwei (Napfsockel 176 tief passt)
WAND_H = 410.0                   # zwei Reihen à 205 mm (Rahmen oben 402,4)
WAND_D = 1.6                     # Haut innen (8 Schichten à 0,2 mm)
STEG_H = 12.0                    # Randstege und Mittelrippe außen
STEG_D = 2.4                     # 6 Wandlinien à 0,4 mm
WAND_LUFT = 0.4                  # Wand innen so weit neben der Rahmenaußenseite
SICHTSCHLITZE = True             # Haut mit senkrechten Schlitzen: leichter, die Katze sieht hinaus
SCHLITZ_B = 10.0                 # keine Pfote passt durch (wie die Lüftungslöcher der Kastenfalle)
SCHLITZ_L = 40.0                 # höchstens so lang, sonst zwei Reihen
SCHLITZ_STEG = 6.0               # Material zwischen den Schlitzen
SCHLITZ_RAND = 8.0               # Abstand zu Stegen und Rippe
SCHLITZ_FASE = 2.0               # Ecken der Schlitze

# --- Rahmenklemmen ------------------------------------------------------------------------------
KLEMME_SPIEL = 0.4               # je Seite zum Rahmen (vorn, hinten, außen)
KLEMME_D = 2.4                   # Wände der Klemme
KLEMME_GRIFF = 8.0               # so weit greifen die Backen über die Rahmenflächen (Profil 11,3 breit)
KLEMME_UNTEN_H = 110.0           # untere Klemme vom Boden bis hier
KLEMME_OBEN = (315.0, 355.0)     # obere Klemme (gerader Schenkel bis 360, Muffe 186,6 bis 235,4)
SCHACHT_INNEN_H = 28.0           # Innenwand des Eckschachts unter der Rahmenunterkante (31,6)
KABELBINDER = (5.2, 95.0)        # Eckadapter: Lücke der Führung (Kabelbinder bis 4,8 mm breit), Höhe ihrer Mitte
FUEHRUNG = (1.5, 1.2)            # Leisten der Führung an der Außenwand: Höhe, wie weit sie abstehen

# --- Schrauben (Polyamid, metallfrei) -------------------------------------------------------------
SCHRAUBE = 'M4 x 10 aus Polyamid (Nylon)'
SCHRAUBE_L = 10.0
LOCH_D = 4.5                     # Durchgang M4, waagerechte Löcher hängen beim Druck etwas durch
SCHAFT_D = 4.0
KOPF = (8.0, 3.1)                # Linsen-/Flachkopf DIN 7985 bzw. ISO 7045: Ø, Höhe
MUTTER = (7.7, 3.2)              # Sechskantmutter M4: Eckmaß, Höhe
SCHRAUBEN_KLEMME_UNTEN = (30.0, 80.0)    # Höhen der Schrauben Klemme–Wand
SCHRAUBEN_KLEMME_OBEN = (325.0, 345.0)
SCHRAUBEN_SEITE_Y = (45.0, 120.0, 195.0)  # Stoß der Reihen in der Seitenwand (senkrechte Schrauben)
SCHRAUBEN_HINTEN_X = (50.0, 140.0)        # Stoß der Reihen in der Rückwand (Abstand von der Mitte)
SCHRAUBEN_REIHE = (0.25, 0.75)            # Ecke und Mitte: Höhen als Anteil der Reihe

# --- Kabelkanal zur Box der Napfstation ----------------------------------------------------------
KABEL_SEITE = 1                  # +1: Box rechts vom Rahmen (wie auf den Fotos), -1: links
KABEL_Y = -18.0                  # Leitung in der Mitte der Rahmentiefe
BOX_ABSTAND = 300.0              # Rahmenaußenseite bis Seitenwand der Box (Angabe des Entwicklers 03.12.2026)
BOX = (130.0, 90.8, 114.0)       # Box der Napfstation (Rev. 13 gedruckt): Breite (x), Tiefe (y), Höhe
BOX_LOCH = (28.0, 33.0, 8.0)     # Loch in der Seitenwand der Box: hinter der Vorderkante, Höhe, Ø (gemessen 03.12.2026)
BOX_LEISTEN = ((12.0, 52.0), 12.0, 5.0)  # Schwalbenschwanzleisten an der Box: Mitten ab Vorderkante, Breite, Tiefe
KANAL = (40.0, 12.0, 8.0)        # Grundbreite, obere Breite, Höhe (Rampen ca. 30°)
KANAL_NUT = (6.0, 4.0)           # Leitungsnut unten: Breite, Höhe
ZUNGE = (24.0, 8.0, 178.0)       # Zunge durch den Schlitz der Klemme: Breite, Höhe, Anfang (x)
KLEMME_SCHLITZ = (26.0, 10.0)    # Schlitz unten in der Außenwand der unteren Klemme (darüber 45°)
SCHWALBE = (14.0, 20.0, 10.0, 0.2)  # Verbindung der Kanalteile: Hals, Kopf, Länge, Spiel
HAUBE = (45.0, 44.0, 4.0, 25.0)  # Haube an der Box: Länge, Höhe, Wand, Breite (passt zwischen die Leisten)
HAUBE_HOHL_B = 10.0              # Hohlraum für die Leitung in der Haube
ZULEITUNG_AUSTRITT = 45.0        # Annahme: Leitung kommt unter 45° aus der Rundung der Ecke (nur für die Länge)

# --- Napfsockel der Napfstation (Sockel_rund Rev. 18) als Platzhalter ---------------------------------
SOCKEL = (162.0, 176.0, 9.2, 6.0)   # Breite, Tiefe, Höhe, Abstand zur Rahmenrückseite

BAURAUM = 250.0                  # Bambu Lab A1: 256 x 256 x 256 mm, mit Sicherheitsrand
PETG_DICHTE = 1.27               # g/cm³

MATERIAL_PRAEFIX = [
    ('Wand_', 'PETG'),
    ('Rahmenklemme_', 'PETG'),
    ('Eckadapter_', 'PETG'),
    ('Kabelkanal_', 'PETG'),
    ('REF_', 'ABS Plastic'),
]


# =============================================================================
# Geometrie ohne Fusion: jedes Teil ist eine Folge von Extrusionen (Ops)
# =============================================================================
# Op: Skizze auf einer Ebene parallel zu 'xy', 'xz' oder 'yz' bei der Koordinate `lage`, extrudiert in
# Richtung `richtung` (+1/-1) entlang der Normalen um `tiefe`. `polygone` sind geschlossene Polygone in
# (u, v) der Ebene ('xy': (x, y), 'xz': (x, z), 'yz': (y, z)), `innen` Löcher darin (dann wird nur das
# Profil mit Löchern extrudiert), `kreise` Kreise (u, v, d). `op` ist 'neu', 'dazu' oder 'weg'.

ACHSEN = {'xy': (0, 1, 2), 'xz': (0, 2, 1), 'yz': (1, 2, 0)}   # (u, v, Normale) als Index in (x, y, z)


def op_prisma(ebene, lage, richtung, tiefe, polygone, op, name, innen=None):
    return {'ebene': ebene, 'lage': float(lage), 'richtung': richtung, 'tiefe': float(tiefe),
            'polygone': [list(p) for p in polygone], 'innen': [list(p) for p in (innen or [])],
            'kreise': [], 'op': op, 'name': name}


def op_kreise(ebene, lage, richtung, tiefe, kreise, op, name):
    return {'ebene': ebene, 'lage': float(lage), 'richtung': richtung, 'tiefe': float(tiefe),
            'polygone': [], 'innen': [], 'kreise': [tuple(k) for k in kreise], 'op': op, 'name': name}


def op_quader(x0, x1, y0, y1, z0, z1, op, name):
    xa, xb = sorted((x0, x1))
    ya, yb = sorted((y0, y1))
    return op_prisma('xy', min(z0, z1), 1, abs(z1 - z0), [rechteck(xa, xb, ya, yb)], op, name)


def rechteck(u0, u1, v0, v1):
    return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]


def bogen(cu, cv, r, a0, a1, n):
    """Punkte auf einem Kreisbogen von a0 bis a1 (Grad), n Abschnitte, beide Enden enthalten."""
    return [(cu + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cv + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def schlitz(u, v, b, l, fase):
    """Senkrechter Schlitz (Breite b in u, Länge l in v) um (u, v) mit gefasten Ecken."""
    hb, hl, f = b / 2.0, l / 2.0, min(fase, b / 2.0 - 0.1, l / 2.0 - 0.1)
    return [(u - hb + f, v - hl), (u + hb - f, v - hl), (u + hb, v - hl + f), (u + hb, v + hl - f),
            (u + hb - f, v + hl), (u - hb + f, v + hl), (u - hb, v + hl - f), (u - hb, v - hl + f)]


def n_bereich(op):
    a = op['lage']
    b = a + op['richtung'] * op['tiefe']
    return min(a, b), max(a, b)


def op_uv_grenzen(op):
    us, vs = [], []
    for poly in op['polygone']:
        us += [p[0] for p in poly]
        vs += [p[1] for p in poly]
    for cu, cv, d in op['kreise']:
        us += [cu - d / 2.0, cu + d / 2.0]
        vs += [cv - d / 2.0, cv + d / 2.0]
    return (min(us), max(us)), (min(vs), max(vs))


def op_box(op):
    """Achsparallele Hülle eines Ops: ((x0, x1), (y0, y1), (z0, z1))."""
    iu, iv, inn = ACHSEN[op['ebene']]
    (u0, u1), (v0, v1) = op_uv_grenzen(op)
    box = [None, None, None]
    box[iu], box[iv], box[inn] = (u0, u1), (v0, v1), n_bereich(op)
    return tuple(box)


def flaeche(poly):
    return abs(sum(poly[i][0] * poly[i - 1][1] - poly[i - 1][0] * poly[i][1] for i in range(len(poly)))) / 2.0


def op_volumen(op):
    a = sum(flaeche(p) for p in op['polygone']) - sum(flaeche(p) for p in op['innen'])
    a += sum(math.pi * d * d / 4.0 for _, _, d in op['kreise'])
    return a * op['tiefe']


def _abstand_strecke(u, v, a, b):
    du, dv = b[0] - a[0], b[1] - a[1]
    t = 0.0 if du == dv == 0 else max(0.0, min(1.0, ((u - a[0]) * du + (v - a[1]) * dv) / (du * du + dv * dv)))
    return math.hypot(u - a[0] - t * du, v - a[1] - t * dv)


def im_polygon(u, v, poly, tol):
    """Liegt (u, v) im Polygon? tol > 0: mindestens tol vom Rand entfernt, tol < 0: auch bis |tol| außerhalb."""
    us = [p[0] for p in poly]
    vs = [p[1] for p in poly]
    if u < min(us) - abs(tol) or u > max(us) + abs(tol) or v < min(vs) - abs(tol) or v > max(vs) + abs(tol):
        return False
    drin = False
    j = len(poly) - 1
    for i in range(len(poly)):
        (ui, vi), (uj, vj) = poly[i], poly[j]
        if (vi > v) != (vj > v) and u < (uj - ui) * (v - vi) / (vj - vi) + ui:
            drin = not drin
        j = i
    if tol == 0:
        return drin
    rand = min(_abstand_strecke(u, v, poly[i - 1], poly[i]) for i in range(len(poly)))
    return (drin and rand > tol) if tol > 0 else (drin or rand < -tol)


def im_op(op, p, tol):
    iu, iv, inn = ACHSEN[op['ebene']]
    u, v, n = p[iu], p[iv], p[inn]
    lo, hi = n_bereich(op)
    if not (lo + tol < n < hi - tol):
        return False
    for cu, cv, d in op['kreise']:
        if math.hypot(u - cu, v - cv) < d / 2.0 - tol:
            return True
    if not any(im_polygon(u, v, poly, tol) for poly in op['polygone']):
        return False
    return not any(im_polygon(u, v, poly, -tol) for poly in op['innen'])


def im_teil(teil, p, tol=0.05):
    """Liegt p im Körper des Teils (alle Ops der Reihe nach, mindestens tol innen)?"""
    drin = False
    for op in teil['ops']:
        if 'box' in op:
            (x0, x1), (y0, y1), (z0, z1) = op['box']
            if not (x0 - 1 < p[0] < x1 + 1 and y0 - 1 < p[1] < y1 + 1 and z0 - 1 < p[2] < z1 + 1):
                continue
        if op['op'] == 'weg':
            if drin and im_op(op, p, -tol):
                drin = False
        elif not drin and im_op(op, p, tol):
            drin = True
    return drin


def op_verschoben(op, dx):
    """Kopie eines Ops, um dx in x verschoben."""
    neu = dict(op)
    iu, iv, inn = ACHSEN[op['ebene']]
    if inn == 0:
        neu['lage'] = op['lage'] + dx
    else:
        neu['polygone'] = [[(u + dx, v) for u, v in p] for p in op['polygone']]
        neu['innen'] = [[(u + dx, v) for u, v in p] for p in op['innen']]
        neu['kreise'] = [(u + dx, v, d) for u, v, d in op['kreise']]
    neu['box'] = op_box(neu)
    return neu


def teil_box(teil):
    boxen = [op_box(op) for op in teil['ops'] if op['op'] != 'weg']
    return tuple((min(b[i][0] for b in boxen), max(b[i][1] for b in boxen)) for i in range(3))


def teil_volumen(teil):
    """Volumen in cm³ (Summe der Ops; die Ops sind so gebaut, dass sie sich kaum überdecken)."""
    v = 0.0
    for op in teil['ops']:
        v += op_volumen(op) * (-1.0 if op['op'] == 'weg' else 1.0)
    return v / 1000.0


# =============================================================================
# Maße der Station
# =============================================================================

def masse():
    """Abgeleitete Lagen (mm) aller Wände, Klemmen, Schrauben und des Kanals."""
    m = {}
    m['xi'] = RAHMEN_X + WAND_LUFT                    # Wand innen
    m['xa'] = m['xi'] + WAND_D                        # Haut außen
    m['xr'] = m['xa'] + STEG_H                        # Kante der Stege
    m['xs'] = m['xa'] + STEG_H / 2.0                  # Schrauben in den Stegen der Seitenwand
    m['yk'] = KLEMME_SPIEL                            # Rückplatte der Klemme beginnt
    m['y0'] = KLEMME_SPIEL + KLEMME_D                 # Vorderkante der Seitenwand
    m['yb'] = GANG_TIEFE                              # Rückwand innen
    m['ye'] = GANG_TIEFE + WAND_D + STEG_H            # Ende der Seitenwand (bündig mit den Stegen hinten)
    m['ym'] = GANG_TIEFE + WAND_D + STEG_H / 2.0      # Schrauben in den Stegen der Rückwand
    # Eckschrauben durch Seitenhaut und Endsteg der Rückwand: Mutter innen braucht Platz bis zur Haut der
    # Rückwand, Kopf außen bis zum hinteren Steg der Seitenwand
    lo = m['yb'] + WAND_D + 0.5 + MUTTER[0] / 2.0
    hi = m['ye'] - STEG_D - 0.5 - KOPF[0] / 2.0
    m['yc'] = (lo + hi) / 2.0
    m['yc_spiel'] = (hi - lo) / 2.0
    h = WAND_H / 2.0
    m['reihen'] = [(0.0, h), (h, WAND_H)]
    m['eck_z'] = [z0 + a * (z1 - z0) for z0, z1 in m['reihen'] for a in SCHRAUBEN_REIHE]
    # Teilung der Seitenwand (eine Platte je Reihe, solange sie auf den A1 passt)
    laenge = m['ye'] - m['y0']
    n = max(1, int(math.ceil(laenge / BAURAUM - 1e-9)))
    m['seite_y'] = [m['y0'] + laenge * i / n for i in range(n + 1)]
    # Rahmen
    m['ecke_unten'] = (ECKE_X, RAHMEN_UNTEN + ECKE_R)
    m['ecke_oben'] = (ECKE_X, RAHMEN_OBEN - ECKE_R)
    m['innen_unten'] = RAHMEN_UNTEN + (RAHMEN_X - RAHMEN_X_INNEN)
    m['innen_oben'] = RAHMEN_OBEN - (RAHMEN_X - RAHMEN_X_INNEN)
    # Klemme: Backen bis xg, Außenwand xi … xw, Rückplatte als Flansch bis zur Stegkante
    m['xg'] = RAHMEN_X - KLEMME_GRIFF
    m['xw'] = m['xi'] + KLEMME_D
    m['yv'] = -RAHMEN_T - KLEMME_SPIEL                # vordere Backe innen
    m['r_schacht'] = ECKE_R - KLEMME_GRIFF            # Rand des Eckschachts über der Rundung
    m['x_schacht'] = ECKE_X - KLEMME_D                # Innenwand des Eckschachts
    # Kanal
    m['x_box'] = RAHMEN_X + BOX_ABSTAND
    m['y_box'] = KABEL_Y - BOX_LOCH[0]                # Vorderkante der Box
    leisten = [m['y_box'] + c for c in BOX_LEISTEN[0]]
    m['leisten'] = [(c - BOX_LEISTEN[1] / 2.0, c + BOX_LEISTEN[1] / 2.0) for c in leisten]
    m['haube_y'] = (m['leisten'][0][1] + 1.0, m['leisten'][0][1] + 1.0 + HAUBE[3])   # 1 mm hinter der vorderen Leiste
    m['kanal_start'] = ZUNGE[2]
    m['zunge_ende'] = m['xr'] + 1.6                   # Rampe beginnt hinter dem Flansch der Klemme
    m['kanal_ende'] = m['x_box'] - BOX_LEISTEN[2] - 0.5
    m['x_stoss'] = round((m['kanal_start'] + m['x_box']) / 2.0)
    return m


def schrauben(m):
    """Alle Schrauben: Name, Achse (0/1/2), Auflage des Kopfes (x, y, z), Richtung zur Mutter, Klemmlänge."""
    s = []
    if not WAENDE:
        return s
    for sx in (1, -1):
        seite = 'rechts' if sx > 0 else 'links'
        for z in SCHRAUBEN_KLEMME_UNTEN + SCHRAUBEN_KLEMME_OBEN:
            s.append(('Klemme {} z={:.0f}'.format(seite, z), 1, (sx * m['xs'], m['yk'], z), 1, 2 * KLEMME_D))
        zs = WAND_H / 2.0 - STEG_D
        for y in SCHRAUBEN_SEITE_Y:
            s.append(('Seite {} Reihenstoß y={:.0f}'.format(seite, y), 2, (sx * m['xs'], y, zs), 1, 2 * STEG_D))
        for x in SCHRAUBEN_HINTEN_X:
            s.append(('Rückwand {} Reihenstoß x={:.0f}'.format(seite, x), 2, (sx * x, m['ym'], zs), 1, 2 * STEG_D))
        for z in m['eck_z']:
            s.append(('Ecke {} z={:.0f}'.format(seite, z), 0, (sx * m['xa'], m['yc'], z), -sx, WAND_D + STEG_D))
    for z in m['eck_z']:
        s.append(('Mitte hinten z={:.0f}'.format(z), 0, (STEG_D, m['ym'], z), -1, 2 * STEG_D))
    return s


def schraube_teile(m):
    """Kopf, Schaft und Mutter jeder Schraube als Teile (nur für die Prüfung)."""
    ebene = {0: 'yz', 1: 'xz', 2: 'xy'}
    teile = []
    for name, achse, p, r, griff in schrauben(m):
        e = ebene[achse]
        iu, iv, _ = ACHSEN[e]
        u, v, n = p[iu], p[iv], p[achse]
        kopf = op_kreise(e, n, -r, KOPF[1], [(u, v, KOPF[0])], 'neu', 'Kopf')
        schaft = op_kreise(e, n, r, SCHRAUBE_L, [(u, v, SCHAFT_D)], 'neu', 'Schaft')
        mutter = op_kreise(e, n + r * griff, r, MUTTER[1], [(u, v, MUTTER[0])], 'neu', 'Mutter')
        for teil, op in (('Kopf', kopf), ('Schaft', schaft), ('Mutter', mutter)):
            op['box'] = op_box(op)
            teile.append({'name': '{} ({})'.format(name, teil), 'ops': [op], 'art': 'schraube'})
    return teile


# =============================================================================
# Teile
# =============================================================================

def seitenwand(m, sx, reihe, y0, y1):
    """Platte der Seitenwand: Haut innen bei x = ±xi, Stege außen, Schlitze, Löcher für die Schrauben."""
    z0, z1 = m['reihen'][reihe]
    zm = (z0 + z1) / 2.0
    S = STEG_D
    ops = [op_prisma('yz', sx * m['xi'], sx, WAND_D, [rechteck(y0, y1, z0, z1)], 'neu', 'Haut')]
    innen = [rechteck(y0 + S, y1 - S, z0 + S, zm - S / 2.0), rechteck(y0 + S, y1 - S, zm + S / 2.0, z1 - S)]
    ops.append(op_prisma('yz', sx * m['xa'], sx, STEG_H, [rechteck(y0, y1, z0, z1)], 'dazu', 'Stege', innen))
    if SICHTSCHLITZE:
        ua, ub = max(y0, m['y0']) + S + SCHLITZ_RAND, min(y1, m['yb']) - SCHLITZ_RAND
        if y1 < m['ye'] - 1e-6:
            ub = y1 - S - SCHLITZ_RAND
        felder = [(z0 + S + SCHLITZ_RAND, zm - S / 2.0 - SCHLITZ_RAND), (zm + S / 2.0 + SCHLITZ_RAND, z1 - S - SCHLITZ_RAND)]
        polys = schlitze(ua, ub, felder)
        if polys:
            ops.append(op_prisma('yz', sx * m['xi'], sx, WAND_D + 1.0, polys, 'weg', 'Sichtschlitze'))
    # Schrauben zur Klemme im vorderen Steg
    if abs(y0 - m['y0']) < 1e-6:
        zs = [z for z in SCHRAUBEN_KLEMME_UNTEN + SCHRAUBEN_KLEMME_OBEN if z0 < z < z1]
        if zs:
            ops.append(op_kreise('xz', m['y0'] - 0.5, 1, S + 1.0, [(sx * m['xs'], z, LOCH_D) for z in zs], 'weg',
                                 'Loecher_Klemme'))
    # senkrechte Schrauben im Stoß der Reihen, oben Löcher für ein späteres Dach
    ys = [y for y in SCHRAUBEN_SEITE_Y if y0 + S + 4 < y < y1 - S - 4]
    if ys:
        kreise = [(sx * m['xs'], y, LOCH_D) for y in ys]
        ops.append(op_kreise('xy', z1 - S - 0.5, 1, S + 1.0, kreise, 'weg', 'Loecher_oben'))
        if reihe > 0:
            ops.append(op_kreise('xy', z0 - 0.5, 1, S + 1.0, kreise, 'weg', 'Loecher_unten'))
    # Eckschrauben durch die Haut hinter der Rückwand
    if y1 > m['yc'] + 5:
        zs = [z for z in m['eck_z'] if z0 < z < z1]
        ops.append(op_kreise('yz', sx * (m['xi'] - 0.5), sx, WAND_D + 1.0, [(m['yc'], z, LOCH_D) for z in zs], 'weg',
                             'Loecher_Ecke'))
    return ops


def rueckwand(m, sx, reihe):
    """Platte der Rückwand von der Mitte (x = 0) bis an die Seitenwand (x = ±xi), Stege nach hinten."""
    z0, z1 = m['reihen'][reihe]
    zm = (z0 + z1) / 2.0
    S, xi = STEG_D, m['xi']
    xa, xb = sorted((0.0, sx * xi))
    ops = [op_prisma('xz', m['yb'], 1, WAND_D, [rechteck(xa, xb, z0, z1)], 'neu', 'Haut')]
    innen = [rechteck(xa + S, xb - S, z0 + S, zm - S / 2.0), rechteck(xa + S, xb - S, zm + S / 2.0, z1 - S)]
    ops.append(op_prisma('xz', m['yb'] + WAND_D, 1, STEG_H, [rechteck(xa, xb, z0, z1)], 'dazu', 'Stege', innen))
    if SICHTSCHLITZE:
        felder = [(z0 + S + SCHLITZ_RAND, zm - S / 2.0 - SCHLITZ_RAND), (zm + S / 2.0 + SCHLITZ_RAND, z1 - S - SCHLITZ_RAND)]
        polys = schlitze(xa + S + SCHLITZ_RAND, xb - S - SCHLITZ_RAND, felder)
        ops.append(op_prisma('xz', m['yb'], 1, WAND_D + 1.0, polys, 'weg', 'Sichtschlitze'))
    kreise = [(sx * x, m['ym'], LOCH_D) for x in SCHRAUBEN_HINTEN_X]
    ops.append(op_kreise('xy', z1 - S - 0.5, 1, S + 1.0, kreise, 'weg', 'Loecher_oben'))
    if reihe > 0:
        ops.append(op_kreise('xy', z0 - 0.5, 1, S + 1.0, kreise, 'weg', 'Loecher_unten'))
    zs = [z for z in m['eck_z'] if z0 < z < z1]
    ops.append(op_kreise('yz', -sx * 0.5, sx, S + 1.0, [(m['ym'], z, LOCH_D) for z in zs], 'weg', 'Loecher_Mitte'))
    ops.append(op_kreise('yz', sx * (xi - S - 0.5), sx, S + 1.0, [(m['yc'], z, LOCH_D) for z in zs], 'weg',
                         'Loecher_Ecke'))
    return ops


def schlitze(ua, ub, felder):
    """Senkrechte Schlitze in den Feldern zwischen ua und ub (Reihen je Feld so, dass jeder höchstens SCHLITZ_L lang ist)."""
    polys = []
    teil = SCHLITZ_B + SCHLITZ_STEG
    n = int((ub - ua + SCHLITZ_STEG) // teil)
    if n < 1:
        return polys
    u_start = (ua + ub) / 2.0 - (n * teil - SCHLITZ_STEG) / 2.0 + SCHLITZ_B / 2.0
    for va, vb in felder:
        reihen = max(1, int(math.ceil((vb - va + SCHLITZ_STEG) / (SCHLITZ_L + SCHLITZ_STEG) - 1e-9)))
        lang = (vb - va - (reihen - 1) * SCHLITZ_STEG) / reihen
        if lang < SCHLITZ_B:
            continue
        for r in range(reihen):
            v = va + lang / 2.0 + r * (lang + SCHLITZ_STEG)
            for i in range(n):
                polys.append(schlitz(u_start + i * teil, v, SCHLITZ_B, lang, SCHLITZ_FASE))
    return polys


def klemme_profil(m, sx, flansch=True):
    """Querschnitt (x, y) der Klemme: vordere Backe, Außenwand, hintere Backe, mit Flansch bis zur Stegkante der Wand."""
    xg, xi, xw, xr = m['xg'], m['xi'], m['xw'], m['xr']
    yv, yk, y0 = m['yv'], m['yk'], m['y0']
    if flansch:
        pts = [(xg, yv - KLEMME_D), (xw, yv - KLEMME_D), (xw, yk), (xr, yk), (xr, y0), (xg, y0), (xg, yk), (xi, yk),
               (xi, yv), (xg, yv)]
    else:
        pts = [(xg, yv - KLEMME_D), (xw, yv - KLEMME_D), (xw, y0), (xg, y0), (xg, yk), (xi, yk), (xi, yv), (xg, yv)]
    return [(sx * x, y) for x, y in pts]


def klemme_unten(m, sx, mit_schlitz, adapter=False):
    """Untere Klemme mit Eckschacht. adapter=True: Eckadapter ohne Wand, ohne Flansch und Löcher, mit Kabelbinderführung."""
    cx, cz = m['ecke_unten']
    r = m['r_schacht']
    xs = m['x_schacht']
    ops = [op_prisma('xy', 0.0, 1, KLEMME_UNTEN_H, [klemme_profil(m, sx, not adapter)], 'neu', 'Profil')]
    # Eckschacht: vordere und hintere Platte unter der Rundung bis zur Innenwand, unten bis zum Boden
    platte = [(xs, 0.0), (m['xg'], 0.0)] + bogen(cx, cz, r, 0.0, -90.0, 12) + [(ECKE_X, SCHACHT_INNEN_H),
                                                                              (xs, SCHACHT_INNEN_H)]
    platte = [(sx * x, z) for x, z in platte]
    ops.append(op_prisma('xz', m['yv'] - KLEMME_D, 1, KLEMME_D, [platte], 'dazu', 'Schacht_vorn'))
    ops.append(op_prisma('xz', m['yk'], 1, KLEMME_D, [platte], 'dazu', 'Schacht_hinten'))
    ops.append(op_quader(sx * xs, sx * ECKE_X, m['yv'], m['yk'], 0.0, SCHACHT_INNEN_H, 'dazu', 'Schacht_innen'))
    if mit_schlitz:
        b, h = KLEMME_SCHLITZ
        poly = [(KABEL_Y - b / 2, -1.0), (KABEL_Y + b / 2, -1.0), (KABEL_Y + b / 2, h), (KABEL_Y, h + b / 2),
                (KABEL_Y - b / 2, h)]
        ops.append(op_prisma('yz', sx * (m['xi'] - 0.5), sx, KLEMME_D + 1.0, [poly], 'weg', 'Kabelschlitz'))
    if adapter:
        # Führung für den Kabelbinder: zwei Leisten außen an der Außenwand, unten 45° (druckt aufrecht ohne Stützen)
        luecke, zm = KABELBINDER
        h, a = FUEHRUNG
        y_a, y_b = m['yv'] - KLEMME_D, m['y0']
        for z0 in (zm - luecke / 2.0 - h, zm + luecke / 2.0):
            prof = [(m['xw'], z0 - a), (m['xw'] + a, z0), (m['xw'] + a, z0 + h), (m['xw'], z0 + h)]
            ops.append(op_prisma('xz', y_a, 1, y_b - y_a, [[(sx * x, z) for x, z in prof]], 'dazu', 'Fuehrung'))
    else:
        ops.append(op_kreise('xz', m['yk'] - 0.5, 1, KLEMME_D + 1.0,
                             [(sx * m['xs'], z, LOCH_D) for z in SCHRAUBEN_KLEMME_UNTEN], 'weg', 'Loecher'))
    return ops


def klemme_oben(m, sx):
    z0, z1 = KLEMME_OBEN
    return [op_prisma('xy', z0, 1, z1 - z0, [klemme_profil(m, sx)], 'neu', 'Profil'),
            op_kreise('xz', m['yk'] - 0.5, 1, KLEMME_D + 1.0,
                      [(sx * m['xs'], z, LOCH_D) for z in SCHRAUBEN_KLEMME_OBEN], 'weg', 'Loecher')]


def kanal_profil(sk=1):
    b0, b1, h = KANAL
    yk = KABEL_Y
    return [(yk - b0 / 2, 0.0), (yk + b0 / 2, 0.0), (yk + b1 / 2, h), (yk - b1 / 2, h)]


def kanal_nut(x0, x1):
    b, h = KANAL_NUT
    return op_prisma('yz', x0, 1, x1 - x0, [rechteck(KABEL_Y - b / 2, KABEL_Y + b / 2, -1.0, h)], 'weg', 'Nut')


def schwalbe_pts(xs, spiel):
    hals, kopf, lang, _ = SCHWALBE
    yk = KABEL_Y
    n, k, c = hals / 2.0 + spiel, kopf / 2.0 + spiel, spiel
    return [(xs - 1.0, yk - n), (xs, yk - n), (xs + lang + c, yk - k), (xs + lang + c, yk + k), (xs, yk + n),
            (xs - 1.0, yk + n)]


def kanal_1(m, sx):
    """Zunge durch den Schlitz der Klemme, dann Rampenprofil bis zum Stoß mit Schwalbenschwanz."""
    b, h, x0 = ZUNGE
    yk = KABEL_Y
    xz, xs = m['zunge_ende'], m['x_stoss']
    lang = SCHWALBE[2]
    zunge = [(yk - b / 2, 0.0), (yk + b / 2, 0.0), (yk + b / 2, h - 2.0), (yk + b / 2 - 2.0, h),
             (yk - b / 2 + 2.0, h), (yk - b / 2, h - 2.0)]
    ops = [op_prisma('yz', sx * x0, sx, xz - x0, [zunge], 'neu', 'Zunge'),
           op_prisma('yz', sx * xz, sx, xs + lang - xz, [kanal_profil()], 'dazu', 'Rampe')]
    hb = KANAL[0] / 2.0 + 1.0
    hals, kopf = SCHWALBE[0] / 2.0, SCHWALBE[1] / 2.0
    links = [(xs, yk - hb), (xs + lang + 1, yk - hb), (xs + lang + 1, yk - kopf), (xs + lang, yk - kopf), (xs, yk - hals)]
    rechts = [(xs, yk + hals), (xs + lang, yk + kopf), (xs + lang + 1, yk + kopf), (xs + lang + 1, yk + hb), (xs, yk + hb)]
    ops.append(op_prisma('xy', -1.0, 1, KANAL[2] + 2.0, [[(sx * x, y) for x, y in p] for p in (links, rechts)], 'weg',
                         'Schwalbe'))
    ops.append(nut_op(sx, x0 - 1.0, xs + lang + 1.0))
    return ops


def nut_op(sx, x0, x1):
    op = kanal_nut(x0, x1)
    op['lage'] = sx * x0
    op['richtung'] = sx
    return op


def kanal_2(m, sx):
    """Rampenprofil vom Stoß bis vor die Leisten der Box, Haube mit Hohlraum bis zum Loch der Box."""
    xs, xe, xb = m['x_stoss'], m['kanal_ende'], m['x_box']
    lang, hoch, wand, _ = HAUBE
    ya, yb = m['haube_y']
    ops = [op_prisma('yz', sx * xs, sx, xe - xs, [kanal_profil()], 'neu', 'Rampe')]
    sockel = schwalbe_pts(xs, SCHWALBE[3])
    ops.append(op_prisma('xy', -1.0, 1, KANAL[2] + 2.0, [[(sx * x, y) for x, y in sockel]], 'weg', 'Schwalbe'))
    steig_x = hoch - KANAL[2]                         # 45°: so lang wie hoch
    haube = [(xb - lang, 0.0), (xb, 0.0), (xb, hoch), (xb - lang + steig_x, hoch), (xb - lang, KANAL[2])]
    ops.append(op_prisma('xz', ya, 1, yb - ya, [[(sx * x, z) for x, z in haube]], 'dazu', 'Haube'))
    d = wand * math.sqrt(2.0)                          # Dach des Hohlraums parallel zur Schräge
    z_top = hoch - wand
    x_nut = xb - lang + KANAL_NUT[1] + d - KANAL[2]
    x_top = xb - lang + z_top + d - KANAL[2]
    hohl = [(x_nut, -1.0), (xb + 1.0, -1.0), (xb + 1.0, z_top), (x_top, z_top), (x_nut, KANAL_NUT[1])]
    ops.append(op_prisma('xz', KABEL_Y - HAUBE_HOHL_B / 2.0, 1, HAUBE_HOHL_B, [[(sx * x, z) for x, z in hohl]], 'weg',
                         'Hohlraum'))
    ops.append(nut_op(sx, xs - 1.0, x_nut + 1.0))
    return ops


def rund_rechteck(x0, x1, z0, z1, r, n=8):
    pts = []
    for (cx, cz), a0 in (((x1 - r, z0 + r), -90.0), ((x1 - r, z1 - r), 0.0), ((x0 + r, z1 - r), 90.0),
                         ((x0 + r, z0 + r), 180.0)):
        pts += bogen(cx, cz, r, a0, a0 + 90.0, n)
    return pts


def ref_rahmen(m):
    """Spulenrahmen mit Muffen und Laschen (nur Ansicht und Prüfung)."""
    d = RAHMEN_X - RAHMEN_X_INNEN
    aussen = rund_rechteck(-RAHMEN_X, RAHMEN_X, RAHMEN_UNTEN, RAHMEN_OBEN, ECKE_R)
    innen = rund_rechteck(-RAHMEN_X_INNEN, RAHMEN_X_INNEN, RAHMEN_UNTEN + d, RAHMEN_OBEN - d, ECKE_R_INNEN)
    ops = [op_prisma('xz', -RAHMEN_T, 1, RAHMEN_T, [aussen], 'neu', 'REF_Rahmen', [innen])]
    be, bf = MUFFE
    za = RAHMEN_STOSS
    muffen = []
    for sx in (1, -1):
        muffen.append([(sx * RAHMEN_X, za - bf - be), (sx * (RAHMEN_X + be), za - bf), (sx * (RAHMEN_X + be), za + bf),
                       (sx * RAHMEN_X, za + bf + be)])
    for z, s in ((RAHMEN_UNTEN, -1), (RAHMEN_OBEN, 1)):
        muffen.append([(-bf - be, z), (bf + be, z), (bf, z + s * be), (-bf, z + s * be)])
        xl, le, hl = LASCHE
        for sx in (1, -1):
            muffen.append([(sx * (xl - hl - le), z), (sx * (xl + hl + le), z), (sx * (xl + hl), z + s * le),
                           (sx * (xl - hl), z + s * le)])
    for i, p in enumerate(muffen):
        ops.append(op_prisma('xz', -RAHMEN_T, 1, RAHMEN_T, [p], 'dazu', 'Muffe_{}'.format(i)))
    return ops


def ref_standfuss(m, sx):
    """Standfuß (vereinfacht): Steg auf dem Boden und zwei Backen bis unter den Rahmen."""
    dicke, halb, frei, backe = FUSS
    yc = -RAHMEN_T / 2.0
    x0, x1 = sorted((sx * (LASCHE[0] - dicke / 2), sx * (LASCHE[0] + dicke / 2)))
    ops = [op_quader(x0, x1, yc - halb, yc + halb, 0.0, frei, 'neu', 'Fuss')]
    for y0, y1 in ((-RAHMEN_T - 0.2 - backe, -RAHMEN_T - 0.2), (0.2, 0.2 + backe)):
        ops.append(op_quader(x0, x1, y0, y1, frei, RAHMEN_UNTEN - 0.3, 'dazu', 'Backe'))
    return ops


def ref_box(m, sx):
    bx, by, bh = BOX
    xb, yb = m['x_box'], m['y_box']
    x0, x1 = sorted((sx * xb, sx * (xb + bx)))
    ops = [op_quader(x0, x1, yb, yb + by, 0.0, bh, 'neu', 'REF_Box')]
    for ya, ye in m['leisten']:
        l0, l1 = sorted((sx * (xb - BOX_LEISTEN[2]), sx * xb))
        ops.append(op_quader(l0, l1, ya, ye, 0.0, bh, 'dazu', 'Leiste'))
    ops.append(op_kreise('yz', sx * (xb - BOX_LEISTEN[2] - 1.0), sx, BOX_LEISTEN[2] + 4.0,
                         [(KABEL_Y, BOX_LOCH[1], BOX_LOCH[2])], 'weg', 'Loch'))
    return ops


def ref_sockel(m):
    b, t, h, ab = SOCKEL
    r = b / 2.0
    pts = bogen(0.0, ab + r, r, 180.0, 360.0, 16) + [(r, ab + t), (-r, ab + t)]
    return [op_prisma('xy', 0.0, 1, h, [pts], 'neu', 'REF_Napfsockel')]


def teile(m=None):
    """Alle Teile in Bauordnung: Name -> {'ops', 'art' ('druck'/'ref'), 'druck' (Hinweis)}."""
    m = m or masse()
    t = {}

    def neu(name, ops, art='druck', druck=''):
        for op in ops:
            op['box'] = op_box(op)
        t[name] = {'name': name, 'ops': ops, 'art': art, 'druck': druck}

    neu('REF_Rahmen', ref_rahmen(m), 'ref')
    neu('REF_Standfuss_links', ref_standfuss(m, -1), 'ref')
    neu('REF_Standfuss_rechts', ref_standfuss(m, 1), 'ref')
    neu('REF_Box', ref_box(m, KABEL_SEITE), 'ref')
    neu('REF_Napfsockel', ref_sockel(m), 'ref')
    for sx in ((1, -1) if WAENDE else ()):
        seite = 'rechts' if sx > 0 else 'links'
        ys = m['seite_y']
        for reihe, rn in ((0, 'unten'), (1, 'oben')):
            for i in range(len(ys) - 1):
                teil = '' if len(ys) == 2 else '_{}'.format(i + 1)
                neu('Wand_{}_seite{}_{}'.format(seite, teil, rn), seitenwand(m, sx, reihe, ys[i], ys[i + 1]),
                    druck='flach, Innenseite aufs Bett')
            neu('Wand_{}_hinten_{}'.format(seite, rn), rueckwand(m, sx, reihe), druck='flach, Innenseite aufs Bett')
        neu('Rahmenklemme_{}_unten'.format(seite), klemme_unten(m, sx, sx == KABEL_SEITE), druck='aufrecht')
        neu('Rahmenklemme_{}_oben'.format(seite), klemme_oben(m, sx), druck='aufrecht')
    if not WAENDE:
        neu('Eckadapter_{}'.format('rechts' if KABEL_SEITE > 0 else 'links'), klemme_unten(m, KABEL_SEITE, True, True),
            druck='aufrecht')
    neu('Kabelkanal_1', kanal_1(m, KABEL_SEITE), druck='flach, Unterseite aufs Bett')
    neu('Kabelkanal_2', kanal_2(m, KABEL_SEITE), druck='flach, Unterseite aufs Bett')
    return t


# =============================================================================
# Prüfung ohne Fusion
# =============================================================================

def rahmen_aus_spulenhalterung():
    """Maße aus cad/Spulenhalterung/Spulenhalterung.py (None, wenn das Skript nicht daneben liegt)."""
    pfad = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'Spulenhalterung', 'Spulenhalterung.py')
    if not os.path.exists(pfad):
        return None
    import importlib.util
    spec = importlib.util.spec_from_file_location('spulenhalterung_masse', pfad)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    p = mod.abgeleitete_masse()
    o = p['oben']
    unten = p['foot_drop'] + p['lug_extra']
    return {
        'RAHMEN_X': p['hx_out'], 'RAHMEN_X_INNEN': p['hx_in'], 'RAHMEN_T': p['H_total'], 'RAHMEN_UNTEN': unten,
        'RAHMEN_STOSS': unten + p['hy_out'], 'RAHMEN_OBEN': unten + p['hy_out'] + o['hy_out'], 'ECKE_X': p['cx'],
        'ECKE_R': p['r_frame_out'], 'ECKE_R_INNEN': p['r_frame_in'], 'MUFFE': (p['boss_extra'], p['boss_flat']),
        'LASCHE': (p['s_foot_x'], p['lug_extra'], p['lug_flat'] / 2.0),
        'FUSS': (p['foot_thick'], p['foot_span'] / 2.0, p['foot_drop'], p['jaw_wall']),
        'ECKE_OBEN_Z': unten + p['hy_out'] + o['cy'], 'ECKE_UNTEN_Z': unten + p['hy_out'] - p['cy'],
    }


def ueberschneidungen(a, b, schritt=1.0, max_punkte=400000):
    """Punkte (Gitter), die in beiden Teilen liegen. Gibt (Anzahl, ein Beispielpunkt) zurück."""
    ba, bb = teil_box(a), teil_box(b)
    lo = [max(ba[i][0], bb[i][0]) for i in range(3)]
    hi = [min(ba[i][1], bb[i][1]) for i in range(3)]
    if any(hi[i] - lo[i] < 0.2 for i in range(3)):
        return 0, None
    s = schritt
    while True:
        n = [max(1, int((hi[i] - lo[i]) / s)) for i in range(3)]
        if n[0] * n[1] * n[2] <= max_punkte:
            break
        s *= 1.25
    anzahl, beispiel = 0, None
    for i in range(n[0]):
        x = lo[0] + (i + 0.5) * (hi[0] - lo[0]) / n[0]
        for j in range(n[1]):
            y = lo[1] + (j + 0.5) * (hi[1] - lo[1]) / n[1]
            for k in range(n[2]):
                z = lo[2] + (k + 0.5) * (hi[2] - lo[2]) / n[2]
                p = (x, y, z)
                if im_teil(a, p) and im_teil(b, p):
                    anzahl += 1
                    beispiel = beispiel or p
    return anzahl, beispiel


def schneidet(vorher, op, schritt=0.5):
    """Trifft der Schnitt `op` Material der Ops davor? Prüft Punkte in jedem Polygon und Kreis des Schnitts."""
    teil = {'ops': vorher}
    iu, iv, inn = ACHSEN[op['ebene']]
    lo, hi = n_bereich(op)
    stuecke = [(p, None) for p in op['polygone']] + [(None, k) for k in op['kreise']]
    for poly, kreis in stuecke:
        if poly:
            (u0, u1), (v0, v1) = (min(p[0] for p in poly), max(p[0] for p in poly)), (min(p[1] for p in poly),
                                                                                    max(p[1] for p in poly))
        else:
            (u0, u1), (v0, v1) = (kreis[0] - kreis[2] / 2, kreis[0] + kreis[2] / 2), (kreis[1] - kreis[2] / 2,
                                                                                    kreis[1] + kreis[2] / 2)
        nu, nv, nn = (max(2, int((b - a) / schritt)) for a, b in ((u0, u1), (v0, v1), (lo, hi)))
        nu, nv, nn = min(nu, 60), min(nv, 60), min(nn, 30)
        getroffen = False
        for i in range(nu):
            u = u0 + (i + 0.5) * (u1 - u0) / nu
            for j in range(nv):
                v = v0 + (j + 0.5) * (v1 - v0) / nv
                if poly and not im_polygon(u, v, poly, 0):
                    continue
                if kreis and math.hypot(u - kreis[0], v - kreis[1]) > kreis[2] / 2:
                    continue
                for k in range(nn):
                    p = [0.0, 0.0, 0.0]
                    p[iu], p[iv], p[inn] = u, v, lo + (k + 0.5) * (hi - lo) / nn
                    if im_teil(teil, p):
                        getroffen = True
                        break
                if getroffen:
                    break
            if getroffen:
                break
        if not getroffen:
            return False
    return True


def zuleitung(m):
    """Geschätzte Länge der Zuleitung vom Austritt an der Ecke durch Schacht, Kanal und Haube bis ins Loch."""
    cx, cz = m['ecke_unten']
    a = math.radians(ZULEITUNG_AUSTRITT)
    xa, za = cx + ECKE_R * math.sin(a), cz - ECKE_R * math.cos(a)
    hoch, wand = HAUBE[1], HAUBE[2]
    x_auf = m['x_box'] - HAUBE[0] + KANAL[2]           # dort beginnt die Leitung in der Haube zu steigen
    l = za + (x_auf - xa) + math.hypot(m['x_box'] - x_auf, BOX_LOCH[1])
    gerade = math.hypot(m['x_box'] - xa, za - BOX_LOCH[1])
    return l, gerade, (xa, za)


def pruefen(mit_kollision=True):
    """Prüft Maße und Überschneidungen. Gibt (Berichtszeilen, Fehlerzeilen) zurück."""
    m = masse()
    t = teile(m)
    zeilen, fehler = [], []
    S = STEG_D

    sh = rahmen_aus_spulenhalterung()
    if sh is None:
        zeilen.append('Spulenhalterung.py nicht gefunden, Rahmenmaße nicht nachgerechnet')
    else:
        eigen = {'RAHMEN_X': RAHMEN_X, 'RAHMEN_X_INNEN': RAHMEN_X_INNEN, 'RAHMEN_T': RAHMEN_T,
                 'RAHMEN_UNTEN': RAHMEN_UNTEN, 'RAHMEN_STOSS': RAHMEN_STOSS, 'RAHMEN_OBEN': RAHMEN_OBEN,
                 'ECKE_X': ECKE_X, 'ECKE_R': ECKE_R, 'ECKE_R_INNEN': ECKE_R_INNEN, 'MUFFE': MUFFE, 'LASCHE': LASCHE,
                 'FUSS': FUSS, 'ECKE_OBEN_Z': m['ecke_oben'][1], 'ECKE_UNTEN_Z': m['ecke_unten'][1]}
        for k, v in sh.items():
            a = v if isinstance(v, tuple) else (v,)
            b = eigen[k] if isinstance(eigen[k], tuple) else (eigen[k],)
            if any(abs(x - y) > 0.01 for x, y in zip(a, b)):
                fehler.append('{} = {} passt nicht zur Spulenhalterung ({})'.format(k, eigen[k], v))
        zeilen.append('Rahmenmaße wie Spulenhalterung Rev. 5 (Außenseite ±{:.1f}, Tiefe {:.0f}, unten {:.1f}, oben {:.1f} mm)'
                      .format(RAHMEN_X, RAHMEN_T, RAHMEN_UNTEN, RAHMEN_OBEN))

    # Gang und Wände
    b, tiefe, _, ab = SOCKEL
    fx = LASCHE[0] - FUSS[0] / 2.0
    if b / 2.0 + 1.0 > fx:
        fehler.append('Napfsockel ({:.0f} breit) passt nicht zwischen die Standfüße ({:.1f})'.format(b, 2 * fx))
    if WAENDE:
        zeilen.append('Gang innen {:.1f} mm breit (lichter Durchgang des Rahmens {:.0f}), {:.0f} mm tief hinter dem '
                      'Rahmen, Wände {:.0f} mm hoch (Rahmen {:.1f})'.format(2 * m['xi'], 2 * RAHMEN_X_INNEN, GANG_TIEFE,
                                                                           WAND_H, RAHMEN_OBEN))
        if ab + tiefe > GANG_TIEFE - 5.0:
            fehler.append('Napfsockel reicht bis {:.0f} mm, Rückwand bei {:.0f}'.format(ab + tiefe, GANG_TIEFE))
        zeilen.append('  Napfsockel {:.0f} x {:.0f} mm passt zwischen die Standfüße (je {:.1f} mm Luft), hinten {:.0f} mm '
                      'frei'.format(b, tiefe, fx - b / 2.0, GANG_TIEFE - ab - tiefe))
        if m['yc_spiel'] < 0:
            fehler.append('Eckschraube: Kopf und Mutter passen nicht (STEG_H erhöhen)')
        if WAND_H > RAHMEN_OBEN + 20 or WAND_H < RAHMEN_OBEN:
            fehler.append('WAND_H {:.0f} passt nicht zur Rahmenoberkante {:.1f}'.format(WAND_H, RAHMEN_OBEN))
    else:
        zeilen.append('Ohne Wände (WAENDE = False): Eckadapter und Kabelkanal')

    # Klemmen (Spiele unter 1 mm sieht die Rasterprüfung unten nicht sicher, deshalb hier direkt)
    for name, wert in (('KLEMME_SPIEL', KLEMME_SPIEL), ('WAND_LUFT', WAND_LUFT)):
        if wert < 0.2:
            fehler.append('{} = {} ist zu knapp (mindestens 0,2 mm)'.format(name, wert))
    if m['xg'] <= RAHMEN_X_INNEN + 1.0:
        fehler.append('Backen der Klemme reichen bis in den Durchgang')
    za, ze = m['ecke_unten'][1], m['ecke_oben'][1]
    muffe = (RAHMEN_STOSS - MUFFE[1] - MUFFE[0], RAHMEN_STOSS + MUFFE[1] + MUFFE[0])
    for name, (k0, k1) in (('unten', (za, KLEMME_UNTEN_H)), ('oben', KLEMME_OBEN)):
        if k1 > muffe[0] - 2 and k0 < muffe[1] + 2:
            fehler.append('Klemme {} reicht an die Verbindermuffe ({:.1f}–{:.1f})'.format(name, *muffe))
        if k1 > ze + 0.01 or k0 < za - 0.01:
            fehler.append('Klemme {} reicht über den geraden Schenkel hinaus ({:.0f}–{:.0f})'.format(name, za, ze))
    if SCHACHT_INNEN_H > RAHMEN_UNTEN - 2.0:
        fehler.append('Innenwand des Eckschachts reicht an die Rahmenunterkante')
    if m['x_schacht'] < LASCHE[0] + LASCHE[2] + LASCHE[1] + 2.0:
        fehler.append('Eckschacht reicht an die Lasche des Standfußes')
    if WAENDE:
        zeilen.append('Klemmen: Backen {:.1f} mm über den Rahmenflächen (Profil {:.1f}), Spiel {:.1f} mm; unten 0–{:.0f} '
                      'mm mit Eckschacht bis x = ±{:.1f}, oben {:.0f}–{:.0f} mm (Muffe {:.0f}–{:.0f} bleibt frei)'.format(
                          KLEMME_GRIFF, RAHMEN_X - RAHMEN_X_INNEN, KLEMME_SPIEL, KLEMME_UNTEN_H, m['x_schacht'],
                          KLEMME_OBEN[0], KLEMME_OBEN[1], muffe[0], muffe[1]))
    else:
        luecke, zm = KABELBINDER
        h_f, a_f = FUEHRUNG
        if zm - luecke / 2.0 < za + 3.0 or zm + luecke / 2.0 + h_f > KLEMME_UNTEN_H - 1.0:
            fehler.append('Kabelbinder bei {:.0f} mm liegt nicht am geraden Schenkel ({:.0f}–{:.0f})'.format(
                zm, za, KLEMME_UNTEN_H))
        # Schlinge: Außenwand, beide Backen außen, um die Kanten an die Innenseite des Schenkels
        schlinge = (2 * (m['xw'] + a_f - m['xg']) + 2 * math.hypot(m['xg'] - RAHMEN_X_INNEN, KLEMME_D + KLEMME_SPIEL)
                    + RAHMEN_T + (m['y0'] - m['yv'] + KLEMME_D))
        anschlag = m['zunge_ende'] - m['xw']
        zeilen.append('Eckadapter: umfasst den Schenkel vorn, außen und hinten (Backen {:.1f} mm über den Flächen, Spiel '
                      '{:.1f} mm), unten 0–{:.0f} mm mit Eckschacht bis x = {:.1f}, Schlitz {:.0f} x {:.0f} mm für die '
                      'Zunge'.format(KLEMME_GRIFF, KLEMME_SPIEL, KLEMME_UNTEN_H, KABEL_SEITE * m['x_schacht'],
                                     KLEMME_SCHLITZ[0], KLEMME_SCHLITZ[1]))
        zeilen.append('  Kabelbinder (bis {:.1f} mm breit) bei {:.0f} mm um Adapter und Schenkel, Schlinge ca. {:.0f} mm: '
                      'Kabelbinder ab 150 mm Länge'.format(luecke - 0.4, zm, schlinge))
        zeilen.append('  Kanal bis zum Anschlag (Rampe an der Außenwand) eingeschoben: Zunge {:.0f} mm tiefer als im '
                      'Modell, Box dann {:.0f} mm neben dem Rahmen'.format(anschlag, BOX_ABSTAND - anschlag))

    # Kanal
    b, h = KLEMME_SCHLITZ
    if ZUNGE[0] + 1.0 > b or ZUNGE[1] + 1.0 > h:
        fehler.append('Zunge passt nicht durch den Schlitz der Klemme')
    if abs(KABEL_Y) - b / 2.0 < RAHMEN_T * 0 + 0.5 or abs(KABEL_Y) + b / 2.0 > RAHMEN_T - 0.5:
        fehler.append('Kabelschlitz reicht in die Backen der Klemme')
    ya, yb = m['haube_y']
    if ya - m['leisten'][0][1] < 1.0 or m['leisten'][1][0] - yb < 1.0:
        fehler.append('Haube passt nicht zwischen die Leisten der Box')
    if not (ya + HAUBE[2] <= KABEL_Y - HAUBE_HOHL_B / 2.0 and KABEL_Y + HAUBE_HOHL_B / 2.0 <= yb - HAUBE[2]):
        fehler.append('Hohlraum der Haube liegt nicht in der Haube')
    if BOX_LOCH[1] + BOX_LOCH[2] / 2.0 > HAUBE[1] - HAUBE[2] - 1.0:
        fehler.append('Loch der Box liegt höher als der Hohlraum der Haube')
    l1 = m['x_stoss'] + SCHWALBE[2] - ZUNGE[2]
    l2 = m['x_box'] - m['x_stoss']
    l_leitung, l_gerade, austritt = zuleitung(m)
    zeilen.append('Kabelkanal: Box {:.0f} mm neben dem Rahmen, Kabelkanal_1 {:.0f} mm, Kabelkanal_2 {:.0f} mm (mit Haube), '
                  'Leitung in der Mitte der Rahmentiefe (y = {:.0f})'.format(BOX_ABSTAND, l1, l2, KABEL_Y))
    zeilen.append('  Zuleitung im Kanal ca. {:.0f} mm vom Austritt an der Ecke (angenommen bei x = {:.0f}, z = {:.0f}) bis '
                  'ins Loch der Box, gespannt ohne Kanal {:.0f} mm'.format(l_leitung, austritt[0], austritt[1], l_gerade))
    zeilen.append('  Box: Vorderkante bei y = {:.0f} (Loch Ø {:.0f} {:.0f} mm dahinter, {:.0f} mm hoch, auf der Kanalmitte), '
                  'Haube {:.0f} mm breit zwischen den Leisten'.format(m['y_box'], BOX_LOCH[2], BOX_LOCH[0], BOX_LOCH[1],
                                                                       HAUBE[3]))

    # Bauraum und Masse
    gesamt = 0.0
    zeilen.append('Druckteile (PETG, Masse geschätzt):')
    for name, teil in t.items():
        if teil['art'] != 'druck':
            continue
        box = teil_box(teil)
        mass = sorted(b[1] - b[0] for b in box)
        if mass[2] > BAURAUM:
            fehler.append('{} passt nicht auf den A1: {:.1f} x {:.1f} x {:.1f} mm'.format(name, *mass[::-1]))
        g = teil_volumen(teil) * PETG_DICHTE
        gesamt += g
        zeilen.append('  {}: {:.1f} x {:.1f} x {:.1f} mm, ca. {:.0f} g, {}'.format(name, mass[2], mass[1], mass[0], g,
                                                                               teil['druck']))
    zeilen.append('  zusammen ca. {:.0f} g PETG'.format(gesamt))
    s = schrauben(m)
    if s:
        zeilen.append('Schrauben: {} x {} mit Mutter (Klemme–Wand {}, Reihenstoß {}, Ecke {}, Mitte hinten {})'.format(
            len(s), SCHRAUBE, sum(1 for x in s if x[0].startswith('Klemme')),
            sum(1 for x in s if 'Reihenstoß' in x[0]), sum(1 for x in s if x[0].startswith('Ecke')),
            sum(1 for x in s if x[0].startswith('Mitte'))))

    # Volumen nicht zusammenhängend? 'dazu'-Ops müssen das Vorhandene berühren
    for name, teil in t.items():
        boxen = []
        for op in teil['ops']:
            if op['op'] == 'neu':
                boxen.append(op['box'])
            elif op['op'] == 'dazu':
                if not any(all(op['box'][i][0] <= b[i][1] + 1e-6 and b[i][0] <= op['box'][i][1] + 1e-6
                               for i in range(3)) for b in boxen):
                    fehler.append('{}: {} berührt den Körper nicht'.format(name, op['name']))
                boxen.append(op['box'])

    # Jeder Schnitt muss Material treffen (in Fusion bricht ein Schnitt ins Leere ab)
    for name, teil in t.items():
        for i, op in enumerate(teil['ops']):
            if op['op'] == 'weg' and not schneidet(teil['ops'][:i], op):
                fehler.append('{}: {} schneidet kein Material'.format(name, op['name']))

    if mit_kollision:
        stuecke = list(t.values()) + schraube_teile(m)
        geprueft = 0
        for i, a in enumerate(stuecke):
            for b in stuecke[i + 1:]:
                if a['art'] != 'druck' and b['art'] != 'druck':
                    continue
                if a['art'] == 'schraube' and b['art'] == 'schraube':
                    continue
                anzahl, p = ueberschneidungen(a, b)
                geprueft += 1
                if anzahl:
                    fehler.append('Überschneidung {} / {}: {} Punkte, z. B. bei ({:.1f}, {:.1f}, {:.1f})'.format(
                        a['name'], b['name'], anzahl, *p))
        if not WAENDE:
            # Kanal bis zum Anschlag eingeschoben (0,3 mm vor der Außenwand): darf den Adapter nicht schneiden
            adapter = [te for n, te in t.items() if n.startswith('Eckadapter_')][0]
            dx = -KABEL_SEITE * (m['zunge_ende'] - m['xw'] - 0.3)
            k1 = {'name': 'Kabelkanal_1 am Anschlag', 'ops': [op_verschoben(op, dx) for op in t['Kabelkanal_1']['ops']]}
            for b in (adapter, t['REF_Rahmen'], t['REF_Standfuss_rechts' if KABEL_SEITE > 0 else 'REF_Standfuss_links']):
                anzahl, p = ueberschneidungen(k1, b)
                geprueft += 1
                if anzahl:
                    fehler.append('Überschneidung {} / {}: {} Punkte, z. B. bei ({:.1f}, {:.1f}, {:.1f})'.format(
                        k1['name'], b['name'], anzahl, *p))
        zeilen.append('Überschneidungen geprüft: {} Paare (Druckteile, Rahmen, Standfüße, Box, Sockel, Köpfe, Schäfte und '
                      'Muttern aller Schrauben), Raster ca. 1 mm'.format(geprueft))
    return zeilen, fehler


# =============================================================================
# Zeichnung ohne Fusion (SVG)
# =============================================================================

FARBEN = {'ref': ('#d0d0d0', '#808080'), 'Wand': ('#9cc3e6', '#1f5f99'), 'Rahmenklemme': ('#f2b36b', '#a35d0f'),
          'Eckadapter': ('#f2b36b', '#a35d0f'),
          'Kabelkanal': ('#8fd18f', '#2e7d32'), 'schraube': ('#e05050', '#802020')}


def farbe(teil):
    if teil['art'] in ('ref', 'schraube'):
        return FARBEN[teil['art']]
    return FARBEN[teil['name'].split('_')[0]]


def _kreuzungen(polys, c, wert):
    """Stellen, an denen die Gerade (Koordinate c = wert) die Ränder der Polygone schneidet (andere Koordinate)."""
    d = 1 - c
    s = []
    for poly in polys:
        for i in range(len(poly)):
            a, b = poly[i - 1], poly[i]
            if (a[c] <= wert < b[c]) or (b[c] <= wert < a[c]):
                t = (wert - a[c]) / (b[c] - a[c])
                s.append(a[d] + t * (b[d] - a[d]))
    return sorted(s)


def op_schnitt(op, achse, wert, h_i, v_i):
    """Schnitt eines Ops mit der Ebene (Koordinate `achse` = wert) als Polygone in (h, v) der Ansicht."""
    iu, iv, inn = ACHSEN[op['ebene']]
    lo, hi = n_bereich(op)
    kreise = [bogen(cu, cv, d / 2.0, 0, 360, 24) for cu, cv, d in op['kreise']]
    if inn == achse:
        if not lo <= wert <= hi:
            return []
        polys = op['polygone'] + op['innen'] + kreise
        return polys if iu == h_i else [[(b, a) for a, b in p] for p in polys]
    c = 0 if achse == iu else 1                       # Index der geschnittenen Koordinate in (u, v)
    entlang = iv if c == 0 else iu
    s = _kreuzungen(op['polygone'] + op['innen'], c, wert)
    paare = [(s[i], s[i + 1]) for i in range(0, len(s) - 1, 2)]
    for cu, cv, d in op['kreise']:
        m, o = (cu, cv) if c == 0 else (cv, cu)
        if abs(wert - m) < d / 2.0:
            h = math.sqrt((d / 2.0) ** 2 - (wert - m) ** 2)
            paare.append((o - h, o + h))
    polys = []
    for a, b in paare:
        r = {entlang: (a, b), inn: (lo, hi)}
        polys.append(rechteck(r[h_i][0], r[h_i][1], r[v_i][0], r[v_i][1]))
    return polys


def zeichnung(pfad):
    """Draufsicht, Ansichten von vorn und rechts, Schnitt durch die Mitte der Rahmentiefe als SVG."""
    m = masse()
    t = teile(m)
    teile_liste = list(t.values()) + schraube_teile(m)
    svg = []

    def ansicht(titel, achsen, bereich, k, ox, oy, nur=None, oben_minus=True, blick=None, schnitt=None, linien=()):
        """achsen: (h, v) als Index. blick = (Achse, Seite des Betrachters) für die Reihenfolge (hinten zuerst).
        schnitt = (Achse, Wert): nur die Schnittflächen zeichnen. linien: [(Punkte in (h, v), Farbe)]."""
        (h0, h1), (v0, v1) = bereich
        h_i, v_i = achsen
        g = ['<g>', '<text x="{:.0f}" y="{:.0f}" font-size="14" font-family="sans-serif" font-weight="bold">{}</text>'
             .format(ox, oy - 8, titel)]
        clip = 'clip{}'.format(len(svg))
        breite, hoehe = (h1 - h0) * k, (v1 - v0) * k
        g.append('<clipPath id="{}"><rect x="{:.1f}" y="{:.1f}" width="{:.1f}" height="{:.1f}"/></clipPath>'.format(
            clip, ox, oy, breite, hoehe))
        g.append('<rect x="{:.1f}" y="{:.1f}" width="{:.1f}" height="{:.1f}" fill="white" stroke="#999"/>'.format(
            ox, oy, breite, hoehe))
        g.append('<g clip-path="url(#{})">'.format(clip))

        def xy(h, v):
            return ox + (h - h0) * k, (oy + (v1 - v) * k) if oben_minus else (oy + (v - v0) * k)

        def pfad_d(polys):
            d = ''
            for poly in polys:
                d += 'M' + ' L'.join('{:.1f},{:.1f}'.format(*xy(a, b)) for a, b in poly) + ' Z '
            return d

        auswahl = [te for te in teile_liste if not nur or nur(te)]
        if blick:
            a, seite = blick
            if seite > 0:
                auswahl.sort(key=lambda te: teil_box(te)[a][1])
            else:
                auswahl.sort(key=lambda te: -teil_box(te)[a][0])
        for teil in auswahl:
            fuell, rand = farbe(teil)
            for op in teil['ops']:
                iu, iv, inn = ACHSEN[op['ebene']]
                in_ebene = {iu, iv} == {h_i, v_i}
                if schnitt:
                    polys = op_schnitt(op, schnitt[0], schnitt[1], h_i, v_i)
                    if not polys:
                        continue
                elif op['op'] == 'weg':
                    if not in_ebene:
                        continue
                    polys = op['polygone'] + [bogen(cu, cv, d / 2.0, 0, 360, 16) for cu, cv, d in op['kreise']]
                    if iu != h_i:
                        polys = [[(b, a) for a, b in p] for p in polys]
                elif in_ebene:
                    polys = op['polygone'] + op['innen'] + [bogen(cu, cv, d / 2.0, 0, 360, 16)
                                                            for cu, cv, d in op['kreise']]
                    if iu != h_i:
                        polys = [[(b, a) for a, b in p] for p in polys]
                else:
                    box = op_box(op)
                    polys = [rechteck(box[h_i][0], box[h_i][1], box[v_i][0], box[v_i][1])]
                if op['op'] == 'weg':
                    g.append('<path d="{}" fill="white" fill-rule="evenodd" stroke="{}" stroke-width="0.4"/>'.format(
                        pfad_d(polys), rand))
                else:
                    g.append('<path d="{}" fill="{}" fill-opacity="0.9" fill-rule="evenodd" stroke="{}" '
                             'stroke-width="0.6"/>'.format(pfad_d(polys), fuell, rand))
        for punkte, farbe_l in linien:
            g.append('<polyline points="{}" fill="none" stroke="{}" stroke-width="2" stroke-dasharray="6,3"/>'.format(
                ' '.join('{:.1f},{:.1f}'.format(*xy(a, b)) for a, b in punkte), farbe_l))
        g.append('</g></g>')
        return g, breite, hoehe

    def text(x, y, s, gr=11):
        svg.append('<text x="{:.0f}" y="{:.0f}" font-size="{}" font-family="sans-serif">{}</text>'.format(x, y, gr, s))

    sx = KABEL_SEITE
    l_leitung, _, (xa, za) = zuleitung(m)
    x_auf = m['x_box'] - HAUBE[0] + KANAL[2]
    leitung_xz = [(sx * xa, za), (sx * xa, 2.0), (sx * x_auf, 2.0), (sx * m['x_box'], BOX_LOCH[1]),
                  (sx * (m['x_box'] + 12), BOX_LOCH[1])]
    leitung_xy = [(sx * xa, KABEL_Y), (sx * (m['x_box'] + 12), KABEL_Y)]
    rot = '#d02020'

    rand = 30
    k1 = 1.1
    xb_ende = m['x_box'] + BOX[0] + 20
    g, b1, h1 = ansicht('Draufsicht (Katze kommt von oben, Leitung rot)', (0, 1), ((-230, xb_ende), (-110, 270)), k1,
                        rand, 50, nur=lambda te: te['art'] != 'schraube' or 'Kopf' in te['name'], oben_minus=False,
                        blick=(2, 1), linien=[(leitung_xy, rot)])
    svg += g
    g, b2, h2 = ansicht('Ansicht von vorn (wie die Katze, Leitung rot)', (0, 2), ((-230, xb_ende), (-5, 430)), k1, rand,
                        50 + h1 + 50, nur=lambda te: te['art'] != 'schraube', blick=(1, -1),
                        linien=[(leitung_xz, rot)])
    svg += g
    oy3 = 50 + h1 + 50 + h2 + 50
    g, b3, h3 = ansicht('Ansicht von rechts (ohne Box)', (1, 2), ((-110, 270), (-5, 430)), k1, rand, oy3,
                        nur=lambda te: te['name'] != 'REF_Box', blick=(0, 1))
    svg += g
    k4 = 2.0
    x4 = rand + b3 + 40
    xs0 = 110.0 if sx > 0 else -(m['x_box'] + 40)
    g, b4, h4 = ansicht('Schnitt in der Mitte der Rahmentiefe (y = {:.0f}), Leitung rot'.format(KABEL_Y), (0, 2),
                        ((xs0, xs0 + m['x_box'] - 70), (-5, 130)), k4 * 0.62, x4, oy3,
                        nur=lambda te: te['art'] != 'schraube', schnitt=(1, KABEL_Y), linien=[(leitung_xz, rot)])
    svg += g
    zeilen = ['Rahmen grau, {} orange, Kanal grün, Box rechts.'.format('Klemmen' if WAENDE else 'Eckadapter'),
              'Die Leitung kommt aus der Rundung der Ecke, fällt im',
              'Eckschacht auf den Boden, läuft unter der Zunge durch den',
              'Schlitz der Klemme in die Nut unter dem Kanal und steigt',
              'in der Haube zum Loch Ø {:.0f} in der Box ({:.0f} mm hoch).'.format(BOX_LOCH[2], BOX_LOCH[1]),
              'Länge im Kanal ca. {:.0f} mm (Austritt angenommen).'.format(l_leitung)]
    for i, z in enumerate(zeilen):
        text(x4, oy3 + h4 + 22 + 16 * i, z, 12)
    breite = max(rand + b1, x4 + b4) + rand
    hoehe = oy3 + max(h3, h4 + 22 + 16 * len(zeilen)) + rand
    kopf = ['<svg xmlns="http://www.w3.org/2000/svg" width="{:.0f}" height="{:.0f}" viewBox="0 0 {:.0f} {:.0f}">'.format(
        breite, hoehe, breite, hoehe), '<rect width="100%" height="100%" fill="white"/>',
        '<text x="{}" y="22" font-size="15" font-family="sans-serif">{} Rev. {}: {}, Box {:.0f} mm neben dem Rahmen '
        '(Maßstab {} px/mm)</text>'.format(
            rand, SKRIPT_NAME, REVISION,
            'Gang {:.0f} x {:.0f} mm, Wände {:.0f} mm hoch'.format(2 * m['xi'], GANG_TIEFE, WAND_H) if WAENDE
            else 'Eckadapter und Kabelkanal, ohne Wände', BOX_ABSTAND, k1)]
    with open(pfad, 'w', encoding='utf-8') as f:
        f.write('\n'.join(kopf + svg + ['</svg>', '']))


# =============================================================================
# Fusion
# =============================================================================

def mm(val_mm):
    """mm -> cm (interne Fusion-Einheit)."""
    return float(val_mm) * 0.1


if adsk is not None:
    NEU = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
    DAZU = adsk.fusion.FeatureOperations.JoinFeatureOperation
    WEG = adsk.fusion.FeatureOperations.CutFeatureOperation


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


def pt_sketch(sketch, x_mm, y_mm, z_mm=0.0):
    """Transformiert einen 3D-Punkt (in Komponenten-mm) in den lokalen Skizzenraum."""
    return sketch.modelToSketchSpace(adsk.core.Point3D.create(mm(x_mm), mm(y_mm), mm(z_mm)))


def add_closed_polygon(sketch, pts_3d_mm):
    """Zeichnet einen geschlossenen Polygonzug mit verketteten Endpunkten."""
    lines = sketch.sketchCurves.sketchLines
    s_pts = [pt_sketch(sketch, p[0], p[1], p[2]) for p in pts_3d_mm]
    first_line = lines.addByTwoPoints(s_pts[0], s_pts[1])
    prev_pt = first_line.endSketchPoint
    for i in range(2, len(s_pts)):
        seg = lines.addByTwoPoints(prev_pt, s_pts[i])
        prev_pt = seg.endSketchPoint
    lines.addByTwoPoints(prev_pt, first_line.startSketchPoint)


def plane_at_coord(comp, base_plane, axis_idx, target_mm):
    """Erzeugt eine Konstruktionsebene exakt bei Koordinate `target_mm` (selbstprüfend)."""
    if abs(target_mm) < 1e-6:
        return base_plane
    planes = comp.constructionPlanes
    pi = planes.createInput()
    pi.setByOffset(base_plane, adsk.core.ValueInput.createByReal(mm(target_mm)))
    pl = planes.add(pi)
    orig = pl.geometry.origin
    ist = (orig.x, orig.y, orig.z)[axis_idx]
    if abs(ist - mm(target_mm)) > 1e-4:
        pl.deleteMe()
        pi2 = planes.createInput()
        pi2.setByOffset(base_plane, adsk.core.ValueInput.createByReal(mm(-target_mm)))
        pl = planes.add(pi2)
    return pl


def extrude_sketch(comp, sketch, dir_vec, distance_mm, operation, body_name=None, auswahl=None):
    """Extrudiert die geschlossenen Profile einer Skizze (alle oder die mit auswahl(profil)) entlang `dir_vec`."""
    profs = adsk.core.ObjectCollection.create()
    for i in range(sketch.profiles.count):
        pr = sketch.profiles.item(i)
        if auswahl is None or auswahl(pr):
            profs.add(pr)
    if profs.count == 0:
        raise RuntimeError("Skizze '{}' enthält kein passendes geschlossenes Profil.".format(sketch.name))

    p0 = sketch.sketchToModelSpace(adsk.core.Point3D.create(0, 0, 0))
    p1 = sketch.sketchToModelSpace(adsk.core.Point3D.create(0, 0, 1))
    normal = p0.vectorTo(p1)
    ext_dir = (
        adsk.fusion.ExtentDirections.PositiveExtentDirection
        if normal.dotProduct(dir_vec) >= 0.0
        else adsk.fusion.ExtentDirections.NegativeExtentDirection
    )
    ext_feats = comp.features.extrudeFeatures
    ext_input = ext_feats.createInput(profs, operation)
    dist_def = adsk.fusion.DistanceExtentDefinition.create(adsk.core.ValueInput.createByReal(mm(distance_mm)))
    ext_input.setOneSideExtent(dist_def, ext_dir)
    if operation in (DAZU, WEG) and comp.bRepBodies.count > 0:
        try:
            ext_input.participantBodies = [comp.bRepBodies.item(i) for i in range(comp.bRepBodies.count)]
        except Exception:
            pass
    feat = ext_feats.add(ext_input)
    if operation == NEU and body_name and feat.bodies.count > 0:
        feat.bodies.item(0).name = body_name
    return feat


EBENE_FUSION = {'xy': ('xYConstructionPlane', 2), 'xz': ('xZConstructionPlane', 1), 'yz': ('yZConstructionPlane', 0)}


def op_bauen(comp, op, nummer, ebenen, koerper_name):
    """Führt einen Op in Fusion aus: Skizze auf der (zwischengespeicherten) Ebene, Polygone/Kreise, Extrusion."""
    attr, achse = EBENE_FUSION[op['ebene']]
    schluessel = (op['ebene'], round(op['lage'], 4))
    if schluessel not in ebenen:
        ebenen[schluessel] = plane_at_coord(comp, getattr(comp, attr), achse, op['lage'])
    sk = comp.sketches.add(ebenen[schluessel])
    sk.name = '{:02d}_{}'.format(nummer, op['name'])
    sk.isComputeDeferred = True
    iu, iv, inn = ACHSEN[op['ebene']]

    def punkt(u, v):
        p = [0.0, 0.0, 0.0]
        p[iu], p[iv], p[inn] = u, v, op['lage']
        return p

    for poly in op['polygone'] + op['innen']:
        add_closed_polygon(sk, [punkt(u, v) for u, v in poly])
    kreise = sk.sketchCurves.sketchCircles
    for cu, cv, d in op['kreise']:
        kreise.addByCenterRadius(pt_sketch(sk, *punkt(cu, cv)), mm(d / 2.0))
    sk.isComputeDeferred = False
    richtung = [0.0, 0.0, 0.0]
    richtung[inn] = float(op['richtung'])
    auswahl = (lambda pr: pr.profileLoops.count > 1) if op['innen'] else None
    art = {'neu': NEU, 'dazu': DAZU, 'weg': WEG}[op['op']]
    name = koerper_name if op['op'] == 'neu' and koerper_name else (op['name'] if op['op'] == 'neu' else None)
    return extrude_sketch(comp, sk, adsk.core.Vector3D.create(*richtung), op['tiefe'], art, name, auswahl)


def hinweise(m, t):
    if not WAENDE:
        luecke, zm = KABELBINDER
        anschlag = m['zunge_ende'] - m['xw']
        return [
            'Drucken (PETG, 0,2 mm, ohne Stützen): Eckadapter aufrecht (Grundfläche unten), Kabelkanal_1 und _2 flach mit '
            'der Unterseite aufs Bett. REF_-Teile nicht drucken. Für die Leitwände WAENDE = True setzen.',
            'Anbringen: Die Zuleitung, die aus der Ecke kommt, flach auf den Boden legen. Den Eckadapter von außen über '
            'die untere Ecke schieben, bis er den senkrechten Schenkel vorn, außen und hinten umfasst und die Ecke im '
            'Schacht steckt; der Schlitz unten in der Außenwand geht über die Leitung.',
            'Festmachen: einen Kabelbinder aus Nylon (ohne Metallzunge, ab 150 mm lang, bis {:.1f} mm breit) bei {:.0f} mm '
            'Höhe zwischen den beiden Leisten an der Außenwand um Adapter und Schenkel legen, Verschluss außen an der '
            'Außenwand, festziehen, Ende bündig abschneiden. Innen liegt er flach an der Innenseite des Schenkels.'.format(
                luecke - 0.4, zm),
            'Kabelkanal: Leitung in die Nut unter Kabelkanal_1 legen, den Kanal mit der Zunge voran durch den Schlitz '
            'schieben, bis die Rampe an der Außenwand anliegt (Anschlag, {:.0f} mm tiefer als im Modell). Kabelkanal_2 mit '
            'dem Schwalbenschwanz einhängen, die Box an die Haube schieben (dann ca. {:.0f} mm neben dem Rahmen), Loch '
            'der Box auf der Kanalmitte.'.format(anschlag, BOX_ABSTAND - anschlag),
            'Der Adapter ist aus Kunststoff und ohne Metall, er verstimmt die Spule nicht. Nach dem Anbringen mit dem '
            'Testchip prüfen, ob noch gelesen wird (docs/06).',
        ]
    s = schrauben(m)
    seiten = [n for n in t if n.startswith('Wand_')]
    return [
        'Drucken (PETG, 0,2 mm, ohne Stützen): {} Wandplatten flach mit der glatten Innenseite aufs Bett (Stege oben), '
        '4 Rahmenklemmen aufrecht (Grundfläche unten), Kabelkanal_1 und _2 flach mit der Unterseite aufs Bett. '
        'REF_-Teile nicht drucken. Zuerst Rahmenklemme_rechts_oben drucken (klein) und auf den senkrechten Schenkel '
        'schieben: Sie soll ohne Wackeln sitzen und sich ohne Kraft schieben lassen, sonst KLEMME_SPIEL ändern.'.format(
            len(seiten)),
        'Schrauben: {} x {} mit Mutter, metallfrei (kein Stahl in Spulennähe). Löcher Ø {:.1f} mm.'.format(
            len(s), SCHRAUBE, LOCH_D),
        'Zusammenbau je Seite: untere und obere Platte an den Stegen des Reihenstoßes verschrauben (Kopf unten), '
        'Rückwand an die Seitenwand (Ecke: Kopf außen an der Seitenwand, Mutter hinter der Rückwand), dann die '
        'Klemmen an den vorderen Steg (Kopf vorn an der Klemme).',
        'Aufstellen: Rahmen hinstellen. Rechte Wand von rechts heranschieben, bis die Klemmen den Schenkel vorn, außen '
        'und hinten umfassen; vorher die Zuleitung, die aus der Ecke kommt, flach auf den Boden legen, der Schlitz '
        'unten in der unteren Klemme geht über sie. Dann die linke Wand, hinten in der Mitte verschrauben.',
        'Kabelkanal: Kabelkanal_1 mit der Zunge voran durch den Schlitz in den Eckschacht schieben, die Leitung liegt '
        'dabei in der Nut unter dem Kanal. Kabelkanal_2 mit dem Schwalbenschwanz einhängen. Box so hinstellen, dass ihre '
        'Vorderkante {:.0f} mm vor der Kanalmitte liegt (Loch Ø {:.0f} auf der Kanalmitte) und die Haube zwischen den '
        'beiden Leisten an der Seitenwand anliegt; mit doppelseitigem Klebeband fixieren.'.format(BOX_LOCH[0], BOX_LOCH[2]),
        'Box: {:.0f} mm von der Rahmenaußenseite bis zur Seitenwand der Box (BOX_ABSTAND), Loch in der Box {:.0f} mm '
        'hinter der Vorderkante und {:.0f} mm hoch (gemessen). Der Weg der Zuleitung durch Schacht, Kanal und Haube ist '
        'ca. {:.0f} mm. Steht die Box anders, BOX_ABSTAND ändern und nur die Kabelkanäle neu drucken.'.format(
            BOX_ABSTAND, BOX_LOCH[0], BOX_LOCH[1], zuleitung(m)[0]),
        'Napf: Napfsockel direkt hinter den Rahmen zwischen die Standfüße stellen, dann liegt der Nacken beim Fressen '
        'nah an der Spulenebene. Dach vorbereitet: Löcher in den oberen Stegen für spätere Halter.',
        'Nach dem Aufbau die Reichweite mit dem Testchip im Rahmen nachmessen (docs/06): Die Wände sind aus Kunststoff '
        'und sollten nichts verstimmen, die Box mit Akku steht weiter neben dem Rahmen.',
    ]


def run(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface

        zeilen, fehler = pruefen(mit_kollision=False)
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

        m = masse()
        t = teile(m)
        warnungen = []
        komponenten = {}
        for name, teil in t.items():
            occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
            comp = occ.component
            comp.name = name
            ebenen = {}
            for i, op in enumerate(teil['ops']):
                try:
                    op_bauen(comp, op, i + 1, ebenen, name if i == 0 else None)
                except Exception:
                    warnungen.append('! {}: Schritt {} ({}) nicht gelungen'.format(name, i + 1, op['name']))
            komponenten[name] = comp
            if teil['art'] == 'ref':
                try:
                    occ.isLightBulbOn = True
                    comp.opacity = 0.5
                except Exception:
                    pass

        # Materialien über den Standardblock zuweisen
        for comp in komponenten.values():
            for i in range(comp.bRepBodies.count):
                b = comp.bRepBodies.item(i)
                for praefix, mat in MATERIAL_PRAEFIX:
                    if b.name.startswith(praefix) or comp.name.startswith(praefix):
                        material_zuweisen(app, design, b, mat)
                        break

        export_hinweis = []
        if STL_EXPORT:
            os.makedirs(EXPORT_ORDNER, exist_ok=True)
            export_mgr = design.exportManager
            for name, teil in t.items():
                if teil['art'] != 'druck':
                    continue
                pfad = os.path.join(EXPORT_ORDNER, '{}.stl'.format(name))
                opts = export_mgr.createSTLExportOptions(komponenten[name], pfad)
                opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
                export_mgr.execute(opts)
            export_hinweis.append('STL-Dateien exportiert nach: {} (im Slicer auf die Druckfläche legen)'.format(EXPORT_ORDNER))

        app.activeViewport.fit()
        validierungs_bericht(app, design, ui, warnungen + zeilen + [''] + hinweise(m, t) + export_hinweis)

    except:
        if ui:
            ui.messageBox('Skript fehlgeschlagen:\n{}'.format(traceback.format_exc()))


if __name__ == '__main__' and adsk is None:
    z, f = pruefen(mit_kollision='--schnell' not in sys.argv)
    if '--zeichnung' in sys.argv:
        ziel = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ansichten.svg')
        zeichnung(ziel)
        z.append('Zeichnung geschrieben: {}'.format(ziel))
    print('\n'.join(z))
    print('\n'.join('FEHLER: ' + x for x in f) if f else 'Prüfung bestanden')
    sys.exit(1 if f else 0)
