# Messstativ.py – Halter mit Höhenskala für die Chipdosen (Rev. 1, 24.12.2026)
#
# Wunsch des Entwicklers (24.12.2026): "ich brauche eine möglichkeit die dosen zu fixieren und sie dabei
# vertikal verschieben zu können zum testen mit messskala". Das Stativ hält eine geschlossene Chipdose
# (cad/Chipdosen, unverändert) und lässt sie auf einer Säule senkrecht verschieben. Die Skala zeigt die
# Höhe der Chipmitte über dem Tisch oder dem Fallenboden. Komplett gedruckt (PETG), ohne Schrauben und
# ohne Metall, weil Metall neben der Antenne die Messung verfälscht.
#
#   Ansicht von vorn (x nach rechts, z nach oben, der Betrachter sieht Skala und Dose von vorn)
#
#          |     |  Säule 240 mm, Skala 14 bis 200 mm
#          | 120 |
#        +-|     |-+__
#        | | 110 | |  ----____ Arm         +-------------+
#        | |     | |  Schieber ----____(o)-| [ 2x12  + ] |  Halter mit geschlossener Chipdose, das
#        +-|     |-+_________-----         +-------------+  Kreuz auf dem Deckel = Chipmitte = Zapfenachse
#          | 100 |  <- Ablesen an der Unterkante des Schiebers: Höhe der Chipmitte (hier ca. 104 mm)
#          |     |
#     +----+     |
#     +----------+
#   ================   Fuß; seine Vorderkante liegt 80 mm hinter der Chipmitte
#
# Fünf Druckteile, alle ohne Stützen:
#   Saeule        Säule mit Balken (ein L), liegend gedruckt, Skala oben und graviert.
#   Fuss          Platte mit Schlitz. Der Balken wird bis zum Tisch hineingedrückt (Klemmrippen), deshalb
#                 steht die Säule selbst auf dem Tisch und die Skala zählt ab der Standfläche.
#   Schieber      umgreift die Säule von hinten, zwei Lippen unter 45° vorn. Eine Blattfeder in der Rückwand
#                 drückt die Säule in die Lippen: kein Spiel, und die Reibung hält jede Höhe (ohne Klemme).
#                 Am Arm sitzt ein zwölfkantiger Zapfen.
#   Halter_2x12,  Taschen für die beiden Dosen. Die Dose wird längs bis zum Anschlag eingeschoben, eine
#   Halter_1_4x8  Blattfeder drückt sie gegen zwei Lippen, die über den Deckelrand greifen: Der Deckel kann
#                 nicht aufgehen. Kreuz und Schrift bleiben frei, die Öse steht heraus (daran wieder
#                 herausziehen). Hinten zwei federnde Backen für den Zapfen.
#
# Winkel: Der Zapfen hat zwölf Kanten, der Halter lässt sich in 30°-Schritten aufstecken (0° = Chip
# waagerecht vom Stativ weg, 30° geneigt, 90° = Chip senkrecht). Die Zapfenachse geht genau durch die
# Chipmitte, die Höhe an der Skala stimmt deshalb in jeder Stellung und für beide Dosen.
# Der Chip muss längs zur Antennenachse stehen (docs/09): Liegt die Antenne flach, den Halter auf 90°
# stecken, geschlossenes Ende unten. Waagerecht über der Mitte ist das Feld längs zum Chip null, dann
# liest dort keine Antenne. Steht die Antenne (Napfspule in der Falle), 0° und der Arm längs durch den Ring.
#
# Koordinaten: x zur Dose hin, z Höhe über dem Tisch, t nach vorn zum Betrachter. In Fusion ist y = -t
# (z oben, Blick von vorn). Jedes Teil ist eine Liste von Extrusionen (Ops); aus derselben Liste baut
# Fusion, prüft dieses Skript die Maße und erzeugt messstativ_3mf.py die Druckdatei.
#
# Außerhalb von Fusion:
#   python3 cad/Messstativ/Messstativ.py        prüft Maße, Federn, Reibung, Standsicherheit
#   python3 cad/Messstativ/trockenlauf.py       führt run() gegen eine nachgebaute Fusion-API aus
#   python3 cad/Messstativ/messstativ_3mf.py    prüft die Passungen mit Netzen, schreibt die 3MF für
#                                               Bambu Studio (braucht: pip install manifold3d numpy)
#
# Daneben gehört die gleichnamige .manifest-Datei.

import math
import os
import sys
import traceback

try:
    import adsk.core
    import adsk.fusion
except ImportError:            # außerhalb von Fusion: nur Prüfung
    adsk = None

SKRIPT_NAME = 'Messstativ'
REVISION = 1

ANSICHT_HOEHE = 104.0          # Höhe der Chipmitte, in der Schieber und Dose im Modell stehen (mm)

# --- Chipdosen, geschlossen (cad/Chipdosen/Chipdosen.py) -----------------------------------
# x ab dem Griffende (Kerbe), z ab der Unterseite. Außerhalb von Fusion vergleicht pruefen() diese Werte
# mit Chipdosen.py: Ändert sich dort etwas, passt der Halter nicht mehr.
DOSEN = [
    {'name': '2x12', 'text': '2x12', 'l': 32.8, 'b': 20.3, 'h': 6.0, 'r': 3.0, 'chip_x': 13.9, 'chip_z': 2.6,
     'deckel': (2.15, 25.65), 'deckel_b': 16.0, 'oese_x': 29.3, 'oese_d': 3.0, 'chip_d': 2.0, 'chip_l': 12.0},
    {'name': '1_4x8', 'text': '1,4x8', 'l': 28.8, 'b': 20.3, 'h': 5.4, 'r': 3.0, 'chip_x': 11.9, 'chip_z': 2.3,
     'deckel': (2.15, 21.65), 'deckel_b': 16.0, 'oese_x': 25.3, 'oese_d': 3.0, 'chip_d': 1.4, 'chip_l': 8.0},
]
SCHRIFT_OBEN = 6.55            # so weit reicht die Schrift auf dem Dosendeckel von der Mitte (TEXT_Y + TEXT_H/2)

# --- Säule mit Skala ------------------------------------------------------------------------
SAEULE_H = 240.0               # passt unter das Dach der Kastenfalle (innen 249 mm) und auf den A1
SAEULE_B = 28.0                # Breite hinten
SAEULE_D = 12.0                # Dicke (t = 0 hinten bis 12 vorn)
SAEULE_FASE = 4.0              # vordere Kanten 45°, daran führen die Lippen des Schiebers
SAEULE_KANTE = 0.5             # hintere Kanten gebrochen (Elefantenfuß)
SAEULE_EINLAUF = 3.0           # Fase oben hinten: Die Feder des Schiebers läuft darüber auf die Säule
BALKEN_H = 14.0                # Balken unten, zugleich unterer Anschlag des Schiebers
BALKEN_X0 = -72.0              # hinteres Ende
BALKEN_KANTE = 0.6             # untere Kanten gebrochen: kein Elefantenfuß auf dem Tisch

SKALA_VON, SKALA_BIS = 14, 200
SKALA_TEILUNG, SKALA_ZAHL = 2, 10          # Strich alle 2 mm, langer Strich mit Zahl alle 10 mm
STRICH_B = 0.7                 # Strichbreite; die Strichmitte ist die Höhe
STRICH_KURZ, STRICH_LANG = 4.0, 6.5
GRAVUR_T = 0.6                 # Tiefe aller Gravuren (3 Schichten)
ZAHL_H, ZAHL_B, ZAHL_S = 5.6, 3.2, 0.8     # Ziffern: Höhe, Breite, Strich
ZAHL_LUECKE = 0.9
ZAHL_ABSTAND = 1.4             # zwischen langem Strich und Zahl

# --- Fuß --------------------------------------------------------------------------------------
FUSS_X = (-82.0, 20.0)         # hinten, vorn; hinten so kurz, dass das Stativ in die flach liegende Napfspule passt
FUSS_B = 100.0                 # quer, mittig zur Chipebene
FUSS_D = 5.0
FUSS_R = 8.0                   # Ecken (weniger Verzug)
SCHLITZ_SPIEL = 0.15           # je Seite zwischen Balken und Schlitz
SCHLITZ_ENDE = 0.4             # Luft an beiden Enden des Balkens
SCHLITZ_FASE = 0.6             # Fase 45° unten am Schlitz (Elefantenfuß des Fußes)
WANGE_D = 3.0                  # Wände um den Balken, so hoch wie er
KLEMM_D = 1.0                  # Klemmrippen (halbe Zylinder an den Schlitzwänden)
KLEMM_PRESS = 0.10             # so weit drücken sie je Seite in den Balken
KLEMM_X = (-65.0, -6.0)
KLEMM_Z = ((1.0, 3.5), (11.0, 13.5))       # unten und oben, damit die Säule nicht seitlich kippelt

# --- Schieber mit Arm und Zapfen ---------------------------------------------------------------
SCHIEBER_H = 46.0
SCHIEBER_WAND = 3.4            # seitlich
SCHIEBER_RUECKEN = 3.0         # Rückwand (liegt beim Druck auf dem Bett)
LUFT_HINTEN = 0.5              # zwischen Säule und Rückwand, wenn die Säule in den Lippen liegt
LUFT_SEITE = 0.3               # je Seite
LIPPE_STUMPF = 0.4             # Lippenspitze gekappt (sonst messerscharf)
FEDER_B, FEDER_D = 12.0, 1.8   # Zunge in der Rückwand
FEDER_WURZEL, FEDER_NOCKE, FEDER_SPITZE = 42.0, 20.0, 14.0     # Höhen über der Ablesekante
FEDER_SPALT = 1.2              # Schlitz um die Zunge
FEDER_VOR = 0.9                # Vorspannung: so weit drückt die Säule die Nocke zurück
NOCKE_B, NOCKE_L = 10.0, 3.4   # Auflage der Nocke (Flanken 45°)
ARM_X = 100.0                  # Zapfenachse = Chipmitte
ARM_D = 6.0
ARM_Z = (2.0, 40.0)            # Arm am Schieber, über der Ablesekante (unten frei vom Fuß)
NABE_R = 10.0
ZAPFEN_SW = 12.0               # Zwölfkant, Maß über zwei Flächen
ZAPFEN_ENDE_SW = 10.8          # letzter Millimeter dünner (Einführung)
ZAPFEN_LUFT = 0.5              # Zapfen kürzer als die Backen

# --- Halter für die Dosen --------------------------------------------------------------------------
BACKE_L = 12.0                 # so weit stehen die Backen vor (Tiefe der Steckverbindung)
BACKE_INNEN, BACKE_AUSSEN = 5.0, 7.6       # Lage der Backen neben der Achse
BACKE_OBEN = 6.5               # so weit reichen sie über die Achse
TASCHE_SW = 11.8               # Zwölfkant in den Backen: 0,1 mm je Seite enger als der Zapfen
TASCHE_KLEMM = (0.8, 4.3)      # nur dort klemmt er (vorn an den Backen, wo sie federn)
TASCHE_FREI_SW = 12.4          # dahinter mit Luft
TASCHE_EINLAUF_SW = 13.2       # davor weiter (Einführung)
HALTER_RUECKEN = 2.4
HALTER_WAND = 2.4              # seitlich
KANAL_SPIEL = 0.2              # je Seite neben der Dose
LIPPE_D = 2.0
LIPPE_INNEN = 6.7              # die Lippen reichen bis so nah an die Mitte: Schrift und Kreuz bleiben frei
BLATT_D = 1.2                  # Blattfeder hinter der Dose (über die ganze Länge, links angewachsen)
BLATT_LUFT = 1.0               # Federweg dahinter
BLATT_ABSTAND = 0.5            # Luft zwischen Blattfeder und Dose, nur die Nocke berührt
BLATT_ENDE = 9.35              # freies Ende rechts der Mitte
BLATT_NOCKE = (3.0, 6.0)       # Lage der Nocke
BLATT_VOR = 0.6                # Vorspannung
HALTER_UNTEN = 16.3            # vom Zapfen bis zum geschlossenen Ende (bei beiden Haltern gleich)
DOSE_FREI = 5.5                # so weit steht die Dose am offenen Ende heraus (Öse, zum Greifen)
HALTER_EINLAUF = 1.0           # Fase an den Lippen am offenen Ende
LABEL_H, LABEL_B, LABEL_S = 3.6, 2.3, 0.8  # Beschriftung der Halter

# --- Rechenwerte (Annahmen, nicht gemessen) ------------------------------------------------------------
E_PETG = 2000.0                # N/mm², gedruckt
REIBUNG = 0.25                 # PETG auf PETG
PETG_DICHTE = 1.27             # g/cm³
# Anteil vom Vollmaterial, aus einem Probeschnitt mit PrusaSlicer (2 Wände, 15 % Füllung). Der Fuß wird mit 100 %
# gedruckt (in der 3MF eingestellt), sonst kippt das Stativ schon bei der Hälfte der Kraft.
FUELLUNG = {'Saeule': 0.34, 'Fuss': 1.0, 'Schieber': 0.52, 'Halter_': 0.95}
FALLE_HOEHE = 249.0            # innen, Kastenfalle Rev. 42/43
SPULE_INNEN = (369.0, 248.5)   # freie Öffnung im Wickelrahmen der Napfspule (messstativ_3mf.py misst nach)
BAURAUM = 244.0                # A1: 256 mm, je Seite 6 mm Rand

MATERIAL_PRAEFIX = [
    ('Saeule', 'PETG'),
    ('Fuss', 'PETG'),
    ('Schieber', 'PETG'),
    ('Halter_', 'PETG'),
    ('REF_Chipdose_', 'PETG'),
]


# =============================================================================
# Geometrie ohne Fusion: jedes Teil ist eine Folge von Extrusionen (Ops)
# =============================================================================
# Op wie in cad/Leitwaende: Skizze auf einer Ebene parallel zu 'xy', 'xz' oder 'yz' bei der Koordinate
# `lage`, extrudiert in Richtung `richtung` (+1/-1) entlang der Normalen um `tiefe`. `polygone` sind
# geschlossene Polygone in (u, v) der Ebene ('xy': (x, y), 'xz': (x, z), 'yz': (y, z)), `innen` Löcher
# darin (dann wird nur das Profil mit Löchern extrudiert), `kreise` Kreise (u, v, d). `op` ist 'neu',
# 'dazu' oder 'weg'.

ACHSEN = {'xy': (0, 1, 2), 'xz': (0, 2, 1), 'yz': (1, 2, 0)}   # (u, v, Normale) als Index in (x, y, z)


def op_prisma(ebene, lage, richtung, tiefe, polygone, op, name, innen=None):
    return {'ebene': ebene, 'lage': float(lage), 'richtung': richtung, 'tiefe': float(tiefe),
            'polygone': [list(p) for p in polygone], 'innen': [list(p) for p in (innen or [])],
            'kreise': [], 'op': op, 'name': name}


def nach_vorn(t0, t1, polygone_xz, op, name, innen=None):
    """Prisma von t0 bis t1 (zum Betrachter), Polygone in (x, z)."""
    return op_prisma('xz', -t0, -1, t1 - t0, polygone_xz, op, name, innen)


def nach_oben(z0, z1, polygone_xt, op, name):
    """Prisma von z0 bis z1, Polygone in (x, t)."""
    return op_prisma('xy', z0, 1, z1 - z0, [[(x, -t) for x, t in p] for p in polygone_xt], op, name)


def nach_rechts(x0, x1, polygone_tz, op, name):
    """Prisma von x0 bis x1 (zur Dose), Polygone in (t, z)."""
    return op_prisma('yz', x0, 1, x1 - x0, [[(-t, z) for t, z in p] for p in polygone_tz], op, name)


def zylinder(ebene, lage, tiefe, kreise, op, name):
    """Zylinder in +Normalenrichtung, kreise in (u, v, d) der Ebene."""
    return {'ebene': ebene, 'lage': float(lage), 'richtung': 1, 'tiefe': float(tiefe), 'polygone': [],
            'innen': [], 'kreise': [tuple(k) for k in kreise], 'op': op, 'name': name}


def rechteck(u0, u1, v0, v1):
    return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]


def bogen(cu, cv, r, a0, a1, n):
    """Punkte auf einem Kreisbogen von a0 bis a1 (Grad), n Abschnitte, beide Enden enthalten."""
    return [(cu + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cv + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def rundrechteck(u0, u1, v0, v1, r, n=8):
    return (bogen(u1 - r, v0 + r, r, -90, 0, n) + bogen(u1 - r, v1 - r, r, 0, 90, n)
            + bogen(u0 + r, v1 - r, r, 90, 180, n) + bogen(u0 + r, v0 + r, r, 180, 270, n))


def zwoelfkant(cu, cv, sw):
    """Regelmäßiges Zwölfeck mit Flächen bei 0°, 30°, 60° ... und dem Maß sw über zwei Flächen."""
    r = sw / 2.0 / math.cos(math.radians(15))
    return [(cu + r * math.cos(math.radians(15 + 30 * i)), cv + r * math.sin(math.radians(15 + 30 * i)))
            for i in range(12)]


def tangente(px, pz, cx, cz, r, oben):
    """Winkel (Grad) des Berührpunkts der Tangente von P (links vom Kreis) an den Kreis."""
    a = math.degrees(math.atan2(pz - cz, px - cx)) % 360
    b = math.degrees(math.acos(r / math.hypot(px - cx, pz - cz)))
    return a - b if oben else a + b


def n_bereich(op):
    a = op['lage']
    b = a + op['richtung'] * op['tiefe']
    return min(a, b), max(a, b)


def op_box(op):
    """Achsparallele Hülle eines Ops: ((x0, x1), (y0, y1), (z0, z1))."""
    us = [p[0] for poly in op['polygone'] for p in poly]
    vs = [p[1] for poly in op['polygone'] for p in poly]
    for cu, cv, d in op['kreise']:
        us += [cu - d / 2.0, cu + d / 2.0]
        vs += [cv - d / 2.0, cv + d / 2.0]
    iu, iv, inn = ACHSEN[op['ebene']]
    box = [None, None, None]
    box[iu], box[iv], box[inn] = (min(us), max(us)), (min(vs), max(vs)), n_bereich(op)
    return tuple(box)


def flaeche(poly):
    return abs(sum(poly[i][0] * poly[i - 1][1] - poly[i - 1][0] * poly[i][1] for i in range(len(poly)))) / 2.0


def op_volumen(op):
    a = sum(flaeche(p) for p in op['polygone']) - sum(flaeche(p) for p in op['innen'])
    a += sum(math.pi * d * d / 4.0 for _, _, d in op['kreise'])
    return a * op['tiefe']


def im_polygon(u, v, poly):
    drin = False
    j = len(poly) - 1
    for i in range(len(poly)):
        (ui, vi), (uj, vj) = poly[i], poly[j]
        if (vi > v) != (vj > v) and u < (uj - ui) * (v - vi) / (vj - vi) + ui:
            drin = not drin
        j = i
    return drin


def im_op(op, p):
    iu, iv, inn = ACHSEN[op['ebene']]
    u, v, n = p[iu], p[iv], p[inn]
    lo, hi = n_bereich(op)
    if not lo < n < hi:
        return False
    if any(math.hypot(u - cu, v - cv) < d / 2.0 for cu, cv, d in op['kreise']):
        return True
    return (any(im_polygon(u, v, poly) for poly in op['polygone'])
            and not any(im_polygon(u, v, poly) for poly in op['innen']))


def im_teil(teil, p):
    """Liegt p = (x, y, z) im Körper des Teils (alle Ops der Reihe nach)?"""
    drin = False
    for op in teil['ops']:
        if op['op'] == 'weg':
            drin = drin and not im_op(op, p)
        else:
            drin = drin or im_op(op, p)
    return drin


def teil_box(teil):
    boxen = [op_box(op) for op in teil['ops'] if op['op'] != 'weg']
    return tuple((min(b[i][0] for b in boxen), max(b[i][1] for b in boxen)) for i in range(3))


def schwerpunkt(teil, schritt=1.5):
    """(Volumen in cm³, Schwerpunkt) aus einem Punktraster, für Masse und Standsicherheit genau genug."""
    (x0, x1), (y0, y1), (z0, z1) = teil_box(teil)
    n, s = 0, [0.0, 0.0, 0.0]
    nx, ny, nz = (max(1, int(math.ceil((b - a) / schritt))) for a, b in ((x0, x1), (y0, y1), (z0, z1)))
    dx, dy, dz = (x1 - x0) / nx, (y1 - y0) / ny, (z1 - z0) / nz
    for i in range(nx):
        for j in range(ny):
            for k in range(nz):
                p = (x0 + (i + 0.5) * dx, y0 + (j + 0.5) * dy, z0 + (k + 0.5) * dz)
                if im_teil(teil, p):
                    n += 1
                    for a in range(3):
                        s[a] += p[a]
    return n * dx * dy * dz / 1000.0, tuple(v / max(n, 1) for v in s)


# =============================================================================
# Blockschrift: gerade Striche, in Fusion und in der 3MF genau gleich
# =============================================================================

def zeichen(c, h, b, s):
    """Ein Zeichen, links unten bei (0, 0): (Breite, Außenpolygon, [Löcher])."""
    m0, m1 = (h - s) / 2.0, (h + s) / 2.0          # Mittelstrich
    i, o = b - s, h - s                            # innere rechte Kante, unterer Rand des oberen Strichs
    if c == '0':
        return b, rechteck(0, b, 0, h), [rechteck(s, i, s, o)]
    if c == '1':
        f = 1.0                                    # Fähnchen
        return f + s, [(f, 0), (f + s, 0), (f + s, h), (0, h), (0, o), (f, o)], []
    if c == '2':
        return b, [(0, 0), (b, 0), (b, s), (s, s), (s, m0), (b, m0), (b, h), (0, h), (0, o), (i, o), (i, m1),
                   (0, m1)], []
    if c == '3':
        k = 0.25 * b
        return b, [(0, 0), (b, 0), (b, h), (0, h), (0, o), (i, o), (i, m1), (k, m1), (k, m0), (i, m0), (i, s),
                   (0, s)], []
    if c == '4':
        return b, [(i, 0), (b, 0), (b, h), (i, h), (i, m1), (s, m1), (s, h), (0, h), (0, m0), (i, m0)], []
    if c == '5':
        return b, [(0, 0), (b, 0), (b, m1), (s, m1), (s, o), (b, o), (b, h), (0, h), (0, m0), (i, m0), (i, s),
                   (0, s)], []
    if c == '6':
        return b, [(0, 0), (b, 0), (b, m1), (s, m1), (s, o), (b, o), (b, h), (0, h)], [rechteck(s, i, s, m0)]
    if c == '7':
        return b, [(i, 0), (b, 0), (b, h), (0, h), (0, o), (i, o)], []
    if c == '8':
        return b, rechteck(0, b, 0, h), [rechteck(s, i, s, m0), rechteck(s, i, m1, o)]
    if c == '9':
        return b, [(0, 0), (b, 0), (b, h), (0, h), (0, m0), (i, m0), (i, s), (0, s)], [rechteck(s, i, m1, o)]
    if c == 'x':                                   # um 45° gedrehtes Plus, steht auf der Grundlinie
        q = 0.68 * h
        k, a = s / 2.0, q / math.sqrt(2) - s / 2.0
        plus = [(k, k), (a, k), (a, -k), (k, -k), (k, -a), (-k, -a), (-k, -k), (-a, -k), (-a, k), (-k, k), (-k, a),
                (k, a)]
        w = math.sqrt(0.5)
        return q, [(q / 2 + (u - v) * w, q / 2 + (u + v) * w) for u, v in plus], []
    if c == ',':
        return s, [(0, -1.0), (s, 0), (s, s), (0, s)], []
    if c == 'm':
        w, x = 1.6 * b, 0.72 * h
        c0, c1 = (w - s) / 2.0, (w + s) / 2.0
        return w, [(0, 0), (s, 0), (s, x - s), (c0, x - s), (c0, 0), (c1, 0), (c1, x - s), (w - s, x - s),
                   (w - s, 0), (w, 0), (w, x), (0, x)], []
    if c == 'C':
        return b, [(0, 0), (b, 0), (b, s), (s, s), (s, o), (b, o), (b, h), (0, h)], []
    if c == 'H':
        return b, [(0, 0), (s, 0), (s, m0), (i, m0), (i, 0), (b, 0), (b, h), (i, h), (i, m1), (s, m1), (s, h),
                   (0, h)], []
    if c == 'I':
        return s, rechteck(0, s, 0, h), []
    if c == 'P':
        return b, [(0, 0), (s, 0), (s, m0), (b, m0), (b, h), (0, h)], [rechteck(s, i, m1, o)]
    raise ValueError('Zeichen {!r} fehlt in der Blockschrift'.format(c))


def schrift(text, u, v, h, b, s, luecke, mitte=False):
    """Text ab u (oder um u, wenn mitte) mit der Mitte seiner Höhe bei v.
    Gibt (u0, u1, Polygone ohne Loch, Polygone mit Loch, Löcher) zurück."""
    teile, x = [], 0.0
    for c in text:
        if c == ' ':
            x += 0.75 * b
            continue
        breite, aussen, innen = zeichen(c, h, b, s)
        teile.append((x, aussen, innen))
        x += breite + luecke
    breite = x - luecke
    u0 = u - breite / 2.0 if mitte else u
    ohne, mit, loecher = [], [], []
    for x, aussen, innen in teile:
        poly = [(u0 + x + p, v - h / 2.0 + q) for p, q in aussen]
        (mit if innen else ohne).append(poly)
        loecher += [[(u0 + x + p, v - h / 2.0 + q) for p, q in loch] for loch in innen]
    return u0, u0 + breite, ohne, mit, loecher


def gravur(polygone, name, bauen):
    """Ops für eine Gravur: Zeichen ohne und mit Löchern getrennt, denn Fusion wählt die Profile nach der
    Zahl ihrer Schleifen aus. bauen(polygone, name, innen) erzeugt den Op."""
    ohne, mit, loecher = polygone
    ops = []
    if ohne:
        ops.append(bauen(ohne, name, None))
    if mit:
        ops.append(bauen(mit, name + '_Ringe', loecher))
    return ops


# =============================================================================
# Maße
# =============================================================================

def masse():
    """Abgeleitete Lagen (mm). t zählt ab der Rückseite der Säule nach vorn."""
    m = {}
    t0 = -LUFT_HINTEN - SCHIEBER_RUECKEN
    m['rueck'] = (t0, -LUFT_HINTEN)                      # Rückwand des Schiebers
    m['arm'] = (t0, t0 + ARM_D)                          # Arm, vorn liegt der Halter an
    m['skala'] = SAEULE_B / 2.0 - SAEULE_FASE            # halbe Breite der Skalenfläche
    m['innen'] = SAEULE_B / 2.0 + LUFT_SEITE             # Schieber innen
    m['aussen'] = m['innen'] + SCHIEBER_WAND
    # Chipebene vor dem Arm: bei beiden Haltern gleich, der flachere bekommt einen dickeren Rücken
    rest = BACKE_L + HALTER_RUECKEN + BLATT_LUFT + BLATT_D + BLATT_ABSTAND
    m['chip_vor_arm'] = max(rest + d['chip_z'] for d in DOSEN)
    m['chip_t'] = m['arm'][1] + m['chip_vor_arm']
    m['fuss_t'] = (m['chip_t'] - FUSS_B / 2.0, m['chip_t'] + FUSS_B / 2.0)
    m['chip_vor_fuss'] = ARM_X - FUSS_X[1]
    return m


def halter_masse(d, m):
    """Lagen im Halter: s längs der Dose ab ihrem Griffende, w quer, t ab der Vorderseite des Arms."""
    h = {}
    h['boden'] = m['chip_vor_arm'] - d['chip_z']         # Unterseite der Dose (an die Lippen gedrückt)
    b1 = h['boden'] - BLATT_ABSTAND
    h['blatt'] = (b1 - BLATT_D, b1)
    h['rueck'] = (BACKE_L, b1 - BLATT_D - BLATT_LUFT)
    h['lippe'] = (h['boden'] + d['h'], h['boden'] + d['h'] + LIPPE_D)
    h['s'] = (d['chip_x'] - HALTER_UNTEN, d['l'] - DOSE_FREI)      # geschlossenes und offenes Ende
    h['k'] = d['b'] / 2.0 + KANAL_SPIEL                  # halbe Kanalbreite
    h['a'] = h['k'] + HALTER_WAND                        # halbe Außenbreite
    h['nocke'] = BLATT_ABSTAND + BLATT_VOR               # Höhe der Nocke auf der Blattfeder
    return h


# =============================================================================
# Teile
# =============================================================================

def saeule(m):
    b, k = SAEULE_B / 2.0, SAEULE_KANTE
    v = SAEULE_D
    ops = [
        # Balken: läuft unter der Säule durch, steht auf dem Tisch
        nach_rechts(BALKEN_X0, b, [[(BALKEN_KANTE, 0), (v - BALKEN_KANTE, 0), (v, BALKEN_KANTE), (v, BALKEN_H),
                                    (0, BALKEN_H), (0, BALKEN_KANTE)]], 'neu', 'Balken'),
        nach_oben(BALKEN_H - 4.0, SAEULE_H, [[(-b + k, 0), (b - k, 0), (b, k), (b, v - SAEULE_FASE), (m['skala'], v),
                                              (-m['skala'], v), (-b, v - SAEULE_FASE), (-b, k)]], 'dazu', 'Saeule'),
        nach_rechts(-b - 1, b + 1, [[(-0.5, SAEULE_H - SAEULE_EINLAUF - 0.5), (-0.5, SAEULE_H + 0.5),
                                     (SAEULE_EINLAUF + 0.5, SAEULE_H + 0.5)]], 'weg', 'Einlauf_oben'),
    ]
    vorn = lambda poly, name, innen: nach_vorn(v - GRAVUR_T, v + 0.5, poly, 'weg', name, innen)
    links = -m['skala']
    striche = []
    for z in range(SKALA_VON, SKALA_BIS + 1, SKALA_TEILUNG):
        l = STRICH_LANG if z % SKALA_ZAHL == 0 else STRICH_KURZ
        striche.append(rechteck(links - 0.5, links + l, z - STRICH_B / 2.0, z + STRICH_B / 2.0))
    ops.append(vorn(striche, 'Skala_Striche', None))
    alle = [[], [], []]
    texte = [(str(z), links + STRICH_LANG + ZAHL_ABSTAND, z, False)
             for z in range(SKALA_ZAHL * int(math.ceil(SKALA_VON / float(SKALA_ZAHL))), SKALA_BIS + 1, SKALA_ZAHL)]
    texte += [('CHIP', 0.0, 226.0, True), ('mm', 0.0, 216.0, True)]
    for text, u, z, mitte in texte:
        teile_ = schrift(text, u, z, ZAHL_H, ZAHL_B, ZAHL_S, ZAHL_LUECKE, mitte)[2:]
        for liste, neu in zip(alle, teile_):
            liste += neu
    return ops + gravur(alle, 'Skala_Zahlen', vorn)


def fuss(m):
    (x0, x1), (ft0, ft1) = FUSS_X, m['fuss_t']
    sx0, sx1 = BALKEN_X0 - SCHLITZ_ENDE, SAEULE_B / 2.0 + SCHLITZ_ENDE
    st0, st1 = -SCHLITZ_SPIEL, SAEULE_D + SCHLITZ_SPIEL
    w, c, f = WANGE_D, m['chip_t'], SCHLITZ_FASE
    ops = [
        nach_oben(0, FUSS_D, [rundrechteck(x0, x1, ft0, ft1, FUSS_R)], 'neu', 'Platte'),
        nach_oben(FUSS_D - 0.5, BALKEN_H, [rechteck(sx0 - w, sx1 + w, st0 - w, st1 + w)], 'dazu', 'Wangen'),
        nach_oben(-0.5, BALKEN_H + 0.5, [rechteck(sx0, sx1, st0, st1)], 'weg', 'Schlitz'),
        nach_rechts(sx0, sx1, [[(st0 + 0.1, -0.1), (st0 - f - 0.1, -0.1), (st0 + 0.1, f + 0.1)],
                               [(st1 - 0.1, -0.1), (st1 + f + 0.1, -0.1), (st1 - 0.1, f + 0.1)]], 'weg', 'Schlitz_Fase'),
    ]
    # Klemmrippen: halbe Zylinder, die KLEMM_PRESS weit in den Balken reichen
    r = KLEMM_D / 2.0
    for i, (z0, z1) in enumerate(KLEMM_Z):
        kreise = [(x, -t, KLEMM_D) for x in KLEMM_X for t in (KLEMM_PRESS - r, SAEULE_D - KLEMM_PRESS + r)]
        ops.append(zylinder('xy', z0, z1 - z0, kreise, 'dazu', 'Klemmrippen_' + ('unten', 'oben')[i]))
    # Kerbe in der Vorderkante: seitliche Lage der Chipmitte
    ops.append(nach_oben(-0.5, FUSS_D + 0.5, [[(x1 + 0.5, c - 3.0), (x1 + 0.5, c + 3.0), (x1 - 3.0, c)]], 'weg',
                         'Kerbe_Chipmitte'))
    # Pfeil und Schrift: Chip 80 mm vor der Vorderkante
    oben = lambda poly, name, innen: op_prisma('xy', FUSS_D - GRAVUR_T, 1, GRAVUR_T + 0.5, poly, 'weg', name, innen)
    pa, pe, s = 1.0, x1 - 5.0, ZAHL_S / 2.0
    pfeil = [(pa, -c - s), (pe - 4.0, -c - s), (pe - 4.0, -c - 2.8), (pe, -c), (pe - 4.0, -c + 2.8),
             (pe - 4.0, -c + s), (pa, -c + s)]
    text = 'CHIP {:.0f} mm'.format(m['chip_vor_fuss'])
    breite = schrift(text, 0, 0, ZAHL_H, ZAHL_B, ZAHL_S, ZAHL_LUECKE)[1]
    _, _, ohne, mit, innen = schrift(text, pa - 2.5 - breite, -c, ZAHL_H, ZAHL_B, ZAHL_S, ZAHL_LUECKE)
    return ops + gravur((ohne + [pfeil], mit, innen), 'Schrift_Chip', oben)


def schieber(m, z):
    """Schieber mit Ablesekante bei z (= Höhe der Zapfenachse)."""
    (r0, r1), (a0, a1), i, a = m['rueck'], m['arm'], m['innen'], m['aussen']
    v = SAEULE_D
    # Lippen: Innenflächen in der Ebene der Säulenfasen (die Säule liegt dort an)
    summe = SAEULE_B / 2.0 + v - SAEULE_FASE             # x + t auf der Fase
    spitze = m['skala'] + LIPPE_STUMPF
    rechts = [(a - 0.5, r0), (a, r0 + 0.5), (a, v - 1.0), (a - 1.0, v), (spitze, v), (spitze, summe - spitze),
              (i, summe - i), (i, r1)]
    profil = rechts + [(-x, t) for x, t in reversed(rechts)]
    ops = [nach_oben(z, z + SCHIEBER_H, [profil], 'neu', 'Profil')]
    # Arm: Dreieck vom Schieber zur Nabe
    wx = i + 1.0
    z0, z1 = z + ARM_Z[0], z + ARM_Z[1]
    w0, w1 = tangente(wx, z0, ARM_X, z, NABE_R, False) - 360.0, tangente(wx, z1, ARM_X, z, NABE_R, True)
    ops.append(nach_vorn(a0, a1, [[(wx, z0)] + bogen(ARM_X, z, NABE_R, w0, w1, 24) + [(wx, z1)]], 'dazu', 'Arm'))
    # Zapfen, letzter Millimeter dünner
    ze = a1 + BACKE_L - ZAPFEN_LUFT
    ops.append(nach_vorn(a1 - 0.5, ze - 1.0, [zwoelfkant(ARM_X, z, ZAPFEN_SW)], 'dazu', 'Zapfen'))
    ops.append(nach_vorn(ze - 1.5, ze, [zwoelfkant(ARM_X, z, ZAPFEN_ENDE_SW)], 'dazu', 'Zapfen_Ende'))
    # Blattfeder: Zunge mit Schlitz ringsum, innen dünner, mit Nocke
    b, sp = FEDER_B / 2.0, FEDER_SPALT
    zw, zn, zs = z + FEDER_WURZEL, z + FEDER_NOCKE, z + FEDER_SPITZE
    ops.append(nach_vorn(r0 - 0.5, r1 + 0.5, [[(-b - sp, zs - sp), (b + sp, zs - sp), (b + sp, zw), (b, zw), (b, zs),
                                               (-b, zs), (-b, zw), (-b - sp, zw)]], 'weg', 'Feder_Schlitz'))
    f1 = r0 + FEDER_D
    ops.append(nach_vorn(f1, r1 + 0.5, [rechteck(-b - sp, b + sp, zs - sp, zw)], 'weg', 'Feder_Dicke'))
    h, l = FEDER_VOR - f1, NOCKE_L / 2.0
    ops.append(nach_rechts(-NOCKE_B / 2.0, NOCKE_B / 2.0,
                           [[(f1 - 0.3, zn - l - h), (f1, zn - l - h), (FEDER_VOR, zn - l), (FEDER_VOR, zn + l),
                             (f1, zn + l + h), (f1 - 0.3, zn + l + h)]], 'dazu', 'Feder_Nocke'))
    # Pfeile auf den Lippen: abgelesen wird an der Unterkante
    mp = (spitze + a) / 2.0
    ops.append(nach_vorn(v - GRAVUR_T, v + 0.5,
                         [[(s * mp - 2.4, z + 5.6), (s * mp, z + 0.8), (s * mp + 2.4, z + 5.6)] for s in (-1, 1)],
                         'weg', 'Pfeile_Ablesekante'))
    return ops


def halter(d, m, cx, cz, ct):
    """Halter für die Dose d. (cx, cz): Zapfenachse = Chipmitte, ct: Vorderseite des Arms."""
    h = halter_masse(d, m)
    s0, s1 = h['s']
    k, a, li = h['k'], h['a'], LIPPE_INNEN
    (r0, r1), (f0, f1), (l0, l1) = h['rueck'], h['blatt'], h['lippe']
    X = lambda s: cx + s - d['chip_x']                   # s -> x
    Z = lambda w: cz + w
    T = lambda t: ct + t
    ops = [
        # Querschnitt (w, t): Rücken, rechte Wand mit Lippe, Blattfeder (links angewachsen), linke Wand mit Lippe
        nach_rechts(X(s0), X(s1), [[(T(t), Z(w)) for w, t in (
            (-a, r0), (a, r0), (a, l1), (li, l1), (li, l0), (k, l0), (k, r1), (-k, r1), (-k, f0 - 0.6), (-k + 1.0, f0),
            (BLATT_ENDE, f0), (BLATT_ENDE, f1), (-k, f1), (-k, l0), (-li, l0), (-li, l1), (-a, l1))]], 'neu', 'Profil'),
        # Anschlag am geschlossenen Ende, frei von der Blattfeder
        nach_rechts(X(s0), X(0), [rechteck(T(h['boden'] + 0.3), T(l1), Z(-k - 0.2), Z(k + 0.2))], 'dazu', 'Anschlag'),
    ]
    # Nocke auf der Blattfeder: unten 45°, am offenen Ende flacher Einlauf
    n = h['nocke']
    ops.append(op_prisma('xy', Z(BLATT_NOCKE[0]), 1, BLATT_NOCKE[1] - BLATT_NOCKE[0],
                         [[(X(s), -T(t)) for s, t in ((0.8, f1 - 0.3), (0.8, f1), (0.8 + n, f1 + n), (s1 - 5.0, f1 + n),
                                                      (s1 - 0.2, f1), (s1 - 0.2, f1 - 0.3))]], 'dazu', 'Blatt_Nocke'))
    # Backen für den Zapfen: unten 45°, damit sie ohne Stützen drucken
    so, su = d['chip_x'] + BACKE_OBEN, s0 + BACKE_L
    for seite, vz in (('oben', 1), ('unten', -1)):
        w0 = BACKE_INNEN if vz > 0 else -BACKE_AUSSEN
        ops.append(op_prisma('xy', Z(w0), 1, BACKE_AUSSEN - BACKE_INNEN,
                             [[(X(s), -T(t)) for s, t in ((s0, r0 + 0.5), (s0, r0), (su, 0), (so, 0), (so, r0 + 0.5))]],
                             'dazu', 'Backe_' + seite))
    # Zwölfkant in den Backen: Einlauf, Klemmzone, dahinter Luft
    (k0, k1) = TASCHE_KLEMM
    for name, t0, t1, sw in (('Einlauf', -0.5, k0, TASCHE_EINLAUF_SW), ('Klemm', k0 - 0.2, k1 + 0.2, TASCHE_SW),
                             ('Luft', k1, r0, TASCHE_FREI_SW)):
        ops.append(nach_vorn(T(t0), T(t1), [zwoelfkant(cx, cz, sw)], 'weg', 'Zwoelfkant_' + name))
    # Fase innen an den Lippen am offenen Ende
    e = HALTER_EINLAUF
    ops.append(op_prisma('xy', Z(-k), 1, 2 * k,
                         [[(X(s), -T(t)) for s, t in ((s1 - e, l0 - 0.01), (s1 + 0.5, l0 - 0.01),
                                                      (s1 + 0.5, l0 + e + 0.49))]], 'weg', 'Einlauf_Lippen'))
    # Beschriftung auf der unteren Lippe
    _, _, ohne, mit, innen = schrift(d['text'], X((s0 + s1) / 2.0), Z(-(li + a) / 2.0), LABEL_H, LABEL_B, LABEL_S, 0.8,
                                     True)
    return ops + gravur((ohne, mit, innen), 'Beschriftung',
                        lambda poly, name, loch: nach_vorn(T(l1 - GRAVUR_T), T(l1 + 0.5), poly, 'weg', name, loch))


def dose_ref(d, m, cx, cz, ct):
    """Geschlossene Chipdose im Halter, an die Lippen gedrückt, mit Kreuz (Chipmitte) und Öse."""
    h = halter_masse(d, m)
    x0, t0 = cx - d['chip_x'], ct + h['boden']
    t1 = t0 + d['h']
    b, l2, s = d['b'] / 2.0, d['chip_l'] / 2.0, 0.4
    kreuz = [(cx - l2, cz - s), (cx - s, cz - s), (cx - s, cz - 1.2), (cx + s, cz - 1.2), (cx + s, cz - s),
             (cx + l2, cz - s), (cx + l2, cz + s), (cx + s, cz + s), (cx + s, cz + 1.2), (cx - s, cz + 1.2),
             (cx - s, cz + s), (cx - l2, cz + s)]
    return [
        nach_vorn(t0, t1, [rundrechteck(x0, x0 + d['l'], cz - b, cz + b, d['r'])], 'neu', 'Dose'),
        zylinder('xz', -t1 - 1.0, d['h'] + 2.0, [(x0 + d['oese_x'], cz, d['oese_d'])], 'weg', 'Oese'),
        nach_vorn(t1 - 0.6, t1 + 0.5, [kreuz], 'weg', 'Kreuz_Chipmitte'),
    ]


def ablage(m):
    """Der zweite Halter liegt im Modell vor dem Stativ auf dem Tisch: (cx, cz, ct)."""
    return ARM_X + 6.0, max(halter_masse(d, m)['a'] for d in DOSEN), m['chip_t'] + 30.0


def teile(hoehe=None):
    """Alle Teile an ihrem Platz: Schieber und die erste Dose bei `hoehe`, die zweite liegt daneben."""
    m = masse()
    z = ANSICHT_HOEHE if hoehe is None else hoehe
    t = {
        'Saeule': {'art': 'druck', 'ops': saeule(m)},
        'Fuss': {'art': 'druck', 'ops': fuss(m)},
        'Schieber': {'art': 'druck', 'ops': schieber(m, z)},
    }
    for i, d in enumerate(DOSEN):
        lage = (ARM_X, z, m['arm'][1]) if i == 0 else ablage(m)
        t['Halter_' + d['name']] = {'art': 'druck', 'ops': halter(d, m, *lage)}
        t['REF_Chipdose_' + d['name']] = {'art': 'ref', 'ops': dose_ref(d, m, *lage)}
    return t


# =============================================================================
# Prüfungen (ohne Fusion)
# =============================================================================

def _abstand_strecken(a, b, c, d):
    """Kleinster Abstand der Strecken ab und cd (0, wenn sie sich schneiden)."""
    def kreuz(o, p, q):
        return (p[0] - o[0]) * (q[1] - o[1]) - (p[1] - o[1]) * (q[0] - o[0])

    def punkt(p, a, b):
        du, dv = b[0] - a[0], b[1] - a[1]
        t = max(0.0, min(1.0, ((p[0] - a[0]) * du + (p[1] - a[1]) * dv) / max(du * du + dv * dv, 1e-12)))
        return math.hypot(p[0] - a[0] - t * du, p[1] - a[1] - t * dv)
    if kreuz(a, b, c) * kreuz(a, b, d) < 0 and kreuz(c, d, a) * kreuz(c, d, b) < 0:
        return 0.0
    return min(punkt(a, c, d), punkt(b, c, d), punkt(c, a, b), punkt(d, a, b))


def skizzen_pruefen(t, luft=0.2):
    """Fusion findet nur dann genau ein Profil je Polygon, wenn sich keins selbst schneidet und sich zwei
    in derselben Skizze nicht berühren. Gibt eine Liste von Fehlern zurück."""
    fehler = []
    for name, teil in t.items():
        for op in teil['ops']:
            wo = '{} / {}'.format(name, op['name'])
            alle = [(p, 'aussen') for p in op['polygone']] + [(p, 'loch') for p in op['innen']]
            huelle = [(min(q[0] for q in p), max(q[0] for q in p), min(q[1] for q in p), max(q[1] for q in p))
                      for p, _ in alle]
            for i, (p, art) in enumerate(alle):
                n = len(p)
                for a in range(n):
                    if math.hypot(p[a][0] - p[a - 1][0], p[a][1] - p[a - 1][1]) < 0.02:
                        fehler.append('{}: Kante kürzer als 0,02 mm'.format(wo))
                    for b in range(a + 2, n - (1 if a == 0 else 0)):
                        if _abstand_strecken(p[a], p[(a + 1) % n], p[b], p[(b + 1) % n]) < 0.01:
                            fehler.append('{}: Polygon berührt sich selbst'.format(wo))
                if art == 'loch' and sum(1 for q in op['polygone'] if all(im_polygon(u, v, q) for u, v in p)) != 1:
                    fehler.append('{}: Loch liegt nicht in einem Zeichen'.format(wo))
                for j in range(i + 1, len(alle)):
                    h, g = huelle[i], huelle[j]
                    if h[1] + luft < g[0] or g[1] + luft < h[0] or h[3] + luft < g[2] or g[3] + luft < h[2]:
                        continue
                    q = alle[j][0]
                    if min(_abstand_strecken(p[a - 1], p[a], q[b - 1], q[b])
                           for a in range(n) for b in range(len(q))) < luft:
                        fehler.append('{}: zwei Polygone näher als {:.1f} mm'.format(wo, luft))
    return fehler


def dosen_vergleichen():
    """DOSEN gegen cad/Chipdosen/Chipdosen.py. Gibt (Zeile, Fehler) zurück."""
    pfad = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'Chipdosen', 'Chipdosen.py')
    if adsk is not None or not os.path.exists(pfad):
        return 'Chipdosen.py nicht verglichen (nur außerhalb von Fusion im Repo)', []
    import importlib.util
    spec = importlib.util.spec_from_file_location('chipdosen_masse', pfad)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    fehler = []
    if len(mod.CHIPS) != len(DOSEN):
        fehler.append('Chipdosen.py hat {} Dosen, hier stehen {}'.format(len(mod.CHIPS), len(DOSEN)))
    for chip, d in zip(mod.CHIPS, DOSEN):
        s = mod.masse(chip)
        paare = [('Name', chip['name'], d['name']), ('Länge', s['L'], d['l']), ('Breite', s['B'], d['b']),
                 ('Höhe', s['H'], d['h']), ('Eckradius', mod.ECKE_R, d['r']), ('Chipmitte längs', s['xm'], d['chip_x']),
                 ('Chipmitte hoch', s['chip_z'], d['chip_z']), ('Deckel vorn', s['deckel'][0], d['deckel'][0]),
                 ('Deckel hinten', s['deckel'][1], d['deckel'][1]), ('Deckelbreite', mod.DECKEL_B, d['deckel_b']),
                 ('Öse', s['oese'][0], d['oese_x']), ('Öse Ø', mod.OESE_D, d['oese_d']),
                 ('Chip Ø', chip['d'], d['chip_d']), ('Chiplänge', chip['l'], d['chip_l']),
                 ('Schrift', mod.TEXT_Y + mod.TEXT_H / 2.0, SCHRIFT_OBEN)]
        for was, soll, ist in paare:
            if (soll != ist) if isinstance(soll, str) else abs(soll - ist) > 0.005:
                fehler.append('Dose {}: {} hier {}, in Chipdosen.py {}'.format(d['name'], was, ist, soll))
    return 'Dosenmaße gleich cad/Chipdosen (Rev. {})'.format(mod.REVISION), fehler


def blattfeder(laenge, breite, dicke, weg):
    """Kragbalken mit Einzelkraft am Ende: (Kraft in N, größte Dehnung in %)."""
    k = 3.0 * E_PETG * breite * dicke ** 3 / 12.0 / laenge ** 3
    return k * weg, 100.0 * 3.0 * dicke * weg / (2.0 * laenge ** 2)


def tiefster_punkt(d, m, winkel):
    """Wie weit Halter und Dose unter die Zapfenachse reichen, um `winkel` Grad (gegen den Uhrzeiger) gedreht."""
    h = halter_masse(d, m)
    s0, s1, w = h['s'][0] - d['chip_x'], h['s'][1] - d['chip_x'], math.radians(winkel)
    ecken = [(s, q) for s in (s0, s1) for q in (-h['a'], h['a'])]
    ecken += [(d['l'] - d['chip_x'], q) for q in (-d['b'] / 2.0, d['b'] / 2.0)]
    return -min(s * math.sin(w) + q * math.cos(w) for s, q in ecken)


def pruefen():
    m = masse()
    t = teile()
    zeilen, fehler = [], []

    text, f = dosen_vergleichen()
    zeilen.append(text)
    fehler += f
    fehler += skizzen_pruefen(t)

    # Größe der Teile, Bauraum, Falle
    gewicht = {}
    for name, teil in t.items():
        (x0, x1), (y0, y1), (z0, z1) = teil_box(teil)
        if teil['art'] != 'druck':
            continue
        vol, sp = schwerpunkt(teil)
        anteil = next(v for p, v in FUELLUNG.items() if name.startswith(p))
        gewicht[name] = (vol * PETG_DICHTE * anteil, sp)
        zeilen.append('{}: {:.1f} x {:.1f} x {:.1f} mm, ca. {:.0f} g'.format(name, x1 - x0, y1 - y0, z1 - z0,
                                                                            gewicht[name][0]))
        if max(x1 - x0, y1 - y0, z1 - z0) > BAURAUM:
            fehler.append('{} passt nicht auf den A1'.format(name))
    if SAEULE_H > FALLE_HOEHE - 5.0:
        fehler.append('Säule zu hoch für die Kastenfalle ({:.0f} mm innen)'.format(FALLE_HOEHE))

    # Skala und Verschiebeweg
    oben = SKALA_BIS + SCHIEBER_H
    zeilen.append('Skala {} bis {} mm über dem Tisch, Strich alle {} mm, Zahl alle {} mm; Ablesen an der Unterkante des '
                  'Schiebers = Höhe der Chipmitte'.format(SKALA_VON, SKALA_BIS, SKALA_TEILUNG, SKALA_ZAHL))
    if SKALA_VON < BALKEN_H or oben > SAEULE_H + SCHIEBER_H - FEDER_WURZEL + 4.0:
        fehler.append('Schieber hat an einem Ende der Skala keinen Halt')
    if oben > FALLE_HOEHE:
        fehler.append('Schieber stößt bei {} mm an das Dach der Falle'.format(SKALA_BIS))
    breite = max(schrift(str(z), 0, 0, ZAHL_H, ZAHL_B, ZAHL_S, ZAHL_LUECKE)[1]
                 for z in range(20, SKALA_BIS + 1, SKALA_ZAHL))
    rand = 2 * m['skala'] - STRICH_LANG - ZAHL_ABSTAND - breite
    if rand < 0.5:
        fehler.append('Zahlen reichen zu nah an die Kante der Skala ({:.1f} mm)'.format(rand))
    if SKALA_TEILUNG - STRICH_B < 1.2 or SKALA_ZAHL - ZAHL_H < 2.0:
        fehler.append('Striche oder Zahlen zu eng')
    for name, s in (('Strich', STRICH_B), ('Ziffern', ZAHL_S), ('Beschriftung', LABEL_S)):
        if s < 0.6:
            fehler.append('{}: {:.1f} mm breit graviert, zu schmal für die Düse 0,4'.format(name, s))
    reihe = []
    for w in (0, 30, 60, 90):
        # beide Enden nach unten probieren, das günstigere zählt; der Schieber selbst kommt bis BALKEN_H
        tief = max(BALKEN_H, max(min(tiefster_punkt(d, m, w), tiefster_punkt(d, m, -w)) for d in DOSEN))
        reihe.append('{}° ab {:.0f}'.format(w, math.ceil(tief - 1e-6)))
    zeilen.append('Tiefste Stellung (Halter frei über dem Tisch): {} mm'.format(', '.join(reihe)))

    # Lage der Chipmitte: gleich für beide Dosen, auf der Zapfenachse, 80 mm vor dem Fuß
    for d in DOSEN:
        h = halter_masse(d, m)
        if abs(h['boden'] + d['chip_z'] - m['chip_vor_arm']) > 1e-6:
            fehler.append('{}: Chipebene liegt neben der des anderen Halters'.format(d['name']))
        if h['rueck'][1] - h['rueck'][0] < 2.0:
            fehler.append('{}: Rücken des Halters nur {:.1f} mm'.format(d['name'], h['rueck'][1] - h['rueck'][0]))
        # Deckel bleibt zu, Schrift, Kreuz und Öse bleiben frei
        ueber = d['deckel_b'] / 2.0 - LIPPE_INNEN
        if ueber < 1.0:
            fehler.append('{}: Lippen greifen nur {:.1f} mm über den Deckel'.format(d['name'], ueber))
        if h['s'][1] < d['deckel'][1] + 1.0:
            fehler.append('{}: Lippen enden vor dem Ende des Deckels'.format(d['name']))
        if h['s'][1] > d['oese_x'] - d['oese_d'] / 2.0:
            fehler.append('{}: Halter verdeckt die Öse'.format(d['name']))
        if LIPPE_INNEN < SCHRIFT_OBEN + 0.1:
            fehler.append('{}: Lippe verdeckt die Schrift auf dem Deckel'.format(d['name']))
    zeilen.append('Chipmitte: auf der Zapfenachse, {:.0f} mm vor der Vorderkante des Fußes, {:.1f} mm vor der Rückseite '
                  'der Säule (Kerbe im Fuß); Lippen {:.1f} mm über dem Deckelrand'.format(
                      m['chip_vor_fuss'], m['chip_t'], DOSEN[0]['deckel_b'] / 2.0 - LIPPE_INNEN))

    # Federn
    p, e1 = blattfeder(FEDER_WURZEL - FEDER_NOCKE, FEDER_B, FEDER_D, FEDER_VOR)
    q = {}
    for d in DOSEN:
        h = halter_masse(d, m)
        q[d['name']] = blattfeder(h['k'] + sum(BLATT_NOCKE) / 2.0, h['s'][1] - h['s'][0], BLATT_D, BLATT_VOR)
    if max([e1] + [v[1] for v in q.values()]) > 0.8:
        fehler.append('Blattfeder zu stark gebogen (mehr als 0,8 % Dehnung)')
    if FEDER_VOR + 0.3 > FEDER_D + 10 or BLATT_VOR + 0.3 > BLATT_LUFT:
        fehler.append('Blattfeder hat hinten zu wenig Platz')
    kipp_g = gewicht['Schieber'][0] + max(gewicht['Halter_' + d['name']][0] for d in DOSEN) + 5.0      # Dose ca. 5 g
    last = kipp_g * 9.81e-3
    halt = REIBUNG * p * (1.0 + math.sqrt(2.0))          # Feder und zwei Lippen unter 45°
    zeilen.append('Feder des Schiebers: ca. {:.1f} N, {:.2f} % Dehnung; Reibung hält ca. {:.1f} N, Schieber mit Dose '
                  'wiegt {:.1f} N ({:.0f}-fach)'.format(p, e1, halt, last, halt / last))
    if halt < 2.5 * last:
        fehler.append('Reibung hält den Schieber nicht sicher')
    zeilen.append('Feder der Halter: ' + ', '.join('{} ca. {:.1f} N ({:.2f} %)'.format(n, *v) for n, v in q.items()))
    # Drehmoment des Arms gegen die Vorspannung in den Lippen
    hg = max((gewicht['Halter_' + d['name']] for d in DOSEN), key=lambda g: g[0])
    moment = 9.81e-3 * (gewicht['Schieber'][0] * gewicht['Schieber'][1][0] + (hg[0] + 5.0) * ARM_X)
    traegt = p * min(FEDER_NOCKE, SCHIEBER_H - FEDER_NOCKE)
    zeilen.append('Arm: {:.0f} Nmm Drehmoment, die Vorspannung hält {:.0f} Nmm ohne Spiel'.format(moment, traegt))
    if traegt < 1.5 * moment:
        fehler.append('Vorspannung zu klein: Der Arm hängt durch')

    # Standsicherheit: Kippen nach vorn über die Vorderkante des Fußes
    massen = [gewicht[n] for n in ('Saeule', 'Fuss', 'Schieber')] + [(hg[0] + 5.0, (ARM_X, -m['chip_t'], 0.0))]
    ges = sum(g for g, _ in massen)
    haelt = sum(g * (FUSS_X[1] - s[0]) for g, s in massen if s[0] < FUSS_X[1])
    kippt = sum(g * (s[0] - FUSS_X[1]) for g, s in massen if s[0] > FUSS_X[1])
    sy = sum(g * s[1] for g, s in massen) / ges
    seite = min(sy + m['fuss_t'][1], -m['fuss_t'][0] - sy)
    zeilen.append('Stativ ca. {:.0f} g, Kippen nach vorn {:.1f}-fach sicher, Schwerpunkt seitlich {:.0f} mm innerhalb '
                  'des Fußes'.format(ges, haelt / kippt, seite))
    if haelt < 2.5 * kippt or seite < 20.0:
        fehler.append('Stativ kippt zu leicht')

    # Napfspule flach auf dem Tisch, Stativ innen, Chip in der Spulenmitte
    luft = SPULE_INNEN[0] / 2.0 - (ARM_X - FUSS_X[0]), (SPULE_INNEN[1] - FUSS_B) / 2.0
    zeilen.append('Napfspule flach auf dem Tisch: Das Stativ steht darin, Chip in der Spulenmitte, hinter dem Fuß '
                  'bleiben {:.1f} mm'.format(luft[0]))
    if min(luft) < 1.0:
        fehler.append('Stativ passt nicht mit dem Chip in der Mitte in die liegende Napfspule')

    # Wandstärken, Spiele
    for was, wert, mindest in (
            ('Lippe des Halters unter der Gravur', LIPPE_D - GRAVUR_T, 1.2),
            ('Fuß unter der Gravur', FUSS_D - GRAVUR_T, 3.0),
            ('Backe an der Klemmzone', BACKE_AUSSEN - TASCHE_SW / 2.0, 1.4),
            ('Backe hinter der Klemmzone', BACKE_AUSSEN - TASCHE_FREI_SW / 2.0, 1.2),
            ('Steg vor dem Balken', FUSS_X[1] - 3.0 - SAEULE_B / 2.0 - SCHLITZ_ENDE, 2.0),
            ('Nabe um den Zapfen', NABE_R - ZAPFEN_SW / 2.0, 2.0)):
        if wert < mindest - 1e-9:
            fehler.append('{}: {:.2f} mm (mindestens {:.1f})'.format(was, wert, mindest))
    return zeilen, fehler


def hinweise():
    m = masse()
    schicht = int(round((SAEULE_D - GRAVUR_T) / 0.2)) + 1
    return [
        'Drucken: fertig angeordnet in druck/Messstativ_Druckteile.3mf (PETG, 0,2 mm, ohne Stützen, Fuß mit 100 % Füllung '
        'als Gewicht, Halter mit 4 mm Rand). Aus Fusion: Säule liegend mit der Skala nach oben, Schieber mit der Rückwand aufs Bett, Fuß flach, '
        'Halter hochkant auf dem geschlossenen Ende. REF_-Teile nicht drucken.',
        'Skala zweifarbig: vor Schicht {} (ab {:.1f} mm) das Filament wechseln, dann bleiben Striche und Zahlen in der '
        'ersten Farbe. Sonst die Gravur mit einem Lackstift auslegen.'.format(schicht, SAEULE_D - GRAVUR_T),
        'Zusammenbau: Balken der Säule auf dem Tisch in den Fuß drücken, bis er bündig ist. Schieber von oben auf die Säule '
        'schieben. Halter auf den Zapfen stecken, die geschlossene Dose mit der Kerbe voran bis zum Anschlag einschieben.',
        'Verschieben: Fuß festhalten und den Schieber direkt an der Säule fassen, nicht am Arm (sonst verkantet er). '
        'Ablesen an der Unterkante der beiden Lippen (Pfeile).',
        'Antenne flach auf dem Tisch: Halter auf 90° stecken, geschlossenes Ende unten, der Chip steht senkrecht. '
        'Waagerecht liest ihn über der Mitte keine Antenne. Abstand = abgelesene Höhe minus Höhe der Antennenebene '
        '(liegende Napfspule ca. 9 mm).',
        'Antenne stehend (Napfspule in der Falle): Halter auf 0°, der Arm zeigt längs durch den Ring. Die Chipmitte liegt '
        '{:.0f} mm vor der Vorderkante des Fußes (Kerbe und Pfeil).'.format(m['chip_vor_fuss']),
        'Höher als {} mm: das Stativ auf einen Klotz stellen und dessen Höhe dazurechnen.'.format(SKALA_BIS),
        'Immer nur eine Dose am Stativ, die andere mindestens 1 m entfernt: Zwei Chips im Feld stören sich.',
        'Vor der ersten Messung mit dem Lineal prüfen: Höhe des Kreuzes auf dem Deckel gegen die Skala (docs/06).',
        'Im Modell überschneiden sich mit Absicht: Federnocke und Säule ({} mm), Federnocke und Dose ({} mm), '
        'Klemmrippen und Balken, Backen und Zapfen (je {} mm). Das ist die Vorspannung.'.format(
            FEDER_VOR, BLATT_VOR, KLEMM_PRESS),
    ]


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
    return extrude_sketch(comp, sk, adsk.core.Vector3D.create(*richtung), op['tiefe'], art,
                          koerper_name if op['op'] == 'neu' else None, auswahl)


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

        # Baugruppe: getrennt gedruckte Teile, der Schieber bewegt sich auf der Säule. Je Teil eine Komponente.
        warnungen = []
        komponenten = []
        for name, teil in teile().items():
            comp = root.occurrences.addNewComponent(adsk.core.Matrix3D.create()).component
            comp.name = name
            ebenen = {}
            for i, op in enumerate(teil['ops']):
                try:
                    op_bauen(comp, op, i + 1, ebenen, name)
                except Exception:
                    warnungen.append('! {}: Schritt {} ({}) nicht gelungen'.format(name, i + 1, op['name']))
            komponenten.append(comp)
            if teil['art'] == 'ref':
                try:
                    comp.opacity = 0.5
                except Exception:
                    pass

        # Materialien über den Standardblock zuweisen
        for comp in komponenten:
            for i in range(comp.bRepBodies.count):
                b = comp.bRepBodies.item(i)
                for praefix, mat in MATERIAL_PRAEFIX:
                    if comp.name.startswith(praefix):
                        material_zuweisen(app, design, b, mat)
                        break

        app.activeViewport.fit()
        validierungs_bericht(app, design, ui, warnungen + zeilen + [''] + hinweise())

    except:
        if ui:
            ui.messageBox('Skript fehlgeschlagen:\n{}'.format(traceback.format_exc()))


if __name__ == '__main__' and adsk is None:
    z, f = pruefen()
    print('\n'.join(z))
    print('\n'.join('FEHLER: ' + x for x in f) if f else 'Prüfung bestanden')
    sys.exit(1 if f else 0)
