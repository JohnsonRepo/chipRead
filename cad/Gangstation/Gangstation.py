# Gangstation.py – Tor mit Spule, Gang 35 × 35 cm, Dach mit Fensterstreifen, Napfablage
#
# Wunsch des Entwicklers 30.11.2026 (Planänderung statt des Bretts in der Türführung der
# Vereinsfalle, docs/14): ein Eingang mit einem Tor, in dem eine selbst gewickelte
# Rechteckspule sitzt, dahinter ein Gang von gut 40 cm mit einer Ablage für den Futternapf.
# Die Katze läuft durch die Spule zum Napf und wieder hinaus.
#
# 01.12.2026 (Rev. 3): Die Falle für den Verein soll innen 35 × 35 cm groß werden, die
# Station deshalb gleich in dieser Größe, damit die spätere Antennengröße getestet wird:
#   - Gang innen 350 × 350 mm, Spule Drahtmitte 350 × 350 (Wickelschablone Rev. 2,
#     SPULE = 'vereinsfalle'), Öffnung im Tor 318 × 326 mm.
#   - Dach: die zwei vorhandenen Polycarbonatplatten 214 × 236 × 4 mm hintereinander als
#     Fensterstreifen in der Mitte (236 quer, über die ganze Länge), links und rechts eine
#     gedruckte Dachleiste von der Wand bis zur Platte. Napf füllen: hintere Platte nach
#     hinten herausziehen.
#   - Boden gedruckt, alles für den Bambu A1 geteilt (Teile höchstens 250 mm).
# Rev. 1/2 (Gang 25 cm, Türspule 222 × 244) stehen in der Git-Geschichte (Commit c5a4149).
#
#   Längsschnitt (x nach rechts = in den Gang hinein)
#
#     ┌──┐▓▓▓ Dachleiste ▓▓▓═══ Dach_vorn ═══╤═══ Dach_hinten ═══┐┃  ═ Polycarbonat
#     │To│ Wand oben          ┆ Wand oben                         ┃┃  ┃ Rückwand
#     │r ├─ Verbinder (H) ────┼──────────────────────────── H ────┤┃  ┆ Fuge der Wände (180)
#     │  │ Wand unten         ┆ Wand unten          ┌──────┐      ┃┃
#     └──┘▁▁▁ Boden_vorn ▁▁▁▁▁▁▁▁▁│▁▁▁ Boden_hinten ▁▁▁▁│Ablage│▁▁▁▁▁┃┃
#
#   Querschnitt (von vorn)                 Dachleiste, Schnitt
#
#      ▓▓▓▓▓▓═════════════════▓▓▓▓▓▓            ┌──┐            ┌──┐
#      ┃                           ┃       Platte ═══╲│            │  │ Wand von unten
#      ┃  Wand: 4-mm-Platten in    ┃            └─┤  ├────────────┤▕▏│ in den Schlitz
#      ┣━ Schlitzen (Randleiste,   ┫  innen Nut mit 45°-Decke,   └──┘
#      ┃  Verbinder, Dachleiste)   ┃  druckt ohne Stützen
#      ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━┛
#
# Erzeugt ein neues Dokument (Bauteil, mehrere Körper, Druckteile PETG):
#   - Tor in vier Teilen (Tor_unten_links/rechts, Tor_oben_links/rechts), verbunden mit
#     Holzdübeln 6 × 30: senkrecht in den Pfosten, quer in Schwelle und Balken. Vorn Nut
#     für das Bündel und Vertiefung für vier Deckel (Deckel_*) mit Klemmrippen, Kanal der
#     Zuleitung oben rechts (von vorn). Hinten Schlitze für die Wände. Kein Metall am Tor.
#   - Boden in vier Teilen mit Randleisten (Schlitz für Seitenwände und Rückwand).
#   - Seitenwände: je Seite vier 4-mm-Platten (vorn/hinten, unten/oben), dazwischen die
#     H-Leisten Verbinder_*. Rückwand: vier Platten mit Eckrippe (Schlitz für das Ende der
#     Seitenwand) und zwei H-Leisten. Dachleisten je Seite zwei.
#   - Napfablage mit Napfmulde.
#   - REF_Spule, REF_Dach_vorn/hinten, REF_Napf: nur Ansicht. Bohrlehre_* ausgeblendet.
# Die Seitenwände sind glatte 4-mm-Platten in Schlitzen: statt sie zu drucken, gehen auch
# Platten aus 4-mm-Polycarbonat oder -Sperrholz in derselben Größe (dann je Seite eine
# durchgehende Platte, die H-Leisten entfallen).
#
# Koordinaten (mm): x = in den Gang hinein, 0 = Rückseite des Tors; y = quer, +y links
# (aus Sicht der hineinlaufenden Katze), 0 = Mitte; z nach oben, 0 = Untergrund.
#
# Außerhalb von Fusion gestartet (python3 cad/Gangstation/Gangstation.py) rechnet das
# Skript die Maße, prüft Wände, Druckbett und mit numpy alle Teile auf Überschneidungen.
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

SKRIPT_NAME = 'Gangstation'    # = Dateiname des Skripts
REVISION = 4                   # bei jeder Änderung hochzählen
# r1: Erste Fassung (30.11.2026): Tor mit Nut für die Türspule 222 x 244, Gang 428 x 235 x 250
#     mm innen, Dach aus zwei Polycarbonatplatten in Nuten der Wände, Rückwand, Napfablage.
# r2: Türspule gemessen (01.12.2026): außen 225 x 245 mm, Nut 5 mm breit.
# r3: Gang innen 35 x 35 cm für die spätere Vereinsfalle (01.12.2026): Spule 350 x 350, Tor in
#     vier Teilen, Wände und Rückwand aus 4-mm-Platten mit H-Verbindern, Boden in vier Teilen,
#     Dachleisten mit Nut für den Fensterstreifen aus den zwei Polycarbonatplatten.
# r4: Spule direkt in die Nut des Tors wickeln (Entscheidung 03.12.2026, frei gewickelte Spulen
#     behalten ihre Form nicht): innere Ecken der Nut mit R 2,5 (NUT_ECKE_R) gerundet, damit der
#     straff gezogene Draht nicht über eine scharfe Kante läuft. SPULE_AUSSEN wird nicht mehr
#     gemessen, die Nut gibt die Form vor.

# --- Spule (seit Rev. 4 direkt in die Nut des Tors gewickelt) ----------------------------
SPULE_AUSSEN = (351.4, 351.4)  # Lage der Nut: Drahtmitte 350 x 350 + Bündel (quer y x hoch z).
#                                Nicht mehr nachmessen: Der straffe Draht liegt an der Innenwand
#                                der Nut, Drahtmitte dann ca. 346-347 mm (L ca. 1 % kleiner).
BUENDEL = (1.4, 3.0)           # Bündel: quer in der Torebene, längs (x), ca.
SPULE_B = SPULE_AUSSEN[0] - BUENDEL[0]   # Drahtmitte quer
SPULE_H = SPULE_AUSSEN[1] - BUENDEL[0]   # Drahtmitte hoch
SPULE_RAND = 16.0              # Öffnung so weit innerhalb der Drahtmitte (seitlich und oben)
SPULE_UNTER = 8.0              # unterer Schenkel so weit unter der Öffnung (Schwelle)
NUT_B = 5.0                    # Nut für das Bündel, Breite in der Torebene
NUT_T = 4.5                    # Nuttiefe hinter dem Deckel
NUT_ECKE_R = 2.5               # Rundung der inneren Nutecken (Draht liegt dort an, wie die Schablone)
DECKEL_B = 10.0                # Vertiefung für die Deckel über der Nut
DECKEL_D = 1.5                 # Deckel = Tiefe der Vertiefung (bündig)
DECKEL_SPIEL = 0.15            # je Seite (wie ANT_DECKEL_* der Napfstation, dort mit PETG bestätigt)
DECKEL_PRESS = 0.15            # so weit drücken die Klemmrippen in die Wand der Vertiefung
DECKEL_FUGE = 0.2              # Luft zwischen den Deckelstücken
RIPPE_D = 1.0                  # Klemmrippen
RIPPE_ABSTAND = 60.0           # ungefährer Abstand der Klemmrippen
ZULEITUNG_Y = -150.0           # Kanal der Zuleitung vom oberen Schenkel nach oben (von vorn rechts)
ZULEITUNG_B = 4.0

# --- Tor ----------------------------------------------------------------------------------
TOR_T = 30.0                   # Tiefe (x)
TEILUNG_Z = 190.0              # Fuge in den Pfosten des Tors = Oberkante der unteren Wandplatten
DUEBEL = (6.0, 30.0)           # Holzdübel Ø x Länge
DUEBEL_LOCH = 6.2
DUEBEL_PFOSTEN = (-16.0, 167.0)        # senkrechte Dübel in den Pfosten (x, |y|)
DUEBEL_MITTE_X = (-16.0, -6.0)         # waagerechte Dübel quer durch die Mittelfuge (x)
TOR_RUNDUNG = 10.0             # untere Ecken der Öffnung
SCHWELLE_RUNDUNG = (4.0, 2.0)  # Schwelle vorn und hinten

# --- Gang -----------------------------------------------------------------------------------
INNEN_B = 350.0                # Vorgabe 01.12.2026: 35 x 35 cm innen
INNEN_H = 350.0
BODEN_D = 4.0
PLATTE_L, PLATTE_B, PLATTE_D = 214.0, 236.0, 4.0   # Polycarbonat (vorhanden), 236 quer
WAND_D = 4.0                   # alle Wand- und Rückwandplatten
STECK_SPIEL = 0.2              # je Seite in allen Schlitzen
RAND_WAND = 2.6                # Wände neben jedem Schlitz
RAND_H = 30.0                  # Randleisten des Bodens über dem Boden
RAND_NUT = 20.0                # so tief stehen die Wände in der Randleiste
SCHLITZ_T = 8.0                # so tief stecken die Seitenwände im Tor
VERBINDER_NUT = 15.0           # H-Leisten: so tief stecken die Platten darin
VERBINDER_STEG = 4.0           # Steg zwischen unterer und oberer Platte
WAND_FUGE_X = 180.0            # Fuge der Seitenwände (x)
BODEN_FUGE_X = 214.0           # Fuge des Bodens und der H-Leisten (x)
LEISTE_FUGE_X = 240.0          # Fuge der Dachleisten (x)
ECKRIPPE = 10.0                # Rippe an der Rückwand, in deren Schlitz das Ende der Seitenwand steckt
RUECKWAND_LUFT = 0.5           # Rückwand unter dem Dach (die hintere Platte gleitet darüber)

# --- Dachleiste und Dachnut (Fensterstreifen) ------------------------------------------------
PLATTE_SPIEL = 0.5             # je Seite zwischen Plattenkante und Nutgrund
DACHNUT_T = 5.0                # Nuttiefe
DACHNUT_SPIEL = 0.6            # Nuthöhe am Rand = Plattendicke + Spiel, nach innen steigt die Decke 45°
LEISTE_LIPPE = 4.0             # Leiste unter der Platte
LEISTE_RIPPE = 8.0             # innere Rippe der Leiste (Nut + 3 mm)
LEISTE_STEG = 6.0              # Steg zwischen innerer Rippe und Wandrippe
LEISTE_NUT = 15.0              # so tief steckt die Seitenwand von unten in der Leiste
LEISTE_DECKE = 3.0             # über dem Schlitz und über der Dachnut

# --- Napf (Napf des Entwicklers, Angabe 24.11.2026) ------------------------------------------
NAPF_FUSS_D, NAPF_OBEN_D, NAPF_H = 75.0, 105.0, 45.0
NAPFMULDE_D, NAPFMULDE_T = 78.0, 3.0
ABLAGE_B, ABLAGE_T, ABLAGE_H = 150.0, 140.0, 30.0
ABLAGE_LUFT = 2.0              # zur Randleiste vor der Rückwand

BAURAUM = 250.0                # A1: 256, mit Rand
MATERIAL_PRAEFIX = [('Tor_', 'PETG'), ('Deckel_', 'PETG'), ('Boden_', 'PETG'), ('Wand_', 'PETG'),
                    ('Verbinder_', 'PETG'), ('Rueckwand', 'PETG'), ('Dachleiste', 'PETG'),
                    ('Napfablage', 'PETG'), ('Bohrlehre', 'PLA'), ('REF_Spule', 'Copper'),
                    ('REF_Dach', 'Polycarbonat'), ('REF_Napf', 'Ceramic')]


# =============================================================================
# Maße und Teile (ohne Fusion)
# =============================================================================
# Ein Teil ist eine Liste von Formen, die der Reihe nach dazukommen ('+') oder
# abgezogen werden ('-'), wie die Features in Fusion:
#   ('q', x0, x1, y0, y1, z0, z1)       Quader
#   ('zz', cx, cy, d, z0, z1)           Zylinder senkrecht
#   ('zx', cy, cz, d, x0, x1)           Zylinder entlang x (Klemmrippen)
#   ('zy', cx, cz, d, y0, y1)           Zylinder entlang y (Dübel in der Mittelfuge)
#   ('pyz', ((y, z), ...), x0, x1)      Prisma: Vieleck in der yz-Ebene, entlang x
#   ('kegel', cx, cy, d0, d1, z0, z1)   Kegelstumpf senkrecht (nur REF_Napf)

def masse():
    m = {}
    m['yi'] = INNEN_B / 2                                   # Innenseite der Seitenwand
    m['A'] = m['yi'] + WAND_D                               # Außenseite der Seitenwand
    m['s0'], m['s1'] = m['yi'] - STECK_SPIEL, m['A'] + STECK_SPIEL   # Schlitz für die Seitenwand
    m['y_rand'] = m['s0'] - RAND_WAND                       # Innenseite von Randleiste, H-Leiste, Eckrippe
    m['ys'] = SPULE_B / 2                                   # Spule, Drahtmitte
    m['Y'] = max(m['s1'] + RAND_WAND, m['ys'] + DECKEL_B / 2 + 3.0)   # Außenkante
    m['zb'] = BODEN_D                                       # Oberseite Boden
    m['zd'] = m['zb'] + INNEN_H                             # Unterseite Dachplatten
    m['G'] = PLATTE_B / 2 + PLATTE_SPIEL                    # Grund der Dachnut
    m['y_leiste'] = m['G'] - DACHNUT_T                      # Innenkante der Dachleiste
    m['z_lb'] = m['zd'] - LEISTE_LIPPE                      # Unterseite der Dachleiste
    m['z_wt'] = m['z_lb'] + LEISTE_NUT                      # Oberkante der Seitenwand
    zn_hinten = m['zd'] + PLATTE_D + DACHNUT_SPIEL + DACHNUT_T   # Decke der Nut hinten (45°)
    m['z_top'] = max(m['z_wt'] + LEISTE_DECKE, zn_hinten + LEISTE_DECKE)   # Oberkante Leiste und Tor
    m['z_rand'] = m['zb'] + RAND_H
    m['zu'] = m['z_rand'] - RAND_NUT                        # Unterkante der Wände
    m['zh'] = TEILUNG_Z                                     # Oberkante untere Wandplatten
    m['zh2'] = m['zh'] + VERBINDER_STEG                     # Unterkante obere Wandplatten
    m['L'] = 2 * PLATTE_L                                   # Gang: Rückseite Tor bis Rückwand
    m['x_rwa'] = m['L'] + WAND_D                            # Außenseite der Rückwand
    m['x_ende'] = m['x_rwa'] + STECK_SPIEL + RAND_WAND      # Ende des Bodens
    m['x_wand'] = m['L'] - STECK_SPIEL                      # Ende der Seitenwände
    m['x_rippe'] = m['L'] - ECKRIPPE                        # Eckrippen der Rückwand ab hier
    m['z_rw'] = m['zd'] - RUECKWAND_LUFT                    # Oberkante Rückwand (ohne Eckrippe)
    # Tor und Spule
    m['xv'] = -TOR_T
    m['xn0'] = m['xv'] + DECKEL_D
    m['xn1'] = m['xn0'] + NUT_T
    m['zo'] = max(m['zb'], 3.0 + DECKEL_B / 2 + SPULE_UNTER)   # Öffnung unten (Schwelle)
    m['zs0'] = m['zo'] - SPULE_UNTER
    m['zs1'] = m['zs0'] + SPULE_H
    m['zo1'] = m['zs1'] - SPULE_RAND                        # Öffnung oben
    m['oe'] = m['ys'] - SPULE_RAND                          # halbe Breite der Öffnung
    m['z_duebel_s'] = m['zo'] / 2                           # Dübel in der Schwelle
    m['z_duebel_b'] = (m['zo1'] + m['z_top']) / 2 - 0.0     # Dübel im Balken
    # Napfablage
    m['ab_x1'] = m['L'] - STECK_SPIEL - RAND_WAND - ABLAGE_LUFT   # vor der Randleiste der Rückwand
    m['ab_x0'] = m['ab_x1'] - ABLAGE_T
    m['ab_z'] = m['zb'] + ABLAGE_H
    m['napf_x'] = (m['ab_x0'] + m['ab_x1']) / 2
    return m


def _klipp(q, y_min, y_max, z_min, z_max):
    """Quader auf einen Bereich in y und z beschneiden, None wenn leer."""
    _, x0, x1, y0, y1, z0, z1 = q
    y0, y1, z0, z1 = max(y0, y_min), min(y1, y_max), max(z0, z_min), min(z1, z_max)
    if y1 - y0 < 1e-6 or z1 - z0 < 1e-6:
        return None
    return ('q', x0, x1, y0, y1, z0, z1)


def _ring(m, w, x0, x1, y_ber=(-1e4, 1e4), z_ber=(-1e4, 1e4)):
    """Rechteckiger Streifen der Breite 2w um die Drahtmitte der Spule, als Quader, beschnitten."""
    ys, za, zc = m['ys'], m['zs0'], m['zs1']
    roh = [('q', x0, x1, -ys - w, -ys + w, za - w, zc + w), ('q', x0, x1, ys - w, ys + w, za - w, zc + w),
           ('q', x0, x1, -ys - w, ys + w, za - w, za + w), ('q', x0, x1, -ys - w, ys + w, zc - w, zc + w)]
    return [k for k in (_klipp(q, y_ber[0], y_ber[1], z_ber[0], z_ber[1]) for q in roh) if k]


def _nutecke(m, hoehe, n=8):
    """Innere Ecke der Nut (linke Hälfte, unten oder oben) als Vieleck zum Abziehen: das Eck-
    quadrat NUT_ECKE_R ohne den Viertelkreis, 0,5 mm in die Nut hinein verlängert."""
    r, ue = NUT_ECKE_R, 0.5
    yc = m['ys'] - NUT_B / 2
    if hoehe == 'unten':
        zc, dz = m['zs0'] + NUT_B / 2, 1.0
    else:
        zc, dz = m['zs1'] - NUT_B / 2, -1.0
    dy = -1.0
    my, mz = yc + dy * r, zc + dz * r                     # Mitte des Viertelkreises
    bogen = [(my - dy * r * math.sin(t), mz - dz * r * math.cos(t))
             for t in (i * math.pi / 2 / n for i in range(n + 1))]
    return tuple([(yc - dy * ue, zc - dz * ue), (yc + dy * r, zc - dz * ue)] + bogen + [(yc - dy * ue, zc + dz * r)])


def _rippen_alle(m):
    """Mitten aller Klemmrippen der Deckel (y, z), Mitte k innerhalb der Kante."""
    w = DECKEL_B / 2 - DECKEL_SPIEL
    k = RIPPE_D / 2 - DECKEL_SPIEL - DECKEL_PRESS
    ys, za, zc, zh = m['ys'], m['zs0'], m['zs1'], m['zh']
    punkte = []
    for a, e in ((za + w, zh - DECKEL_FUGE), (zh + DECKEL_FUGE, zc - w)):       # Schenkel je Stück
        n = max(1, int(round((e - a) / RIPPE_ABSTAND)))
        for i in range(n):
            z = a + (i + 0.5) * (e - a) / n
            for sy in (1, -1):
                punkte += [(sy * (ys - w + k), z), (sy * (ys + w - k), z)]
    for zm in (za, zc):                                                     # Bänder je Hälfte
        for sy in (1, -1):
            a, e = DECKEL_FUGE, ys - w
            n = max(1, int(round((e - a) / RIPPE_ABSTAND)))
            for i in range(n):
                y = sy * (a + (i + 0.5) * (e - a) / n)
                for z in (zm - w + k, zm + w - k):
                    if zm == zc and z > zm and abs(y - ZULEITUNG_Y) < DECKEL_B:
                        continue                                            # Zunge über dem Kanal
                    punkte.append((y, z))
    return punkte


def _spiegel(q, sy):
    """Form an der xz-Ebene spiegeln (sy = -1) oder lassen (sy = 1)."""
    if sy > 0:
        return q
    art = q[0]
    if art == 'q':
        _, x0, x1, y0, y1, z0, z1 = q
        return ('q', x0, x1, -y1, -y0, z0, z1)
    if art == 'zz':
        _, cx, cy, d, z0, z1 = q
        return ('zz', cx, -cy, d, z0, z1)
    if art == 'zx':
        _, cy, cz, d, x0, x1 = q
        return ('zx', -cy, cz, d, x0, x1)
    if art == 'zy':
        _, cx, cz, d, y0, y1 = q
        return ('zy', cx, cz, d, -y1, -y0)
    if art == 'pyz':
        _, pkt, x0, x1 = q
        return ('pyz', tuple((-y, z) for y, z in reversed(pkt)), x0, x1)
    raise ValueError(q)


def leistenprofil(m):
    """Querschnitt der linken Dachleiste (y, z): innere Rippe mit Dachnut (Decke 45°), Steg,
    Wandrippe mit Schlitz von unten."""
    yl, G, zd, zb, zt = m['y_leiste'], m['G'], m['zd'], m['z_lb'], m['z_top']
    yr = yl + LEISTE_RIPPE                          # Ende der inneren Rippe
    ya = m['y_rand']                                # Beginn der Wandrippe
    zm = zd + PLATTE_D + DACHNUT_SPIEL              # Nutdecke an der Kante
    return ((yl, zb), (m['s0'], zb), (m['s0'], m['z_wt']), (m['s1'], m['z_wt']), (m['s1'], zb),
            (m['Y'], zb), (m['Y'], zt), (ya, zt), (ya, zb + LEISTE_STEG), (yr, zb + LEISTE_STEG),
            (yr, zt), (yl, zt), (yl, zm), (G, zm + (G - yl)), (G, zd), (yl, zd))


def teile(m):
    """{Name: dict(formen=[(op, form)], druck=Text, runden=[...], aus=bool, ref=bool)}"""
    T = {}
    xv, Y, zh, zt = m['xv'], m['Y'], m['zh'], m['z_top']
    nut_x, vert_x = (xv - 1, m['xn1']), (xv - 1, m['xn0'])
    seiten = (('links', 1), ('rechts', -1))
    tiefe = DUEBEL[1] / 2 + 1                                    # Lochtiefe je Teil

    # Tor: vier Teile, Fugen bei y = 0 und z = zh
    for hoehe, z0, z1 in (('unten', 0.0, zh), ('oben', zh, zt)):
        for seite, sy in seiten:
            yb = (0.0, Y)                                        # Bereich der linken Hälfte
            f = [('+', ('q', xv, 0, 0, Y, z0, z1)),
                 ('-', ('q', xv - 1, 1, -1, m['oe'], m['zo'], m['zo1']))]
            f += [('-', q) for q in _ring(m, DECKEL_B / 2, vert_x[0], vert_x[1], (-1, Y + 1), (z0 - 1, z1 + 1))]
            f += [('-', q) for q in _ring(m, NUT_B / 2, nut_x[0], nut_x[1], (-1, Y + 1), (z0 - 1, z1 + 1))]
            f.append(('-', ('pyz', _nutecke(m, hoehe), nut_x[0], nut_x[1])))
            f.append(('-', ('q', -SCHLITZ_T - STECK_SPIEL, 1, m['s0'], m['s1'],
                            max(z0, m['zu'] - 2) if hoehe == 'unten' else z0 - 1, z1 + 1)))
            dx, dy = DUEBEL_PFOSTEN
            f.append(('-', ('zz', dx, dy, DUEBEL_LOCH, zh - tiefe, zh + tiefe)))
            zq = m['z_duebel_s'] if hoehe == 'unten' else m['z_duebel_b']
            f += [('-', ('zy', x, zq, DUEBEL_LOCH, -tiefe, tiefe)) for x in DUEBEL_MITTE_X]
            if hoehe == 'oben' and (ZULEITUNG_Y < 0) == (sy < 0):   # Zuleitung (in der linken Lage gerechnet)
                zy0 = abs(ZULEITUNG_Y)
                f.append(('-', ('q', vert_x[0], vert_x[1], zy0 - DECKEL_B / 2, zy0 + DECKEL_B / 2, m['zs1'], zt + 1)))
                f.append(('-', ('q', nut_x[0], nut_x[1], zy0 - ZULEITUNG_B / 2, zy0 + ZULEITUNG_B / 2, m['zs1'], zt + 1)))
            runden = [('ecken', TOR_RUNDUNG), ('schwelle_vorn', SCHWELLE_RUNDUNG[0]),
                      ('schwelle_hinten', SCHWELLE_RUNDUNG[1])] if hoehe == 'unten' else []
            T['Tor_{}_{}'.format(hoehe, seite)] = dict(
                formen=[(op, _spiegel(q, sy)) for op, q in f], runden=runden,
                druck='auf der Rückseite liegend, Nut oben')

    # Deckel: vier Stücke, an den Fugen 0,2 mm Luft
    w = DECKEL_B / 2 - DECKEL_SPIEL
    rippen = _rippen_alle(m)
    for hoehe, z0, z1 in (('unten', m['zs0'] - w, zh - DECKEL_FUGE), ('oben', zh + DECKEL_FUGE, m['zs1'] + w)):
        for seite, sy in seiten:
            yber = (DECKEL_FUGE / 2, Y) if sy > 0 else (-Y, -DECKEL_FUGE / 2)
            f = [('+', q) for q in _ring(m, w, xv, m['xn0'], yber, (z0, z1))]
            if hoehe == 'oben' and (ZULEITUNG_Y > 0) == (sy > 0):
                f.append(('+', ('q', xv, m['xn0'], ZULEITUNG_Y - w, ZULEITUNG_Y + w, m['zs1'], zt)))
            f += [('+', ('zx', y, z, RIPPE_D, xv, m['xn0'])) for y, z in rippen
                  if yber[0] < y < yber[1] and z0 < z < z1]
            T['Deckel_{}_{}'.format(hoehe, seite)] = dict(formen=f, druck='flach')

    # Boden: vier Teile mit Randleisten, die hinteren mit Randleiste für die Rückwand
    for teil, a, e in (('vorn', 0.0, BODEN_FUGE_X), ('hinten', BODEN_FUGE_X, m['x_ende'])):
        for seite, sy in seiten:
            f = [('+', ('q', a, e, 0, Y, 0, m['zb'])),
                 ('+', ('q', a, e, m['y_rand'], Y, 0, m['z_rand']))]
            if teil == 'hinten':
                f.append(('+', ('q', m['L'] - STECK_SPIEL - RAND_WAND, e, 0, Y, 0, m['z_rand'])))
                f.append(('-', ('q', m['L'] - STECK_SPIEL, m['x_rwa'] + STECK_SPIEL, -1, Y + 1, m['zu'], m['z_rand'] + 1)))
            f.append(('-', ('q', a - 1, min(e + 1, m['L'] + STECK_SPIEL), m['s0'], m['s1'], m['zu'], m['z_rand'] + 1)))
            T['Boden_{}_{}'.format(teil, seite)] = dict(formen=[(op, _spiegel(q, sy)) for op, q in f],
                                                         druck='Platte unten, Randleisten oben')

    # Seitenwände: 4-mm-Platten
    for seite, sy in seiten:
        for teil, a, e in (('vorn', -SCHLITZ_T, WAND_FUGE_X), ('hinten', WAND_FUGE_X, m['x_wand'])):
            for hoehe, z0, z1 in (('unten', m['zu'], zh), ('oben', m['zh2'], m['z_wt'])):
                T['Wand_{}_{}_{}'.format(seite, teil, hoehe)] = dict(
                    formen=[('+', _spiegel(('q', a, e, m['yi'], m['A'], z0, z1), sy))], druck='flach', platte=True)

    # H-Leisten zwischen unteren und oberen Platten: Seitenwände (entlang x) und Rückwand (entlang y)
    za, ze = zh - VERBINDER_NUT, m['zh2'] + VERBINDER_NUT
    for seite, sy in seiten:
        for teil, a, e in (('vorn', 0.0, BODEN_FUGE_X), ('hinten', BODEN_FUGE_X, m['x_rippe'] - STECK_SPIEL)):
            f = [('+', ('q', a, e, m['y_rand'], m['s1'] + RAND_WAND, za, ze)),
                 ('-', ('q', a - 1, e + 1, m['s0'], m['s1'], za - 1, zh)),
                 ('-', ('q', a - 1, e + 1, m['s0'], m['s1'], m['zh2'], ze + 1))]
            T['Verbinder_{}_{}'.format(seite, teil)] = dict(formen=[(op, _spiegel(q, sy)) for op, q in f],
                                                             druck='stehend, Schlitze oben und unten')
        r0, r1 = m['L'] - STECK_SPIEL, m['x_rwa'] + STECK_SPIEL
        f = [('+', ('q', r0 - RAND_WAND, r1 + RAND_WAND, 0, m['y_rand'] - STECK_SPIEL, za, ze)),
             ('-', ('q', r0, r1, -1, m['y_rand'], za - 1, zh)),
             ('-', ('q', r0, r1, -1, m['y_rand'], m['zh2'], ze + 1))]
        T['Verbinder_rueckwand_{}'.format(seite)] = dict(formen=[(op, _spiegel(q, sy)) for op, q in f],
                                                          druck='stehend, Schlitze oben und unten')

    # Rückwand: 4-mm-Platten mit Eckrippe (Schlitz für das Ende der Seitenwand)
    for seite, sy in seiten:
        for hoehe, z0, z1, r0, r1 in (('unten', m['zu'], zh, m['z_rand'], zh),
                                      ('oben', m['zh2'], m['z_rw'], m['zh2'], zt)):
            f = [('+', ('q', m['L'], m['x_rwa'], 0, Y, z0, z1)),
                 ('+', ('q', m['x_rippe'], m['L'] + 0.01, m['y_rand'], Y, r0, r1)),
                 ('-', ('q', m['x_rippe'] - 1, m['L'], m['s0'], m['s1'], r0 - 1, r1 + 1))]
            T['Rueckwand_{}_{}'.format(hoehe, seite)] = dict(formen=[(op, _spiegel(q, sy)) for op, q in f],
                                                              druck='Außenseite unten, Eckrippe oben')

    # Dachleisten
    prof = leistenprofil(m)
    for seite, sy in seiten:
        for teil, a, e in (('vorn', 0.0, LEISTE_FUGE_X), ('hinten', LEISTE_FUGE_X, m['x_rippe'] - STECK_SPIEL)):
            T['Dachleiste_{}_{}'.format(seite, teil)] = dict(formen=[('+', _spiegel(('pyz', prof, a, e), sy))],
                                                              druck='Unterseite auf dem Bett (Schlitz unten)')

    # Napfablage
    T['Napfablage'] = dict(formen=[
        ('+', ('q', m['ab_x0'], m['ab_x1'], -ABLAGE_B / 2, ABLAGE_B / 2, m['zb'], m['ab_z'])),
        ('-', ('zz', m['napf_x'], 0, NAPFMULDE_D, m['ab_z'] - NAPFMULDE_T, m['ab_z'] + 1))],
        druck='aufrecht, Mulde oben')

    # Nur Ansicht
    b0, b1 = BUENDEL
    T['REF_Spule'] = dict(formen=[('+', q) for q in _ring(m, b0 / 2, m['xn0'], m['xn0'] + b1)], ref=True)
    for name, x0 in (('REF_Dach_vorn', 0), ('REF_Dach_hinten', PLATTE_L)):
        T[name] = dict(formen=[('+', ('q', x0, x0 + PLATTE_L, -PLATTE_B / 2, PLATTE_B / 2,
                                      m['zd'], m['zd'] + PLATTE_D))], ref=True)
    zn = m['ab_z'] - NAPFMULDE_T
    T['REF_Napf'] = dict(formen=[('+', ('kegel', m['napf_x'], 0, NAPF_FUSS_D, NAPF_OBEN_D, zn, zn + NAPF_H))], ref=True)

    # Bohrlehren (ausgeblendet): Pfosten (senkrecht), Schwelle und Balken (quer zur Mittelfuge)
    z0 = zt + 30
    dx, dy = DUEBEL_PFOSTEN
    T['Bohrlehre_Tor_Pfosten'] = dict(formen=[('+', ('q', xv, 0, 0, Y, z0, z0 + 2)),
                                              ('-', ('zz', dx, dy, DUEBEL_LOCH, z0 - 1, z0 + 3))],
                                      aus=True, druck='flach, nur bei Bedarf')
    for name, zq, za_, ze_ in (('Schwelle', m['z_duebel_s'], 0, m['zo']), ('Balken', m['z_duebel_b'], m['zo1'], zt)):
        y0 = Y + 30
        T['Bohrlehre_Tor_' + name] = dict(formen=[('+', ('q', xv, 0, y0, y0 + 2, za_, ze_))] +
                                          [('-', ('zy', x, zq, DUEBEL_LOCH, y0 - 1, y0 + 3)) for x in DUEBEL_MITTE_X],
                                          aus=True, druck='flach, nur bei Bedarf')
    return T


def bbox(formen):
    """Umriss der hinzugefügten Formen (x0, x1, y0, y1, z0, z1)."""
    b = [1e9, -1e9, 1e9, -1e9, 1e9, -1e9]
    for op, q in formen:
        if op != '+':
            continue
        art = q[0]
        if art == 'q':
            ext = q[1:]
        elif art == 'zz':
            _, cx, cy, d, z0, z1 = q
            ext = (cx - d / 2, cx + d / 2, cy - d / 2, cy + d / 2, z0, z1)
        elif art == 'zx':
            _, cy, cz, d, x0, x1 = q
            ext = (x0, x1, cy - d / 2, cy + d / 2, cz - d / 2, cz + d / 2)
        elif art == 'zy':
            _, cx, cz, d, y0, y1 = q
            ext = (cx - d / 2, cx + d / 2, y0, y1, cz - d / 2, cz + d / 2)
        elif art == 'pyz':
            _, pkt, x0, x1 = q
            ext = (x0, x1, min(p[0] for p in pkt), max(p[0] for p in pkt),
                   min(p[1] for p in pkt), max(p[1] for p in pkt))
        else:
            _, cx, cy, d0, d1, z0, z1 = q
            r = max(d0, d1) / 2
            ext = (cx - r, cx + r, cy - r, cy + r, z0, z1)
        for i in range(3):
            b[2 * i] = min(b[2 * i], ext[2 * i])
            b[2 * i + 1] = max(b[2 * i + 1], ext[2 * i + 1])
    return b


def pruefen():
    zeilen, fehler = [], []
    m = masse()
    T = teile(m)
    w = DECKEL_B / 2
    zeilen.append('Gang innen {:.0f} x {:.0f} mm (breit x hoch), {:.0f} mm lang; Außen {:.0f} x {:.0f} x {:.0f} mm '
                  '(lang x breit x hoch)'.format(INNEN_B, INNEN_H, m['L'], m['x_ende'] - m['xv'], 2 * m['Y'], m['z_top']))
    zeilen.append('Tor: Öffnung {:.0f} x {:.0f} mm, Schwelle {:.0f} mm über dem Gangboden ({:.0f} über dem Untergrund)'.format(
        2 * m['oe'], m['zo1'] - m['zo'], m['zo'] - m['zb'], m['zo']))
    zeilen.append('  Spule außen {:.1f} x {:.1f} mm (SPULE_AUSSEN), Drahtmitte {:.1f} x {:.1f}: seitlich und oben {:.0f} mm, '
                  'unten {:.0f} mm von der Öffnung; Nut {:.1f} x {:.1f}, Deckel {:.0f} x {:.1f}'.format(
                      SPULE_AUSSEN[0], SPULE_AUSSEN[1], SPULE_B, SPULE_H, SPULE_RAND, SPULE_UNTER,
                      NUT_B, NUT_T, DECKEL_B, DECKEL_D))
    zeilen.append('  Spule direkt in die Nut wickeln: Draht liegt straff an der Innenwand, Drahtmitte ca. {:.0f} x {:.0f} mm; '
                  'innere Nutecken R {:.1f}'.format(SPULE_B - NUT_B + BUENDEL[0], SPULE_H - NUT_B + BUENDEL[0], NUT_ECKE_R))
    if not 0 < NUT_ECKE_R <= (DECKEL_B - NUT_B) / 2:
        fehler.append('NUT_ECKE_R {:.1f} muss zwischen 0 und {:.1f} liegen (unter dem Deckelrand)'.format(
            NUT_ECKE_R, (DECKEL_B - NUT_B) / 2))
    zeilen.append('Dach: Fensterstreifen {:.0f} mm breit (Polycarbonat {:.0f} x {:.0f} x {:.0f}, je Seite {:.1f} mm in der '
                  'Nut), Dachleisten {:.0f} mm breit, lichte Höhe unter den Leisten {:.0f} mm'.format(
                      2 * m['y_leiste'], PLATTE_L, PLATTE_B, PLATTE_D, PLATTE_B / 2 - m['y_leiste'],
                      m['Y'] - m['y_leiste'], m['z_lb'] - m['zb']))
    zeilen.append('Wände und Rückwand: 4-mm-Platten, Fuge in der Höhe bei {:.0f}/{:.0f} mm (H-Leisten), Seitenwände '
                  'bei x = {:.0f}, Boden und H-Leisten bei {:.0f}, Dachleisten bei {:.0f}'.format(
                      m['zh'], m['zh2'], WAND_FUGE_X, BODEN_FUGE_X, LEISTE_FUGE_X))

    dx, dy = DUEBEL_PFOSTEN
    r = DUEBEL_LOCH / 2
    for name, wert, mindest in (
            ('Tor: unter der Deckelvertiefung', m['zs0'] - w, 3.0),
            ('Tor: Deckelvertiefung bis Schwelle', m['zo'] - (m['zs0'] + w), 3.0),
            ('Tor: Deckelvertiefung bis Öffnung seitlich', m['ys'] - w - m['oe'], 3.0),
            ('Tor: Deckelvertiefung bis Öffnung oben', m['zs1'] - w - m['zo1'], 3.0),
            ('Tor: über der Deckelvertiefung', m['z_top'] - (m['zs1'] + w), 3.0),
            ('Tor: Deckelvertiefung bis Außenkante', m['Y'] - (m['ys'] + w), 3.0),
            ('Tor: Nut bis Wandschlitz (x)', -SCHLITZ_T - STECK_SPIEL - m['xn1'], 3.0),
            ('Tor: Dübel bis Nut (x)', min(dx, min(DUEBEL_MITTE_X)) - r - m['xn1'], 2.0),
            ('Tor: Pfostendübel bis Wandschlitz (x)', -SCHLITZ_T - STECK_SPIEL - (dx + r), 2.0),
            ('Tor: Pfostendübel bis Öffnung', dy - r - m['oe'], 2.5),
            ('Tor: Dübel bis Rückseite', -(max(DUEBEL_MITTE_X) + r), 2.0),
            ('Tor: Schwellendübel unten/oben', min(m['z_duebel_s'] - r, m['zo'] - m['z_duebel_s'] - r), 2.0),
            ('Tor: Balkendübel unten/oben', min(m['z_duebel_b'] - r - m['zo1'], m['z_top'] - m['z_duebel_b'] - r), 2.0),
            ('Tor: Teile unten/oben unter dem Bauraum', BAURAUM - max(m['zh'], m['z_top'] - m['zh']), 0),
            ('Dachleiste: hinter der Dachnut', LEISTE_RIPPE - DACHNUT_T, 2.5),
            ('Dachplatte in der Nut', PLATTE_B / 2 - m['y_leiste'], 3.0),
            ('Dachleiste: Steg bis Wandrippe', m['y_rand'] - (m['y_leiste'] + LEISTE_RIPPE), 10.0),
            ('Rückwand unter dem Dach', m['zd'] - m['z_rw'], 0.3),
            ('Wand unten über der Randleiste', m['zh'] - VERBINDER_NUT - m['z_rand'], 5.0)):
        if wert < mindest - 1e-9:
            fehler.append('{}: {:.2f} mm (mindestens {:.1f})'.format(name, wert, mindest))
    if abs(WAND_FUGE_X - BODEN_FUGE_X) < 20 or abs(LEISTE_FUGE_X - PLATTE_L) < 20 or abs(LEISTE_FUGE_X - WAND_FUGE_X) < 20:
        fehler.append('Fugen von Wand, Boden/Dach und Dachleiste liegen zu nah beieinander')

    zeilen.append('Teile (Druck auf dem A1, Bauraum {:.0f} mm):'.format(BAURAUM))
    gruppen = {}
    for name, t in T.items():
        if t.get('ref'):
            continue
        x0, x1, y0, y1, z0, z1 = bbox(t['formen'])
        mm = sorted((x1 - x0, y1 - y0, z1 - z0), reverse=True)
        if mm[0] > BAURAUM:
            fehler.append('{} passt nicht auf das Druckbett ({:.0f} x {:.0f} mm)'.format(name, mm[0], mm[1]))
        schluessel = name.replace('_links', '').replace('_rechts', '')
        g = gruppen.setdefault(schluessel, [0, mm, t.get('druck', '')])
        g[0] += 1
    for name, (n, mm, druck) in gruppen.items():
        zeilen.append('  {:2d} x {:26s} {:5.0f} x {:5.0f} x {:5.1f} mm  {}'.format(n, name, *mm, druck))
    zeilen.append('  zusammen {} Druckteile (ohne Bohrlehren)'.format(
        sum(1 for n, t in T.items() if not t.get('ref') and not t.get('aus'))))
    zeilen.append('  Seitenwand als zugeschnittene 4-mm-Platte statt gedruckt: je Seite {:.0f} x {:.0f} mm (lang x hoch), '
                  'dann ohne Verbinder_links/rechts'.format(m['x_wand'] + SCHLITZ_T, m['z_wt'] - m['zu']))
    return zeilen, fehler


def _innen(t, P, np):
    """Punkte P (n, 3) innerhalb des Teils t (Formen der Reihe nach)."""
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    drin = np.zeros(len(P), bool)
    for op, q in t['formen']:
        art = q[0]
        if art == 'q':
            _, x0, x1, y0, y1, z0, z1 = q
            k = (x > x0) & (x < x1) & (y > y0) & (y < y1) & (z > z0) & (z < z1)
        elif art == 'zz':
            _, cx, cy, d, z0, z1 = q
            k = ((x - cx) ** 2 + (y - cy) ** 2 < (d / 2) ** 2) & (z > z0) & (z < z1)
        elif art == 'zx':
            _, cy, cz, d, x0, x1 = q
            k = ((y - cy) ** 2 + (z - cz) ** 2 < (d / 2) ** 2) & (x > x0) & (x < x1)
        elif art == 'zy':
            _, cx, cz, d, y0, y1 = q
            k = ((x - cx) ** 2 + (z - cz) ** 2 < (d / 2) ** 2) & (y > y0) & (y < y1)
        elif art == 'pyz':
            _, pkt, x0, x1 = q
            k = (x > x0) & (x < x1) & _im_vieleck(y, z, pkt, np)
        else:
            _, cx, cy, d0, d1, z0, z1 = q
            rr = d0 / 2 + (d1 - d0) / 2 * (z - z0) / (z1 - z0)
            k = ((x - cx) ** 2 + (y - cy) ** 2 < rr ** 2) & (z > z0) & (z < z1)
        drin = (drin | k) if op == '+' else (drin & ~k)
    return drin


def _im_vieleck(u, v, pkt, np):
    """Punkte (u, v) im Vieleck (Strahlverfahren, vektorisiert)."""
    drin = np.zeros(len(u), bool)
    n = len(pkt)
    for i in range(n):
        (u1, v1), (u2, v2) = pkt[i], pkt[(i + 1) % n]
        if v1 == v2:
            continue
        schnitt = (v1 > v) != (v2 > v)
        drin ^= schnitt & (u < u1 + (v - v1) * (u2 - u1) / (v2 - v1))
    return drin


def ueberschneidungen(h=0.25):
    """Alle Teile paarweise auf gemeinsames Volumen prüfen (Raster h mm, nur außerhalb von Fusion, numpy).
    Klemmrippen drücken absichtlich in die Vertiefung und bleiben außen vor."""
    import numpy as np
    m = masse()
    T = teile(m)
    alle = {n: dict(t, formen=[f for f in t['formen'] if f[1][0] != 'zx']) for n, t in T.items() if not t.get('aus')}
    alle['FREI_Oeffnung'] = dict(formen=[('+', ('q', m['xv'], 0, -m['oe'], m['oe'], m['zo'], m['zo1']))])
    alle['FREI_Gang'] = dict(formen=[('+', ('q', 0, m['ab_x0'], -m['y_rand'], m['y_rand'], m['zb'], m['z_lb']))])
    namen = list(alle)
    boxen = {n: bbox(alle[n]['formen']) for n in namen}
    ergebnis = []
    for i, a in enumerate(namen):
        for b in namen[i + 1:]:
            if a.startswith('FREI') and b.startswith('FREI'):
                continue
            ba, bb = boxen[a], boxen[b]
            lo = [max(ba[2 * k], bb[2 * k]) for k in range(3)]
            hi = [min(ba[2 * k + 1], bb[2 * k + 1]) for k in range(3)]
            if any(hi[k] - lo[k] < 1e-6 for k in range(3)):
                continue
            achsen = [np.arange(lo[k] + h / 2, hi[k], h) for k in range(3)]
            if any(len(ax) == 0 for ax in achsen):
                continue
            n = 0
            schritt = max(1, int(4e6 // (len(achsen[1]) * len(achsen[2]) + 1)))
            for s in range(0, len(achsen[0]), schritt):
                X, Yg, Z = np.meshgrid(achsen[0][s:s + schritt], achsen[1], achsen[2], indexing='ij')
                P = np.stack([X.ravel(), Yg.ravel(), Z.ravel()], -1)
                k = _innen(alle[a], P, np)
                if k.any():
                    n += int(_innen(alle[b], P[k], np).sum())
            if n:
                ergebnis.append('{} <-> {}: {:.1f} mm³'.format(a, b, n * h ** 3))
    return ergebnis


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

def kleinstes_profil(sk):
    return min((sk.profiles.item(i) for i in range(sk.profiles.count)),
               key=lambda p: p.areaProperties().area)


def _parallel_x(kante, tol=0.005):
    """True für Kanten parallel zu x (beide Endpunkte mit gleichem y und z)."""
    a, b = kante.startVertex.geometry, kante.endVertex.geometry
    return abs(a.y - b.y) < tol and abs(a.z - b.z) < tol and abs(a.x - b.x) > tol


def _parallel_y(kante, tol=0.005):
    """True für Kanten parallel zu y (beide Endpunkte mit gleichem x und z)."""
    a, b = kante.startVertex.geometry, kante.endVertex.geometry
    return abs(a.x - b.x) < tol and abs(a.z - b.z) < tol and abs(a.y - b.y) > tol


def _kante_bei(kante, z=None, x=None, y=None, tol=0.05):
    """True, wenn beide Endpunkte der Kante auf den angegebenen Koordinaten (mm) liegen."""
    for p in (kante.startVertex.geometry, kante.endVertex.geometry):
        for soll, ist in ((z, p.z), (x, p.x), (y, p.y)):
            if soll is not None and abs(ist * 10 - soll) > tol:
                return False
    return True


def kanten_auswahl(art, m):
    """Kantenfilter für die Verrundungen in teile()."""
    if art == 'ecken':          # untere Ecken der Öffnung
        return lambda k: _parallel_x(k) and _kante_bei(k, z=m['zo']) and \
            (_kante_bei(k, y=m['oe']) or _kante_bei(k, y=-m['oe']))
    if art == 'schwelle_vorn':
        return lambda k: _parallel_y(k) and _kante_bei(k, z=m['zo'], x=m['xv'])
    if art == 'schwelle_hinten':
        return lambda k: _parallel_y(k) and _kante_bei(k, z=m['zo'], x=0.0)
    raise ValueError(art)


class Bauer:
    """Quader, Zylinder und Kegel als Features; Hilfen wie in Napfstation.py (dort in Fusion gelaufen)."""

    def __init__(self, design, root):
        self.design, self.root = design, root
        self.feats = root.features
        self.warnungen = []
        self._ebenen = {}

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

    def ebene_yz(self, x_mm):
        """Konstruktionsebene parallel zu YZ bei x = x_mm (Vorzeichen geprüft, wie in Teststation.py)."""
        if ('yz', round(x_mm, 3)) in self._ebenen:
            return self._ebenen[('yz', round(x_mm, 3))]
        ebenen = self.root.constructionPlanes
        for vz in (1, -1):
            pi = ebenen.createInput()
            pi.setByOffset(self.root.yZConstructionPlane, VI('{} mm'.format(vz * x_mm)))
            e = ebenen.add(pi)
            if abs(e.geometry.origin.x * 10 - x_mm) < 0.01:
                e.isLightBulbOn = False
                self._ebenen[('yz', round(x_mm, 3))] = e
                return e
            e.deleteMe()
        raise RuntimeError('Ebene bei x = {} mm nicht anlegbar'.format(x_mm))

    def ebene_xz(self, y_mm):
        """Konstruktionsebene parallel zu XZ bei y = y_mm (Vorzeichen geprüft wie bei ebene_yz)."""
        if ('xz', round(y_mm, 3)) in self._ebenen:
            return self._ebenen[('xz', round(y_mm, 3))]
        ebenen = self.root.constructionPlanes
        for vz in (1, -1):
            pi = ebenen.createInput()
            pi.setByOffset(self.root.xZConstructionPlane, VI('{} mm'.format(vz * y_mm)))
            e = ebenen.add(pi)
            if abs(e.geometry.origin.y * 10 - y_mm) < 0.01:
                e.isLightBulbOn = False
                self._ebenen[('xz', round(y_mm, 3))] = e
                return e
            e.deleteMe()
        raise RuntimeError('Ebene bei y = {} mm nicht anlegbar'.format(y_mm))

    def zylinder_y(self, name, cx, cz, d, y0, y1, op=None, koerper=None):
        """Waagerechter Zylinder entlang y von y0 bis y1 (mm), Mitte bei (cx, cz)."""
        ym = (y0 + y1) / 2
        sk = self.root.sketches.add(self.ebene_xz(ym))
        sk.name = name
        sk.sketchCurves.sketchCircles.addByCenterRadius(sk.modelToSketchSpace(pt(cx, ym, cz)), d / 20.0)
        ei = self.feats.extrudeFeatures.createInput(kleinstes_profil(sk), op if op is not None else NEU)
        ei.setSymmetricExtent(VI('{} mm'.format(y1 - y0)), True)
        if koerper is not None:
            ei.participantBodies = [koerper]
        f = self.feats.extrudeFeatures.add(ei)
        if op is None:
            f.bodies.item(0).name = name
            return f.bodies.item(0)
        return f

    def profil_yz(self, name, punkte_yz, x0, x1, op=None, koerper=None):
        """Vieleck in einer Ebene parallel zu YZ (mm), von x0 bis x1 extrudiert (wie in Napfstation.py)."""
        xm = (x0 + x1) / 2
        sk = self.root.sketches.add(self.ebene_yz(xm))
        sk.name = name
        linien = sk.sketchCurves.sketchLines
        ps = [sk.modelToSketchSpace(pt(xm, y, z)) for y, z in punkte_yz]
        erste = vorige = None
        for i in range(len(ps)):
            start = vorige.endSketchPoint if vorige else ps[0]
            ende = erste.startSketchPoint if (erste and i == len(ps) - 1) else ps[(i + 1) % len(ps)]
            l = linien.addByTwoPoints(start, ende)
            erste = erste or l
            vorige = l
        ei = self.feats.extrudeFeatures.createInput(kleinstes_profil(sk), op if op is not None else NEU)
        ei.setSymmetricExtent(VI('{} mm'.format(x1 - x0)), True)
        if koerper is not None:
            ei.participantBodies = [koerper]
        f = self.feats.extrudeFeatures.add(ei)
        if op is None:
            f.bodies.item(0).name = name
            return f.bodies.item(0)
        return f

    def zylinder_x(self, name, cy, cz, d, x0, x1, op=None, koerper=None):
        """Waagerechter Zylinder entlang x von x0 bis x1 (mm), Mitte bei (cy, cz)."""
        xm = (x0 + x1) / 2
        sk = self.root.sketches.add(self.ebene_yz(xm))
        sk.name = name
        sk.sketchCurves.sketchCircles.addByCenterRadius(sk.modelToSketchSpace(pt(xm, cy, cz)), d / 20.0)
        ei = self.feats.extrudeFeatures.createInput(kleinstes_profil(sk), op if op is not None else NEU)
        ei.setSymmetricExtent(VI('{} mm'.format(x1 - x0)), True)
        if koerper is not None:
            ei.participantBodies = [koerper]
        f = self.feats.extrudeFeatures.add(ei)
        if op is None:
            f.bodies.item(0).name = name
            return f.bodies.item(0)
        return f

    def drehkoerper(self, name, punkte_xz, achse_x):
        """Rotationskörper um die senkrechte Achse x = achse_x (y = 0). punkte_xz: Halbschnitt
        in mm, die ersten zwei Punkte liegen auf der Achse (diese Linie ist die Drehachse)."""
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
                self.warnungen.append('Verrundung "{}": keine Kante gefunden'.format(name))
                return
            fi = self.feats.filletFeatures.createInput()
            fi.edgeSetInputs.addConstantRadiusEdgeSet(kanten, VI('{} mm'.format(radius_mm)), True)
            self.feats.filletFeatures.add(fi)
        except:
            self.warnungen.append('Verrundung "{}" nicht gelungen, Kanten von Hand brechen'.format(name))

    def form(self, name, q, op=None, koerper=None):
        art = q[0]
        if art == 'q':
            return self.quader(name, *q[1:], op=op, koerper=koerper)
        if art == 'zz':
            return self.zylinder(name, *q[1:], op=op, koerper=koerper)
        if art == 'zx':
            return self.zylinder_x(name, *q[1:], op=op, koerper=koerper)
        if art == 'zy':
            return self.zylinder_y(name, *q[1:], op=op, koerper=koerper)
        if art == 'pyz':
            return self.profil_yz(name, q[1], q[2], q[3], op=op, koerper=koerper)
        if art == 'kegel':
            _, cx, cy, d0, d1, z0, z1 = q
            k = self.drehkoerper(name, [(cx, z0), (cx, z1), (cx + d1 / 2, z1), (cx + d0 / 2, z0)], cx)
            if abs(cy) > 1e-9:
                self.warnungen.append('{}: Kegel nur bei y = 0 vorgesehen'.format(name))
            return k
        raise ValueError(art)

    def teil(self, name, t, m):
        """Ein Teil aus teile(): erste Form als neuer Körper, dann dazu und abziehen, zuletzt runden."""
        koerper = None
        for op, q in t['formen']:
            if koerper is None:
                koerper = self.form(name, q)
                continue
            self.form(name + ('_dazu' if op == '+' else '_weg'), q, DAZU if op == '+' else WEG, koerper)
        for art, r in t.get('runden', []):
            self.kanten_runden(koerper, kanten_auswahl(art, m), r, '{} {}'.format(name, art))
        if t.get('aus'):
            koerper.isLightBulbOn = False
        return koerper


def hinweise(m):
    return [
        'Spule direkt im Tor wickeln (Rev. 4): Tor zusammendübeln, auf die Rückseite legen, Fugen in der Nut '
        'entgraten. Anfang ca. 40 cm durch den Kanal oben rechts (von vorn), dann 24 Windungen 0,3 mm straff in '
        'die Nut legen (ca. 34 m), mit Klebeband halten, Ende wieder durch den Kanal. Im Tor auf die 97er '
        'abgleichen (ca. 22 Windungen, 590 µH, docs/05), Windungen von oben abnehmen. Zuerst Tor_oben_rechts '
        'drucken und Draht und Deckel darin probieren.',
        'Druck: PETG, Schicht 0,2 mm, ohne Stützen, Lage je Teil in der Liste oben. Schlitze auf der Rückseite '
        'der Torteile liegen auf dem Bett (Brücke 4,4 mm), die Dübellöcher quer zur Mittelfuge liegen waagerecht. '
        'Dachleisten mit dem Schlitz nach unten drucken, die Decke der Dachnut steigt 45°. H-Leisten stehend. '
        'REF_ nicht drucken, Bohrlehre_* (ausgeblendet) nur bei Bedarf.',
        'Kaufteile: 8 Holzdübel {:.0f} x {:.0f} (Pfosten je 1, Schwelle und Balken je 2), Löcher Ø {:.1f}, je {:.0f} mm '
        'tief. Die zwei Polycarbonatplatten 214 x 236 x 4. Kein Metall am Tor.'.format(
            DUEBEL[0], DUEBEL[1], DUEBEL_LOCH, DUEBEL[1] / 2 + 1),
        'Zusammenbau: Torteile mit Dübeln verbinden (unten links + rechts, oben links + rechts, dann aufeinander). '
        'Bodenteile hinter das Tor legen. Untere Seitenwände in Randleisten und Torschlitze, darauf die H-Leisten, '
        'dann die oberen Seitenwände. Untere Rückwandplatten von oben über die Wandenden (Eckrippe) in die '
        'Randleiste, H-Leisten der Rückwand, obere Rückwandplatten. Dachleisten von oben auf die Wände, Napfablage '
        'hinein, Dachplatten von hinten in die Dachnuten schieben.',
        'Spule: nach dem Abgleich Zuleitung verdrillen, Deckel eindrücken. Zu stramm: DECKEL_PRESS 0,1, zu lose: '
        '0,2. Das Tor lässt sich danach nicht mehr zerlegen, ohne die Spule abzuwickeln.',
        'Napf füllen: hintere Dachplatte nach hinten herausziehen, sie gleitet über die Rückwand.',
        'Lesemodul (ZC-134) und Akku sind nicht im Modell: an die Zuleitung oben am Tor, nicht neben Metall, '
        'die Katze darf die Leitung nicht erreichen.',
    ]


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
        for name, t in teile(m).items():
            b.teil(name, t, m)

        for i in range(root.bRepBodies.count):
            k = root.bRepBodies.item(i)
            for praefix, mat in MATERIAL_PRAEFIX:
                if k.name.startswith(praefix):
                    material_zuweisen(app, design, k, mat)
                    break
        app.activeViewport.fit()
        validierungs_bericht(app, design, ui, zeilen + [''] + hinweise(m) + b.warnungen)

    except:
        if ui:
            ui.messageBox('Skript fehlgeschlagen:\n{}'.format(traceback.format_exc()))


if __name__ == '__main__' and adsk is None:
    z, f = pruefen()
    print('\n'.join(z))
    print('\n'.join('FEHLER: ' + x for x in f) if f else 'Maße in Ordnung')
    if '--schnell' not in sys.argv:
        try:
            u = ueberschneidungen()
        except ImportError:
            u = None
            print('numpy fehlt: Überschneidungen nicht geprüft')
        if u:
            print('\n'.join('ÜBERSCHNEIDUNG: ' + x for x in u))
            f = f + u
        elif u is not None:
            print('Keine Überschneidungen (Raster 0,25 mm, Klemmrippen ausgenommen), Öffnung und Gang frei')
    print('Prüfung bestanden' if not f else 'Prüfung NICHT bestanden')
    sys.exit(1 if f else 0)
