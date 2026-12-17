"""Kastenfalle: Wie steif ist der Wickelrahmen der Napfspule? (Rev. 36/37, 11.–14.12.2026)

Anlass: Rückmeldung des Entwicklers (11.12.2026): „Der Wickelrahmen ist sehr
wackelig. Ich brauche einen stabileren Rahmen.“

Das Skript rechnet den gedruckten Rahmen als ebenen Rahmen aus Balken
(Raumrahmen, 6 Freiheitsgrade je Knoten, Elemente ca. 5 mm). Jeder Abschnitt
des Umfangs bekommt seinen Querschnitt aus Rechtecken: in den Spulennuten,
an den Seitenschenkeln in der Vertiefung, unten und oben mit Füllstück, am
Steg unter dem Dach. An den Stößen trägt auf 2 mm nur die andere Lage (die
Stoßflächen und die Schwalbenschwänze seit Rev. 37 zählen nicht). Biegesteifigkeit aus den Flächenmomenten,
Drillsteifigkeit als Summe der Rechtecke (Roark), also eher zu klein: Die
Teile sind verklebt und tragen zusammen mehr. Der Klebespalt (0,2 mm) zählt
nicht.

Drei Lastfälle, je 1 N:
- verdrillen: drei Ecken gehalten, die vierte aus der Ebene gedrückt
  (der Rahmen in der Hand, windschief)
- kippen: unten zwischen den Seitenwänden fest (Rahmen steht in der
  Bodennut, Zusammenbau Schritt 2), oben in der Mitte nach vorn gedrückt
- schieben: wie kippen, aber oben quer in der Rahmenebene gedrückt (aus dem
  Rechteck wird ein Parallelogramm)

Werkstoff PETG gedruckt grob E = 1800 N/mm², G = 650 N/mm² (nicht gemessen).
Die Wege in mm je N sind deshalb nur Größenordnungen, belastbar ist der
Vergleich der Varianten. Gemessen ist nichts.

Ergebnis (11.12.2026):
- Rev. 35 ist an den vier Ecken weich: In den Spulennuten (6 mm) ist der
  Rahmen 5,4 x 5,5 mm stark und ein nach außen offenes C. Drillsteifigkeit
  dort ca. 8 mm⁴, an den Seitenschenkeln ca. 110. Die Ecken wirken wie
  Gelenke. Eine Rippe an den Seiten allein bringt deshalb fast nichts.
- Rev. 36: Spulennut 18 mm (drei Gänge mit dem 6-mm-Fräser, mittig), Rahmen
  überall 17,4 mm, Rippe vorn an den Seitenschenkeln 10 mm. Gegen Verdrehen
  ca. 17-mal, gegen Kippen ca. 38-mal, in der Ebene ca. 6-mal so steif.
- Rev. 37 (14.12.2026, Steckverbindungen): Der Steg reicht so tief wie die
  Füllstücke unter den Oberholmen (18,5 statt 10,5 mm), die hintere Lage hat
  an den Seitenschenkeln auch eine Rippe. Laut Modell etwas steifer als Rev. 36
  (Zahlen: --varianten). Schwalbenschwänze und Stifte halten den Rahmen auch
  ohne Kleber zusammen, steifer machen sie ihn hier nicht.

Aufruf:  python3 wickelrahmen.py           (numpy)
         python3 wickelrahmen.py --varianten   zusätzlich Zwischenstufen
"""
import argparse
import importlib.util
import os
import re
import sys
import types

import numpy as np

E, G = 1800.0, 650.0          # N/mm², PETG gedruckt, grob
ELEMENT = 5.0                 # mm
STOSS = 2.0                   # mm, an einem Stoß trägt nur die andere Lage
KASTENFALLE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'cad', 'Kastenfalle',
                           'Kastenfalle.py')


# --------------------------------------------------------------------------- Querschnitte

def beta(b, t):
    """Drillwert eines Rechtecks b x t (b >= t) nach Roark: J = beta * b * t³."""
    if t > b:
        b, t = t, b
    q = b / t
    return (1 / 3) * (1 - 0.63 / q + 0.052 / q ** 5)


def quersch(rechtecke):
    """Rechtecke (u0, u1, r0, r1) in mm, u = quer zur Rahmenebene (x im CAD),
    r = in der Rahmenebene nach außen. Gibt A, Iu (Biegung aus der Ebene),
    Ir (Biegung in der Ebene), J (Drillung)."""
    a = [(u1 - u0) * (r1 - r0) for u0, u1, r0, r1 in rechtecke]
    A = sum(a)
    uc = sum(f * (u0 + u1) / 2 for f, (u0, u1, _, _) in zip(a, rechtecke)) / A
    rc = sum(f * (r0 + r1) / 2 for f, (_, _, r0, r1) in zip(a, rechtecke)) / A
    Iu = Ir = J = 0.0
    for u0, u1, r0, r1 in rechtecke:
        b, h = u1 - u0, r1 - r0
        Iu += h * b ** 3 / 12 + b * h * ((u0 + u1) / 2 - uc) ** 2
        Ir += b * h ** 3 / 12 + b * h * ((r0 + r1) / 2 - rc) ** 2
        J += beta(b, h) * max(b, h) * min(b, h) ** 3
    return dict(A=A, Iu=Iu, Ir=Ir, J=J)


def querschnitte(p):
    """Querschnitte des Rahmens aus den Maßen p (mm). r = 0 an der Innenseite
    des Rahmens (zur Seitenwand bzw. zum Fallenraum ohne Füllstück)."""
    x0, kx0, kx1 = p['x0'], p['kx0'], p['kx1']
    xn, xs = p['x1_nut'], p['x1_seite']          # hinten in den Nuten bzw. an Seite und Steg
    d, g, sp = p['d'], p['grund'], p['spalt']
    wand = [(x0, kx0, 0, d)]
    nut_v = wand + [(kx0, kx1, 0, g)]
    nut_h = [(kx1, xn, 0, d)]
    rippe = [(p['rippe_u'][0], p['rippe_u'][1], d, d + p['rippe'])] if p['rippe'] else []
    seite_v = wand + [(kx0, xs, 0, g)] + rippe
    seite_h = [(kx1, xs, g + sp, d)]
    if p.get('rippe_h'):
        seite_h = seite_h + [(p['rippe_hu'][0], p['rippe_hu'][1], d, d + p['rippe_h'])]
    fb, ft = p['fuell_unten'], p['fuell_oben']   # Füllstück bis zur Holzfläche (r < 0 als r 0..f)
    bf_v = [(x0, kx1, 0, fb + g), (x0, kx0, fb + g, fb + d)]
    bf_h = [(kx1, xn, 0, fb + d)]
    tf_v = [(x0, kx1, 0, ft + g), (x0, kx0, ft + g, ft + d)]
    tf_h = [(kx1, xn, 0, ft + d)]
    h, sf = p['steg_h'], p.get('steg_f', 0.0)
    if sf > 0:
        # Rev. 37: Steg so tief wie die Füllstücke, die Lagen liegen flächig aneinander
        steg_v = [(x0, kx1, 0, sf + g), (x0, kx0, sf + g, sf + h)]
        steg_h = [(kx1, xs, 0, sf + h)]
    else:
        steg_v = [(x0, kx0, 0, h), (kx0, xs, 0, g)]
        steg_h = [(kx1, xs, g + sp, h)]
    roh = dict(nut_v=nut_v, nut_h=nut_h, seite_v=seite_v, seite_h=seite_h, bf_v=bf_v, bf_h=bf_h,
               tf_v=tf_v, tf_h=tf_h, steg_v=steg_v, steg_h=steg_h)
    q = {k: quersch(v) for k, v in roh.items()}
    for k in ('nut', 'seite', 'bf', 'tf', 'steg'):
        q[k] = quersch(roh[k + '_v'] + roh[k + '_h'])
    return q


# --------------------------------------------------------------------------- Balken

def balken_k(L, s):
    """Steifigkeitsmatrix eines Balkens (lokal: 1 längs, 2 aus der Ebene, 3 in der Ebene)."""
    k = np.zeros((12, 12))
    ea, gj = E * s['A'] / L, G * s['J'] / L
    for (i, j), v in {(0, 0): ea, (0, 6): -ea, (6, 0): -ea, (6, 6): ea,
                      (3, 3): gj, (3, 9): -gj, (9, 3): -gj, (9, 9): gj}.items():
        k[i, j] += v
    for dofs, ei, vz in (([1, 5, 7, 11], E * s['Iu'], 1), ([2, 4, 8, 10], E * s['Ir'], -1)):
        m = ei / L ** 3 * np.array([[12, vz * 6 * L, -12, vz * 6 * L],
                                    [vz * 6 * L, 4 * L * L, -vz * 6 * L, 2 * L * L],
                                    [-12, -vz * 6 * L, 12, -vz * 6 * L],
                                    [vz * 6 * L, 2 * L * L, -vz * 6 * L, 4 * L * L]])
        k[np.ix_(dofs, dofs)] += m
    return k


def rahmen(abschnitte):
    """abschnitte: [((y0, z0), (y1, z1), querschnitt)] entlang des Umfangs.
    Gibt Knoten und Gesamtsteifigkeit zurück (x = aus der Ebene)."""
    knoten, elemente = [], []

    def kn(p):
        for i, q in enumerate(knoten):
            if abs(q[0] - p[0]) < 1e-6 and abs(q[1] - p[1]) < 1e-6:
                return i
        knoten.append(p)
        return len(knoten) - 1

    for p0, p1, s in abschnitte:
        n = max(1, int(np.ceil(np.hypot(p1[0] - p0[0], p1[1] - p0[1]) / ELEMENT)))
        pts = [(p0[0] + (p1[0] - p0[0]) * k / n, p0[1] + (p1[1] - p0[1]) * k / n) for k in range(n + 1)]
        for a, b in zip(pts, pts[1:]):
            elemente.append((kn(a), kn(b), s))
    K = np.zeros((6 * len(knoten), 6 * len(knoten)))
    for i, j, s in elemente:
        P0, P1 = np.array([0.0, *knoten[i]]), np.array([0.0, *knoten[j]])
        L = np.linalg.norm(P1 - P0)
        e1 = (P1 - P0) / L
        e2 = np.array([1.0, 0, 0])
        R = np.array([e1, e2, np.cross(e1, e2)])
        T = np.kron(np.eye(4), R)
        idx = [6 * i + q for q in range(6)] + [6 * j + q for q in range(6)]
        K[np.ix_(idx, idx)] += T.T @ balken_k(L, s) @ T
    return knoten, K


def loesen(knoten, K, fest, last):
    nah = lambda p: min(range(len(knoten)), key=lambda i: np.hypot(knoten[i][0] - p[0], knoten[i][1] - p[1]))
    fest_dofs = set()
    for p, dofs in fest:
        for i in ([nah(p)] if not callable(p) else [i for i, q in enumerate(knoten) if p(q)]):
            fest_dofs |= {6 * i + d for d in dofs}
    (pl, dl), = last
    i_last = nah(pl)
    F = np.zeros(K.shape[0])
    F[6 * i_last + dl] = 1.0
    frei = [d for d in range(K.shape[0]) if d not in fest_dofs]
    u = np.zeros(K.shape[0])
    u[frei] = np.linalg.solve(K[np.ix_(frei, frei)], F[frei])
    return u[6 * i_last + dl]


# --------------------------------------------------------------------------- Rahmen

def umfang(p, q, stoesse=True):
    """Abschnitte entlang des Umfangs (Drahtmitte der Schenkel) mit den
    Querschnitten q. Stöße wie im CAD: vordere Lage oben und unten in der
    Mitte und an den Seiten bei zm, hintere Lage um versatz daneben (oben nach
    rechts, unten nach links, links höher, rechts tiefer); y + = links."""
    Y, ZB, ZT, ZM, v = p['Y'], p['ZB'], p['ZT'], p['zm'], p['versatz']
    fy, hy, iy, kz0, kz1 = p['fy'], p['hy'], p['iy'], p['kz0'], p['kz1']
    ab = []

    def strecke(a, b, fest_koord, waagrecht, normal, stoss_liste):
        cur = a
        for s, typ in sorted(stoss_liste if stoesse else []):
            for (u0, u1, art) in ((cur, s - STOSS / 2, normal), (s - STOSS / 2, s + STOSS / 2, typ)):
                ab.append((((u0, fest_koord), (u1, fest_koord)) if waagrecht else
                           ((fest_koord, u0), (fest_koord, u1))) + (q[art],))
            cur = s + STOSS / 2
        ab.append((((cur, fest_koord), (b, fest_koord)) if waagrecht else
                   ((fest_koord, cur), (fest_koord, b))) + (q[normal],))

    # unten: vorn Stoß bei 0 (dort trägt die hintere Lage), hinten bei -versatz (links ist +)
    strecke(-Y, -iy, ZB, True, 'nut', [])
    strecke(-iy, -fy, ZB, True, 'nut', [])
    strecke(-fy, fy, ZB, True, 'bf', [(0.0, 'bf_h'), (v, 'bf_v')])
    strecke(fy, Y, ZB, True, 'nut', [])
    for y, zh in ((Y, ZM + v), (-Y, ZM - v)):
        strecke(ZB, kz0, y, False, 'nut', [])
        strecke(kz0, kz1, y, False, 'seite', [(ZM, 'seite_h'), (zh, 'seite_v')])
        strecke(kz1, ZT, y, False, 'nut', [])
    strecke(-Y, -fy, ZT, True, 'nut', [])
    strecke(-fy, -hy, ZT, True, 'tf', [])
    strecke(-hy, hy, ZT, True, 'steg', [(-v, 'steg_v'), (0.0, 'steg_h')])
    strecke(hy, fy, ZT, True, 'tf', [])
    strecke(fy, Y, ZT, True, 'nut', [])
    return ab


def lastfaelle(p, ab):
    knoten, K = rahmen(ab)
    Y, ZB, ZT, fy = p['Y'], p['ZB'], p['ZT'], p['fy']
    verdrillen = loesen(knoten, K, [((-Y, ZB), (0, 1, 2)), ((Y, ZB), (0, 2)), ((-Y, ZT), (0,))],
                        [((Y, ZT), 0)])
    unten = (lambda q: abs(q[1] - ZB) < 1e-6 and abs(q[0]) <= fy, range(6))
    kippen = loesen(knoten, K, [unten], [((0.0, ZT), 0)])
    schieben = loesen(knoten, K, [unten], [((0.0, ZT), 1)])
    return verdrillen, kippen, schieben


# --------------------------------------------------------------------------- Maße

def modell_masse():
    """Maße des aktuellen CAD-Modells (cad/Kastenfalle/Kastenfalle.py, Standardwerte)."""
    adsk = types.ModuleType('adsk')
    core, fusion = types.ModuleType('adsk.core'), types.ModuleType('adsk.fusion')
    fusion.FeatureOperations = types.SimpleNamespace(NewBodyFeatureOperation='NEU',
                                                     JoinFeatureOperation='DAZU', CutFeatureOperation='WEG')
    adsk.core, adsk.fusion = core, fusion
    sys.modules.update({'adsk': adsk, 'adsk.core': core, 'adsk.fusion': fusion})
    spec = importlib.util.spec_from_file_location('Kastenfalle', KASTENFALLE)
    kf = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kf)
    w = {}

    def ev(a):
        return float(eval(re.sub(r'\b(mm|deg)\b', '', a), {'__builtins__': {}}, w))

    for e in kf.PARAMETER:
        w[e[0]] = ev(e[1])
    for name, ausdruck, _ in kf.ABGELEITET + kf.STELLUNG:
        w[name] = ev(ausdruck)
    p = dict(x0=w['sr_x0'], kx0=w['sr_kx0'], kx1=w['sr_kx1'], x1_nut=w['sr_x1'], x1_seite=w['sr_x1'],
             d=w['sr_d'], grund=w['sr_grund'], spalt=w['sr_kl_spiel'], rippe=w['sr_rippe'],
             rippe_u=(w['sr_x0'], w['sr_rx1']), fuell_unten=w['sr_fz0'] - w['sr_ui'],
             fuell_oben=w['sr_oi'] - w['sr_fz1'], steg_h=w['sr_z2'] - w['sr_oi'],
             Y=(w['sr_iy'] + w['sr_y']) / 2, ZB=(w['sr_z0'] + w['sr_ui']) / 2, ZT=(w['sr_oi'] + w['sr_z1']) / 2,
             zm=w['sr_zm'], versatz=w['sr_versatz'], fy=w['sr_fy'], hy=w['sr_hy'], iy=w['sr_iy'],
             kz0=w['sr_kz0'], kz1=w['sr_kz1'], rev=kf.REVISION, bn_b=w['bn_b'],
             steg_f=w['sr_oi'] - w.get('sr_sz0', w['sr_oi']),
             rippe_h=w['sr_rippe'] if 'sr_rx2' in w else 0.0,
             rippe_hu=(w.get('sr_rx2', 0.0), w['sr_x1']))
    return p


def rev36(p):
    """Rev. 36 aus den aktuellen Maßen: Steg nur über dem Kanalgrund, Rippe nur vorn."""
    return dict(p, steg_f=0.0, rippe_h=0.0, rev=36)


def rev35(p):
    """Rev. 35 aus den aktuellen Maßen: Spulennut 6 mm, Rahmen in den Nuten
    5,4 mm (572,3 bis 577,7), Klebezunge und Steg bis 584,3, keine Rippe."""
    q = dict(p)
    q.update(x0=572.3, x1_nut=577.7, x1_seite=584.3, rippe=0.0, rippe_u=None, rev=35, bn_b=6.0,
             steg_f=0.0, rippe_h=0.0)
    return q


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--varianten', action='store_true', help='Zwischenstufen zeigen')
    arg = ap.parse_args()
    akt = modell_masse()
    alt = rev35(akt)
    zeilen = [('Rev. 35 (Spulennut 6, ohne Rippe)', alt),
              ('Rev. 36 (Spulennut 18, Rippe vorn)', rev36(akt)),
              ('Rev. {} (tiefer Steg, Rippe vorn und hinten)'.format(akt['rev']), akt)]
    if arg.varianten:
        zeilen.insert(2, ('Rev. 36 + tiefer Steg', dict(rev36(akt), steg_f=akt['steg_f'])))
        zeilen.insert(3, ('Rev. 36 + Rippe hinten', dict(rev36(akt), rippe_h=akt['rippe_h'])))
        # Rippe ohne breitere Nut: Vor dem Kanal ist kein Platz, sie säße hinter dem Abdeckstreifen
        zeilen.insert(1, ('Rev. 35 + Rippe 10 hinten (Holz wie Rev. 35)', dict(alt, rippe=10.0,
                                                                                rippe_u=(578.0, 584.3))))
        zeilen.insert(2, ('Rev. 36 ohne Rippe', dict(rev36(akt), rippe=0.0)))
    print('Wickelrahmen der Napfspule: Weg je N (PETG grob, nur zum Vergleich)\n')
    print('  {:44s} {:>10s} {:>10s} {:>10s}'.format('', 'verdrillen', 'kippen', 'schieben'))
    ergebnisse = []
    for name, p in zeilen:
        r = lastfaelle(p, umfang(p, querschnitte(p)))
        ergebnisse.append(r)
        print('  {:44s} {:7.1f} mm {:7.1f} mm {:7.1f} mm'.format(name, *r))
    a, b = ergebnisse[0], ergebnisse[-1]
    print('\n  Rev. {} gegen Rev. 35: verdrillen {:.0f}-mal, kippen {:.0f}-mal, schieben {:.0f}-mal so steif'.format(
        akt['rev'], a[0] / b[0], a[1] / b[1], a[2] / b[2]))
    c = lastfaelle(rev36(akt), umfang(rev36(akt), querschnitte(rev36(akt))))
    print('  Rev. {} gegen Rev. 36: verdrillen {:.2f}-mal, kippen {:.2f}-mal, schieben {:.2f}-mal so steif'.format(
        akt['rev'], c[0] / b[0], c[1] / b[1], c[2] / b[2]))
    print('\nQuerschnitte (mm², mm⁴): Iu aus der Ebene, Ir in der Ebene, J Drillung')
    for name, p in (zeilen[0], zeilen[-1]):
        print('  ' + name)
        q = querschnitte(p)
        for k, titel in (('nut', 'in den Spulennuten (Ecken)'), ('seite', 'Seitenschenkel (Vertiefung)'),
                         ('bf', 'unten mit Füllstück'), ('tf', 'unter dem Oberholm mit Füllstück'),
                         ('steg', 'Steg unter dem Dach')):
            s = q[k]
            print('    {:34s} A {:6.1f}  Iu {:7.0f}  Ir {:7.0f}  J {:6.0f}'.format(titel, s['A'], s['Iu'], s['Ir'], s['J']))


if __name__ == '__main__':
    main()
