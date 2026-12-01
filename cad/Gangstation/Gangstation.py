# Gangstation.py – Tor mit der Türspule, Gang mit Polycarbonatdach, Napfablage am Ende
#
# Wunsch des Entwicklers 30.11.2026 (Planänderung statt des Bretts in der Türführung der
# Vereinsfalle, docs/14): ein kleiner Eingang mit einem Tor, in dem die selbst gewickelte
# Türspule sitzt (Drahtmitte 222 × 244 mm, docs/08, mit cad/Wickelschablone gewickelt),
# dahinter ein Gang von gut 40 cm mit einer Ablage für den Futternapf am Ende. Die Katze
# läuft durch die Spule zum Napf und wieder hinaus. Festgelegt am 30.11.2026:
#   - Dach: die zwei vorhandenen Polycarbonatplatten 214 × 236 × 4 mm hintereinander,
#     236 quer. Sie stecken in Nuten oben in den Seitenwänden und lassen sich nach hinten
#     herausziehen (zum Napf füllen die hintere Platte zurückziehen).
#   - Gang innen 25 cm hoch wie die Kastenfalle, Öffnung im Tor 190 × 220 wie dort.
#   - Boden gedruckt.
#
#   Seitenansicht (x nach rechts = in den Gang hinein)
#
#    Tor_oben  ┌──┐═════ Dach_vorn ══════╤═════ Dach_hinten ═════╗   ═ Polycarbonat in der Dachnut
#              ├──┤ Wand_vorn    ┆ Wand_hinten                 ║║  ┆ Fuge der Seitenwände
#    Tor_unten │▓ │              ┆                    ┌──────┐ ║║  ▓ Spule im Tor (Nut vorn,
#              │▓ │              ┆                    │Ablage│ ║║    darüber der Deckel)
#              └▓─┘▁▁▁ Boden_vorn ▁▁▁▁▁▁│▁▁ Boden_hinten ▁▁▁└──────┘▁║║  Rueckwand
#
#   Schnitt durch eine Seitenwand (von vorn)
#
#        Lippe ─┐ ┌───┐            Die Dachplatte steckt 4,5 mm tief in der Nut der
#   Dach ══════ │ │   │ Schiene    Schiene. Die Wand (4 mm) steht unten 20 mm tief im
#               └─┤   │            Schlitz der Randleiste des Bodens, vorn im Schlitz
#                 │   │ Wand       des Tors, hinten im Schlitz der Rückwand.
#               ┌─┤   ├─┐
#               │ │   │ │ Randleiste
#   ▁▁▁▁▁▁▁▁▁▁▁▁┴─┴───┴─┘ Boden
#
# Erzeugt ein neues Dokument (Bauteil, mehrere Körper, alle Druckteile PETG):
#   - Tor_unten (U aus zwei Pfosten und Schwelle) und Tor_oben (Querbalken), mit zwei
#     Holzdübeln 6 × 30 verbunden. Vorn eine Nut für das Spulenbündel, darüber eine
#     Vertiefung für die Deckel. Hinten je Seite ein Schlitz für die Seitenwand.
#   - Deckel_unten, Deckel_oben: halten die Spule in der Nut, Klemmrippen wie der
#     Antennendeckel der Napfstation. Deckel_oben deckt auch den Kanal der Zuleitung.
#   - Boden_vorn, Boden_hinten: Bodenplatte mit Randleisten, in deren Schlitzen die
#     Seitenwände stehen. Die Fuge liegt unter der Fuge der Dachplatten, nicht unter
#     der der Seitenwände.
#   - Wand_links_vorn, Wand_links_hinten, Wand_rechts_vorn, Wand_rechts_hinten
#     (links = von der Katze aus, die hineinläuft = +y): Wand mit Dachschiene und Dachnut.
#   - Rueckwand: Platte mit zwei Pfosten, deren Schlitze die Wandenden halten.
#   - Napfablage: Klotz mit Napfmulde, steht vor der Rückwand.
#   - REF_Spule, REF_Dach_vorn, REF_Dach_hinten, REF_Napf: nur Ansicht, nicht drucken.
#   - Bohrlehre_Tor (ausgeblendet): Lage der Dübellöcher.
# Kein Metall am Tor. Die Zuleitung der Spule kommt oben rechts (von vorn gesehen) aus
# dem Tor, das Lesemodul ist nicht Teil dieses Modells.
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
REVISION = 2                   # bei jeder Änderung hochzählen
# r1: Erste Fassung (30.11.2026): Tor in zwei Teilen mit Nut für die Türspule 222 x 244,
#     Gang 428 x 229 x 250 mm innen, Dach aus zwei Polycarbonatplatten, Boden und Wände
#     in je zwei Teilen, Rückwand, Napfablage.
# r2: Spule gemessen (01.12.2026): außen 225 x 245 mm statt 223,4 x 245,4 nach der
#     Schablone. Drahtmitte daraus (SPULE_AUSSEN), Nut 5 statt 4 mm breit (±1,8 mm).

# --- Türspule (docs/08) und Tor --------------------------------------------------------
SPULE_AUSSEN = (225.0, 245.0)  # Außenmaß des Bündels quer (y) x hoch (z), gemessen 01.12.2026 (22,5 x 24,5 cm)
BUENDEL = (1.4, 3.0)           # Bündel: quer in der Torebene, längs (x); von der Wickelschablone, ca.
SPULE_B = SPULE_AUSSEN[0] - BUENDEL[0]   # Drahtmitte quer (Schablone: 222)
SPULE_H = SPULE_AUSSEN[1] - BUENDEL[0]   # Drahtmitte hoch (Schablone: 244)
OEFFNUNG_B = 190.0             # Öffnung im Tor wie bei der Kastenfalle
OEFFNUNG_H = 220.0
SPULE_UNTER = 8.0              # unterer Schenkel so weit unter der Öffnung (oben bleiben 16 mm)
NUT_B = 5.0                    # Nut für das Bündel, Breite in der Torebene (±1,8 mm Luft)
NUT_T = 4.5                    # Nuttiefe hinter dem Deckel
DECKEL_B = 10.0                # Vertiefung für den Deckel über der Nut
DECKEL_D = 1.5                 # Deckel = Tiefe der Vertiefung (bündig)
DECKEL_SPIEL = 0.15            # je Seite (wie ANT_DECKEL_* der Napfstation, dort mit PETG bestätigt)
DECKEL_PRESS = 0.15            # so weit drücken die Klemmrippen in die Wand der Vertiefung
RIPPE_D = 1.0                  # Klemmrippen
RIPPE_ABSTAND = 60.0           # ungefährer Abstand der Klemmrippen
ZULEITUNG_Y = -95.0            # Kanal der Zuleitung vom oberen Schenkel nach oben (von vorn rechts)
ZULEITUNG_B = 4.0
TOR_T = 30.0                   # Tiefe des Tors (x)
DUEBEL = (6.0, 30.0)           # Holzdübel zwischen Tor_unten und Tor_oben: Ø, Länge
DUEBEL_LOCH = 6.2
DUEBEL_X, DUEBEL_Y = -15.0, 102.0
TOR_RUNDUNG = 10.0             # untere Ecken der Öffnung
SCHWELLE_RUNDUNG = (4.0, 2.0)  # Schwelle vorn und hinten (hinten liegt die Kante auf dem Druckbett)

# --- Gang ------------------------------------------------------------------------------
INNEN_H = 250.0                # lichte Höhe über dem Boden (Vorgabe 30.11.2026)
BODEN_D = 4.0
PLATTE_L, PLATTE_B, PLATTE_D = 214.0, 236.0, 4.0   # Polycarbonat (vorhanden), 236 quer
PLATTE_SPIEL = 0.5             # je Seite zwischen Plattenkante und Nutgrund
DACHNUT_T = 5.0                # Tiefe der Dachnut in der Schiene
DACHNUT_SPIEL = 0.6            # Nuthöhe = Plattendicke + Spiel
LIPPE = 3.4                    # Schiene über der Dachnut
WAND_D = 4.0                   # Seitenwand
SCHIENE_D = 8.0                # Seitenwand an der Oberkante (Dachschiene)
SCHIENE_UNTER = 6.0            # Schiene reicht so weit unter die Dachnut
STECK_SPIEL = 0.2              # je Seite in den Schlitzen von Tor, Boden und Rückwand
RAND_WAND = 2.6                # Wände der Randleiste und der Pfosten neben dem Schlitz
RAND_H = 30.0                  # Randleiste über dem Boden
RAND_NUT = 20.0                # so tief steht die Seitenwand in der Randleiste
SCHLITZ_T = 8.0                # so tief steckt die Seitenwand in Tor und Rückwand
WAND_TEILUNG = 180.0           # Fuge der Seitenwände (x), nicht über der Fuge von Boden und Dach
RUECKWAND_PLATTE = 6.0

# --- Napf (Napf des Entwicklers, Angabe 24.11.2026) ------------------------------------
NAPF_FUSS_D, NAPF_OBEN_D, NAPF_H = 75.0, 105.0, 45.0
NAPFMULDE_D, NAPFMULDE_T = 78.0, 3.0
ABLAGE_B, ABLAGE_T, ABLAGE_H = 150.0, 140.0, 30.0
ABLAGE_LUFT = 2.0              # zur Rückwand

BAURAUM = 250.0                # A1: 256, mit Rand
MATERIAL_PRAEFIX = [('Tor_', 'PETG'), ('Deckel_', 'PETG'), ('Boden_', 'PETG'), ('Wand_', 'PETG'),
                    ('Rueckwand', 'PETG'), ('Napfablage', 'PETG'), ('Bohrlehre', 'PLA'),
                    ('REF_Spule', 'Copper'), ('REF_Dach', 'Polycarbonat'), ('REF_Napf', 'Ceramic')]


# =============================================================================
# Maße und Teile (ohne Fusion)
# =============================================================================
# Ein Teil ist eine Liste von Formen, die der Reihe nach dazukommen ('+') oder
# abgezogen werden ('-'), wie die Features in Fusion:
#   ('q', x0, x1, y0, y1, z0, z1)       Quader
#   ('zz', cx, cy, d, z0, z1)           Zylinder senkrecht
#   ('zx', cy, cz, d, x0, x1)           Zylinder entlang x (Klemmrippen)
#   ('kegel', cx, cy, d0, d1, z0, z1)   Kegelstumpf senkrecht (nur REF_Napf)

def masse():
    m = {}
    m['G'] = PLATTE_B / 2 + PLATTE_SPIEL                   # Grund der Dachnut (y)
    m['y_schiene'] = m['G'] - DACHNUT_T                     # Innenseite der Dachschiene
    m['A'] = m['y_schiene'] + SCHIENE_D                     # Außenseite der Seitenwand
    m['y_wand'] = m['A'] - WAND_D                           # Innenseite der Seitenwand
    m['s0'], m['s1'] = m['y_wand'] - STECK_SPIEL, m['A'] + STECK_SPIEL   # Schlitz für die Wand
    m['y_rand'] = m['s0'] - RAND_WAND                       # Innenseite von Randleiste und Pfosten
    m['Y'] = m['s1'] + RAND_WAND                            # Außenkante von Tor, Boden, Rückwand
    m['zb'] = BODEN_D                                       # Oberseite Boden
    m['zd'] = m['zb'] + INNEN_H                             # Unterseite Dach
    m['zn'] = m['zd'] + PLATTE_D + DACHNUT_SPIEL            # Oberkante Dachnut
    m['zw'] = m['zn'] + LIPPE                               # Oberkante von Wand und Tor
    m['z_rand'] = m['zb'] + RAND_H
    m['zu'] = m['z_rand'] - RAND_NUT                        # Unterkante der Seitenwand
    m['L'] = 2 * PLATTE_L                                   # Gang: Rückseite Tor bis Rückwand
    m['x_rw'] = m['L'] - SCHLITZ_T                          # Pfosten der Rückwand ab hier
    m['x_ende'] = m['L'] + RUECKWAND_PLATTE
    # Tor und Spule
    m['xv'] = -TOR_T                                        # Vorderseite des Tors
    m['xn0'] = m['xv'] + DECKEL_D                           # Grund der Vertiefung = Vorderseite der Nut
    m['xn1'] = m['xn0'] + NUT_T                             # Grund der Nut
    m['zo'] = max(m['zb'], 3.0 + DECKEL_B / 2 + SPULE_UNTER)   # Öffnung unten (Schwelle)
    m['zo1'] = m['zo'] + OEFFNUNG_H                         # Öffnung oben = Fuge Tor_unten / Tor_oben
    m['zs0'] = m['zo'] - SPULE_UNTER                        # unterer Schenkel (Drahtmitte)
    m['zs1'] = m['zs0'] + SPULE_H                           # oberer Schenkel
    m['ys'] = SPULE_B / 2
    # Napfablage
    m['ab_x1'] = m['L'] - ABLAGE_LUFT
    m['ab_x0'] = m['ab_x1'] - ABLAGE_T
    m['ab_z'] = m['zb'] + ABLAGE_H
    m['napf_x'] = (m['ab_x0'] + m['ab_x1']) / 2
    return m


def _ring(m, w, x0, x1, z_min, z_max):
    """Rechteckiger Streifen der Breite 2w um die Drahtmitte der Spule, als Quader, auf z_min..z_max beschnitten."""
    ys, za, zc = m['ys'], m['zs0'], m['zs1']
    roh = [(-ys - w, -ys + w, za - w, zc + w), (ys - w, ys + w, za - w, zc + w),
           (-ys - w, ys + w, za - w, za + w), (-ys - w, ys + w, zc - w, zc + w)]
    out = []
    for y0, y1, z0, z1 in roh:
        z0, z1 = max(z0, z_min), min(z1, z_max)
        if z1 > z0 + 1e-6:
            out.append(('q', x0, x1, y0, y1, z0, z1))
    return out


def _rippen(m, z_min, z_max, ohne_y=None):
    """Klemmrippen an den Kanten eines Deckelstücks zwischen z_min und z_max (Mitte k innerhalb der Kante)."""
    w = DECKEL_B / 2 - DECKEL_SPIEL
    k = RIPPE_D / 2 - DECKEL_SPIEL - DECKEL_PRESS
    ys, za, zc = m['ys'], m['zs0'], m['zs1']
    x0, x1 = m['xv'], m['xn0']
    punkte = []
    # senkrechte Schenkel: freie Länge zwischen den Bändern bzw. bis zur Fuge
    a, e = max(z_min, za + w), min(z_max, zc - w)
    if e - a > 8:
        n = max(1, int(round((e - a) / RIPPE_ABSTAND)))
        for i in range(n):
            z = a + (i + 0.5) * (e - a) / n
            for sy in (1, -1):
                punkte += [(sy * (ys - w + k), z), (sy * (ys + w - k), z)]
    # waagerechte Bänder
    for zm in (za, zc):
        if z_min <= zm - w and zm + w <= z_max:
            n = max(1, int(round(2 * (ys - w) / RIPPE_ABSTAND)))
            for i in range(n):
                y = -(ys - w) + (i + 0.5) * 2 * (ys - w) / n
                for z in (zm - w + k, zm + w - k):
                    if ohne_y is not None and abs(y - ohne_y) < DECKEL_B and z > zm:
                        continue
                    punkte.append((y, z))
    return [('zx', y, z, RIPPE_D, x0, x1) for y, z in punkte]


def _spiegel_y(form):
    if form[0] == 'q':
        _, x0, x1, y0, y1, z0, z1 = form
        return ('q', x0, x1, -y1, -y0, z0, z1)
    raise ValueError(form)


def teile(m):
    """{Name: dict(formen=[(op, form)], druck=Text, runden=[...], aus=bool)}"""
    T = {}
    xv, Y, zt = m['xv'], m['Y'], m['zo1']
    nut_x = (xv - 1, m['xn1'])                                   # Nut ab vor der Vorderseite
    vert_x = (xv - 1, m['xn0'])
    zl0, zl1 = ZULEITUNG_Y - ZULEITUNG_B / 2, ZULEITUNG_Y + ZULEITUNG_B / 2
    schlitz = lambda z0, z1: [('-', ('q', -SCHLITZ_T - STECK_SPIEL, 1, m['s0'], m['s1'], z0, z1)),
                              ('-', ('q', -SCHLITZ_T - STECK_SPIEL, 1, -m['s1'], -m['s0'], z0, z1))]
    duebel = lambda z0, z1: [('-', ('zz', DUEBEL_X, sy * DUEBEL_Y, DUEBEL_LOCH, z0, z1)) for sy in (1, -1)]
    tiefe = DUEBEL[1] / 2 + 1                                    # Lochtiefe je Teil

    # Tor_unten: U aus Pfosten und Schwelle
    f = [('+', ('q', xv, 0, -Y, Y, 0, zt)),
         ('-', ('q', xv - 1, 1, -OEFFNUNG_B / 2, OEFFNUNG_B / 2, m['zo'], zt + 1))]
    f += [('-', q) for q in _ring(m, DECKEL_B / 2, vert_x[0], vert_x[1], -1, zt + 1)]
    f += [('-', q) for q in _ring(m, NUT_B / 2, nut_x[0], nut_x[1], -1, zt + 1)]
    f += schlitz(m['zu'] - 2, zt + 1) + duebel(zt - tiefe, zt + 1)
    T['Tor_unten'] = dict(formen=f, druck='auf der Rückseite liegend, Vorderseite (Nut) oben',
                          runden=[('ecken', TOR_RUNDUNG), ('schwelle_vorn', SCHWELLE_RUNDUNG[0]),
                                  ('schwelle_hinten', SCHWELLE_RUNDUNG[1])])

    # Tor_oben: Querbalken
    f = [('+', ('q', xv, 0, -Y, Y, zt, m['zw']))]
    f += [('-', q) for q in _ring(m, DECKEL_B / 2, vert_x[0], vert_x[1], zt - 1, m['zw'] + 1)]
    f += [('-', ('q', vert_x[0], vert_x[1], ZULEITUNG_Y - DECKEL_B / 2, ZULEITUNG_Y + DECKEL_B / 2,
                 m['zs1'], m['zw'] + 1))]
    f += [('-', q) for q in _ring(m, NUT_B / 2, nut_x[0], nut_x[1], zt - 1, m['zw'] + 1)]
    f += [('-', ('q', nut_x[0], nut_x[1], zl0, zl1, m['zs1'], m['zw'] + 1))]
    f += schlitz(zt - 1, m['zw'] + 1) + duebel(zt - 1, zt + tiefe)
    T['Tor_oben'] = dict(formen=f, druck='auf der Rückseite liegend, Vorderseite oben')

    # Deckel: Streifen über der Nut, an der Fuge 0,2 mm Luft
    w = DECKEL_B / 2 - DECKEL_SPIEL
    f = [('+', q) for q in _ring(m, w, xv, m['xn0'], m['zs0'] - w, zt - 0.2)]
    f += [('+', r) for r in _rippen(m, m['zs0'] - w, zt - 0.2)]
    T['Deckel_unten'] = dict(formen=f, druck='flach, wie er in der Vertiefung liegt')
    f = [('+', q) for q in _ring(m, w, xv, m['xn0'], zt + 0.2, m['zs1'] + w)]
    f += [('+', ('q', xv, m['xn0'], ZULEITUNG_Y - w, ZULEITUNG_Y + w, m['zs1'], m['zw']))]
    f += [('+', r) for r in _rippen(m, zt + 0.2, m['zs1'] + w, ohne_y=ZULEITUNG_Y)]
    T['Deckel_oben'] = dict(formen=f, druck='flach')

    # Boden: Platte mit Randleisten, Schlitz für die Seitenwand
    for name, x0, x1, xr in (('Boden_vorn', 0, PLATTE_L, PLATTE_L), ('Boden_hinten', PLATTE_L, m['x_ende'], m['x_rw'])):
        f = [('+', ('q', x0, x1, -Y, Y, 0, m['zb']))]
        for sy in (1, -1):
            rand = ('q', x0, xr, m['y_rand'], Y, 0, m['z_rand'])
            nut = ('q', x0 - 1, xr + 1, m['s0'], m['s1'], m['zu'], m['z_rand'] + 1)
            f += [('+', rand if sy > 0 else _spiegel_y(rand)), ('-', nut if sy > 0 else _spiegel_y(nut))]
        T[name] = dict(formen=f, druck='Platte unten, Randleisten oben')

    # Seitenwände
    for seite, sy in (('links', 1), ('rechts', -1)):
        for teil, a, e in (('vorn', -SCHLITZ_T, WAND_TEILUNG), ('hinten', WAND_TEILUNG, m['L'])):
            formen = [('+', ('q', a, e, m['y_wand'], m['A'], m['zu'], m['zw'])),
                      ('+', ('q', max(a, 0), min(e, m['x_rw']), m['y_schiene'], m['y_wand'] + 0.01,
                             m['zd'] - SCHIENE_UNTER, m['zw'])),
                      ('-', ('q', a - 1, e + 1, m['y_schiene'] - 1, m['G'], m['zd'], m['zn']))]
            if sy < 0:
                formen = [(op, _spiegel_y(q)) for op, q in formen]
            T['Wand_{}_{}'.format(seite, teil)] = dict(formen=formen, druck='Außenseite unten, Dachnut oben')

    # Rückwand: Platte und Pfosten mit Schlitzen, steht auf Boden_hinten, oben unter dem Dach
    zr = m['zd'] - 0.5
    f = [('+', ('q', m['L'], m['x_ende'], -Y, Y, m['zb'], zr))]
    for sy in (1, -1):
        p = ('q', m['x_rw'], m['L'] + 0.01, m['y_rand'], Y, m['zb'], zr)
        s = ('q', m['x_rw'] - 1, m['L'] + STECK_SPIEL, m['s0'], m['s1'], m['zu'], zr + 1)
        f += [('+', p if sy > 0 else _spiegel_y(p)), ('-', s if sy > 0 else _spiegel_y(s))]
    T['Rueckwand'] = dict(formen=f, druck='auf der Rückseite liegend, Schlitze oben')

    # Napfablage
    T['Napfablage'] = dict(formen=[
        ('+', ('q', m['ab_x0'], m['ab_x1'], -ABLAGE_B / 2, ABLAGE_B / 2, m['zb'], m['ab_z'])),
        ('-', ('zz', m['napf_x'], 0, NAPFMULDE_D, m['ab_z'] - NAPFMULDE_T, m['ab_z'] + 1))],
        druck='aufrecht, Mulde oben')

    # Nur Ansicht
    b0, b1 = BUENDEL
    T['REF_Spule'] = dict(formen=[('+', q) for q in _ring(m, b0 / 2, m['xn0'], m['xn0'] + b1, -100, 1000)], ref=True)
    for name, x0 in (('REF_Dach_vorn', 0), ('REF_Dach_hinten', PLATTE_L)):
        T[name] = dict(formen=[('+', ('q', x0, x0 + PLATTE_L, -PLATTE_B / 2, PLATTE_B / 2,
                                      m['zd'], m['zd'] + PLATTE_D))], ref=True)
    zn = m['ab_z'] - NAPFMULDE_T
    T['REF_Napf'] = dict(formen=[('+', ('kegel', m['napf_x'], 0, NAPF_FUSS_D, NAPF_OBEN_D, zn, zn + NAPF_H))], ref=True)
    z0 = m['zw'] + 30
    T['Bohrlehre_Tor'] = dict(formen=[('+', ('q', xv, 0, -Y, Y, z0, z0 + 2))] + duebel(z0 - 1, z0 + 3),
                              aus=True, druck='flach, nur bei Bedarf')
    return T


def bbox(formen):
    """Umriss der hinzugefügten Formen (x0, x1, y0, y1, z0, z1)."""
    b = [1e9, -1e9, 1e9, -1e9, 1e9, -1e9]
    for op, q in formen:
        if op != '+':
            continue
        if q[0] == 'q':
            ext = q[1:]
        elif q[0] == 'zz':
            _, cx, cy, d, z0, z1 = q
            ext = (cx - d / 2, cx + d / 2, cy - d / 2, cy + d / 2, z0, z1)
        elif q[0] == 'zx':
            _, cy, cz, d, x0, x1 = q
            ext = (x0, x1, cy - d / 2, cy + d / 2, cz - d / 2, cz + d / 2)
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
    zeilen.append('Tor: Öffnung {:.0f} x {:.0f} mm, Schwelle {:.0f} mm über dem Boden des Gangs ({:.0f} mm über dem '
                  'Untergrund)'.format(OEFFNUNG_B, OEFFNUNG_H, m['zo'] - m['zb'], m['zo']))
    zeilen.append('  Spule außen {:.1f} x {:.1f} mm (gemessen), Drahtmitte {:.1f} x {:.1f}'.format(
        SPULE_AUSSEN[0], SPULE_AUSSEN[1], SPULE_B, SPULE_H))
    zeilen.append('  Drahtmitte {:.1f} x {:.1f} mm: Seiten {:.1f} mm neben der Öffnung, unten {:.1f}, oben {:.1f} mm; '
                  'Nut {:.1f} breit, {:.1f} tief hinter dem Deckel {:.1f} x {:.1f}'.format(
                      SPULE_B, SPULE_H, m['ys'] - OEFFNUNG_B / 2, SPULE_UNTER, m['zs1'] - m['zo1'],
                      NUT_B, NUT_T, DECKEL_B, DECKEL_D))
    zeilen.append('  Bündel darf in der Nut {:.1f} mm je Seite von der Sollage abweichen: Außenmaß der Spule '
                  '{:.1f}-{:.1f} x {:.1f}-{:.1f} mm'.format(
                      (NUT_B - BUENDEL[0]) / 2, SPULE_B + BUENDEL[0] - (NUT_B - BUENDEL[0]),
                      SPULE_B + BUENDEL[0] + (NUT_B - BUENDEL[0]), SPULE_H + BUENDEL[0] - (NUT_B - BUENDEL[0]),
                      SPULE_H + BUENDEL[0] + (NUT_B - BUENDEL[0])))
    zeilen.append('Gang innen: {:.0f} mm lang, {:.0f} hoch, {:.0f} breit zwischen den Wänden ({:.0f} an den Dachschienen, '
                  '{:.1f} an den Randleisten)'.format(m['L'], INNEN_H, 2 * m['y_wand'], 2 * m['y_schiene'], 2 * m['y_rand']))
    zeilen.append('  Dachplatten {:.0f} x {:.0f} x {:.0f} stecken je Seite {:.1f} mm in der Nut ({:.1f} hoch), dahinter '
                  '{:.1f} mm Wand'.format(PLATTE_L, PLATTE_B, PLATTE_D, PLATTE_B / 2 - m['y_schiene'],
                                          m['zn'] - m['zd'], m['A'] - m['G']))
    zeilen.append('  Seitenwände {:.0f} mm, Dachschiene {:.0f} mm, unten {:.0f} mm tief in der Randleiste; '
                  'Napfablage {:.0f} x {:.0f} x {:.0f}, Napfmulde Ø {:.0f}'.format(
                      WAND_D, SCHIENE_D, RAND_NUT, ABLAGE_B, ABLAGE_T, ABLAGE_H, NAPFMULDE_D))
    zeilen.append('Außen {:.0f} x {:.1f} x {:.0f} mm (lang x breit x hoch)'.format(
        m['x_ende'] - m['xv'], 2 * m['Y'], m['zw']))

    w = DECKEL_B / 2
    for name, wert, mindest in (
            ('Wand hinter der Dachnut', m['A'] - m['G'], 2.5),
            ('Dachplatte in der Nut', PLATTE_B / 2 - m['y_schiene'], 3.0),
            ('Tor: unter der Deckelvertiefung', m['zs0'] - w, 3.0),
            ('Tor: Deckelvertiefung bis Schwelle', m['zo'] - (m['zs0'] + w), 3.0),
            ('Tor: Deckelvertiefung bis Öffnung seitlich', m['ys'] - w - OEFFNUNG_B / 2, 3.0),
            ('Tor: Deckelvertiefung bis Öffnung oben', m['zs1'] - w - m['zo1'], 3.0),
            ('Tor: über der Deckelvertiefung', m['zw'] - (m['zs1'] + w), 3.0),
            ('Tor: Deckelvertiefung bis Außenkante', m['Y'] - (m['ys'] + w), 3.0),
            ('Tor: Nut bis Wandschlitz (x)', -SCHLITZ_T - STECK_SPIEL - m['xn1'], 3.0),
            ('Tor: Dübelloch bis Nut (x)', DUEBEL_X - DUEBEL_LOCH / 2 - m['xn1'], 2.0),
            ('Tor: Dübelloch bis Wandschlitz (x)', -SCHLITZ_T - STECK_SPIEL - (DUEBEL_X + DUEBEL_LOCH / 2), 2.0),
            ('Tor: Dübelloch bis Öffnung', DUEBEL_Y - DUEBEL_LOCH / 2 - OEFFNUNG_B / 2, 2.5),
            ('Tor: Dübelloch über Tor_oben', m['zw'] - (m['zo1'] + DUEBEL[1] / 2 + 1), 3.0),
            ('Randleiste: Wände neben dem Schlitz', RAND_WAND, 2.0)):
        if wert < mindest - 1e-9:
            fehler.append('{}: {:.2f} mm (mindestens {:.1f})'.format(name, wert, mindest))
    if WAND_TEILUNG >= PLATTE_L - 20 and WAND_TEILUNG <= PLATTE_L + 20:
        fehler.append('Fuge der Seitenwände liegt bei der Fuge von Boden und Dach')
    if abs(DUEBEL_Y - abs(ZULEITUNG_Y)) < DUEBEL_LOCH / 2 + ZULEITUNG_B / 2 + 2 and \
            DUEBEL_X - DUEBEL_LOCH / 2 < m['xn1'] + 2:
        fehler.append('Dübelloch trifft den Zuleitungskanal')

    zeilen.append('Teile (Druck auf dem A1, Bauraum {:.0f} mm):'.format(BAURAUM))
    for name, t in T.items():
        if t.get('ref'):
            continue
        x0, x1, y0, y1, z0, z1 = bbox(t['formen'])
        masse_ = sorted((x1 - x0, y1 - y0, z1 - z0), reverse=True)
        zeilen.append('  {:20s} {:5.0f} x {:5.0f} x {:5.1f} mm  {}'.format(name, *masse_, t.get('druck', '')))
        if masse_[1] > BAURAUM or masse_[0] > BAURAUM:
            fehler.append('{} passt nicht auf das Druckbett ({:.0f} x {:.0f} mm)'.format(name, masse_[0], masse_[1]))
    return zeilen, fehler


def _innen(t, P, np):
    """Punkte P (n, 3) innerhalb des Teils t (Formen der Reihe nach)."""
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    drin = np.zeros(len(P), bool)
    for op, q in t['formen']:
        if q[0] == 'q':
            _, x0, x1, y0, y1, z0, z1 = q
            k = (x > x0) & (x < x1) & (y > y0) & (y < y1) & (z > z0) & (z < z1)
        elif q[0] == 'zz':
            _, cx, cy, d, z0, z1 = q
            k = ((x - cx) ** 2 + (y - cy) ** 2 < (d / 2) ** 2) & (z > z0) & (z < z1)
        elif q[0] == 'zx':
            _, cy, cz, d, x0, x1 = q
            k = ((y - cy) ** 2 + (z - cz) ** 2 < (d / 2) ** 2) & (x > x0) & (x < x1)
        else:
            _, cx, cy, d0, d1, z0, z1 = q
            r = d0 / 2 + (d1 - d0) / 2 * (z - z0) / (z1 - z0)
            k = ((x - cx) ** 2 + (y - cy) ** 2 < r ** 2) & (z > z0) & (z < z1)
        drin = (drin | k) if op == '+' else (drin & ~k)
    return drin


def ueberschneidungen(h=0.25):
    """Alle Teile paarweise auf gemeinsames Volumen prüfen (Raster h mm, nur außerhalb von Fusion, numpy).
    Klemmrippen drücken absichtlich in die Vertiefung und bleiben außen vor."""
    import numpy as np
    m = masse()
    T = teile(m)
    ohne_rippen = {n: dict(t, formen=[f for f in t['formen'] if f[1][0] != 'zx']) for n, t in T.items()
                   if not t.get('aus')}
    # Freiraum für die Katze: Öffnung im Tor und Gang bis zur Napfablage
    frei = {'FREI_Oeffnung': dict(formen=[('+', ('q', m['xv'], 0, -OEFFNUNG_B / 2, OEFFNUNG_B / 2,
                                                 m['zo'], m['zo1']))]),
            'FREI_Gang': dict(formen=[('+', ('q', 0, m['ab_x0'], -min(m['y_rand'], m['y_schiene']),
                                               min(m['y_rand'], m['y_schiene']), m['zb'], m['zd']))])}
    namen = list(ohne_rippen) + list(frei)
    alle = dict(ohne_rippen, **frei)
    ergebnis = []
    for i, a in enumerate(namen):
        for b in namen[i + 1:]:
            if a.startswith('FREI') and b.startswith('FREI'):
                continue
            ba, bb = bbox(alle[a]['formen']), bbox(alle[b]['formen'])
            lo = [max(ba[2 * k], bb[2 * k]) for k in range(3)]
            hi = [min(ba[2 * k + 1], bb[2 * k + 1]) for k in range(3)]
            if any(hi[k] - lo[k] < 1e-6 for k in range(3)):
                continue
            achsen = [np.arange(lo[k] + h / 2, hi[k], h) for k in range(3)]
            if any(len(ax) == 0 for ax in achsen):
                continue
            n = 0
            for xs in np.array_split(achsen[0], max(1, len(achsen[0]) // 40)):
                X, Yg, Z = np.meshgrid(xs, achsen[1], achsen[2], indexing='ij')
                P = np.stack([X.ravel(), Yg.ravel(), Z.ravel()], -1)
                n += int((_innen(alle[a], P, np) & _innen(alle[b], P, np)).sum())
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
            (_kante_bei(k, y=OEFFNUNG_B / 2) or _kante_bei(k, y=-OEFFNUNG_B / 2))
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
        if round(x_mm, 3) in self._ebenen:
            return self._ebenen[round(x_mm, 3)]
        ebenen = self.root.constructionPlanes
        for vz in (1, -1):
            pi = ebenen.createInput()
            pi.setByOffset(self.root.yZConstructionPlane, VI('{} mm'.format(vz * x_mm)))
            e = ebenen.add(pi)
            if abs(e.geometry.origin.x * 10 - x_mm) < 0.01:
                e.isLightBulbOn = False
                self._ebenen[round(x_mm, 3)] = e
                return e
            e.deleteMe()
        raise RuntimeError('Ebene bei x = {} mm nicht anlegbar'.format(x_mm))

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
        'Spule: SPULE_AUSSEN ist gemessen (01.12.2026). Ändert sie sich (neu gewickelt, anders abgebunden), dort '
        'eintragen. Erst Tor_oben drucken (klein) und Bündel und Deckel darin probieren.',
        'Druck: PETG, Schicht 0,2 mm, ohne Stützen, Lage je Teil in der Liste oben. Die Schlitze auf der '
        'Rückseite der Torteile und der Rückwand liegen auf dem Bett (Brücke 4,4 mm). REF_ nicht drucken, '
        'Bohrlehre_Tor (ausgeblendet) nur bei Bedarf.',
        'Kaufteile: 2 Holzdübel {:.0f} x {:.0f} (Tor_unten an Tor_oben, Löcher Ø {:.1f}, je {:.0f} mm tief), '
        'die zwei Polycarbonatplatten 214 x 236 x 4. Kein Metall am Tor.'.format(
            DUEBEL[0], DUEBEL[1], DUEBEL_LOCH, DUEBEL[1] / 2 + 1),
        'Zusammenbau: Boden_vorn und Boden_hinten hintereinander, Tor_unten mit der Rückseite an Boden_vorn. '
        'Seitenwände von oben in die Randleisten und vorn in die Schlitze von Tor_unten (Fuge der Wände bei '
        'x = {:.0f} mm, hinten die langen). Dübel einleimen oder stecken, Tor_oben aufsetzen. Rückwand von oben '
        'über die Wandenden schieben. Napfablage hinein, Dachplatten von hinten in die Dachnuten schieben.'.format(WAND_TEILUNG),
        'Spule: Bündel von vorn in die Nut drücken, Ecken zuerst. Zuleitung verdrillt im Kanal oben rechts '
        '(von vorn gesehen) nach oben. Deckel_unten und Deckel_oben eindrücken (Klemmrippen). Zu stramm: '
        'DECKEL_PRESS auf 0,1, zu lose: auf 0,2.',
        'Napf füllen: hintere Dachplatte nach hinten herausziehen. Die Katze kommt nur durch das Tor hinein '
        'und hinaus, die Spule liest beim Hinein- und beim Hinausgehen.',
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
