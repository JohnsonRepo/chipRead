#!/usr/bin/env python3
"""Messstativ für die Chipdosen: Passungen prüfen und Druckteile als 3MF für Bambu Studio, ohne Fusion.

Messstativ.py ist die einzige Quelle der Maße. Dieses Skript macht aus seinen Extrusionen Netze
(manifold3d), prüft damit den Zusammenbau, dreht die Teile in Drucklage und setzt sie auf zwei Platten
des Bambu Lab A1 (Schreiber und Prüfungen der 3MF aus cad/Kastenfalle/wickelrahmen_3mf.py).

  druck/Messstativ_Druckteile.3mf   Bambu-Studio-Projekt, ohne Stützen: Platte 1 Fuß, Schieber und
                                    beide Halter, Platte 2 die Säule allein (so lässt sich die Skala
                                    mit einem Filamentwechsel zweifarbig drucken)
  druck/Messstativ_Platten.svg      Draufsicht der Platten
  ansichten.svg                     Stativ von vorn, Schnitte durch Schieber und Halter

Prüfungen:
  - Netze gleich dem Modell (Stichproben), jedes Teil ein zusammenhängender Körper
  - Balken im Fuß: berührt nur die Klemmrippen
  - Schieber auf der Säule von der tiefsten bis zur höchsten Stellung: berührt nur die Nocke der Feder,
    liegt mit beiden Lippen an, stößt nicht an den Fuß
  - Halter auf dem Zapfen in allen zwölf Stellungen: klemmt nur in der Klemmzone, sonst nirgends
  - Dose im Halter: berührt nur die Nocke, auch beim Einschieben; Deckel lässt sich nicht anheben
  - Halter mit Dose in allen Stellungen frei von Arm, Säule, Fuß und Tisch
  - Stativ passt in die flach liegende Napfspule (Öffnung aus dem Modell der Kastenfalle)
  - Drucklage: nichts flacher als 45°, keine Fläche ohne Halt in der Schicht darunter, außer an den
    Stellen in AUSNAHMEN
  - 3MF nach dem Schreiben wieder gelesen

Aufruf:  python3 messstativ_3mf.py          (braucht: pip install manifold3d numpy)
Öffnen in Bambu Studio mit Datei > Projekt öffnen. Die Datei enthält keine Drucker- oder
Filamenteinstellungen (PETG, 0,2 mm Schichthöhe), nur für den Fuß 100 % Füllung und für die
beiden Halter 4 mm Rand (Brim).
"""
import math
import os
import random
import sys
from xml.sax.saxutils import escape

import numpy as np

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
sys.path.insert(0, os.path.join(HIER, '..', 'Kastenfalle'))
import Messstativ as ms                                    # noqa: E402
import wickelrahmen_3mf as w3                              # noqa: E402

mf = w3.mf
AUSGABE = os.path.join(HIER, 'druck')
DATEI = 'Messstativ_Druckteile.3mf'
VORSCHAU = 'Messstativ_Platten.svg'
SCHICHT = 0.2
STICHPROBEN = 20000

LIEGEND = ((1, 0, 0), (0, 0, 1), (0, -1, 0))               # Vorderseite nach oben: Säule, Schieber
STEHEND = ((0, 0, 1), (0, -1, 0), (1, 0, 0))               # geschlossenes Ende unten: Halter
FLACH = ((1, 0, 0), (0, 1, 0), (0, 0, 1))                  # Fuß
DRUCKLAGE = {'Saeule': LIEGEND, 'Schieber': LIEGEND, 'Fuss': FLACH, 'Halter_2x12': STEHEND, 'Halter_1_4x8': STEHEND}
# Platten: Name, dann je Teil (Drehung auf der Platte in Grad, Mitte, Beschriftung in der Vorschau)
PLATTEN = [
    ('Fuß, Schieber, Halter', {
        'Fuss': (0, (110.0, 94.0), 'Fuß'),
        'Schieber': (0, (122.0, 183.0), 'Schieber'),
        'Halter_2x12': (0, (185.0, 70.0), '2x12'),
        'Halter_1_4x8': (0, (185.0, 115.0), '1,4x8'),
    }),
    ('Säule mit Skala', {'Saeule': (0, (128.0, 128.0), 'Säule')}),
]
w3.art = lambda name: name                                 # Einstellungen je Objekt nach dem Teilenamen
RAND = {'brim_type': 'outer_only', 'brim_width': '4'}      # die Halter stehen hoch auf wenig Fläche
w3.OBJEKT_EINSTELLUNGEN = {'Fuss': {'sparse_infill_density': '100%'},      # Gewicht gegen Kippen
                           'Halter_2x12': RAND, 'Halter_1_4x8': RAND}
FARBEN = {'Saeule': '#d5d8dc', 'Schieber': '#7fb3d5', 'Fuss': '#aeb6bf', 'Halter_2x12': '#f0b27a',
          'Halter_1_4x8': '#f0b27a', 'Dose': '#82e0aa', 'Chip': '#c0392b'}
# Stellen, die in Drucklage überhängen dürfen (Teil des Op-Namens -> Grund)
AUSNAHMEN = {
    'Klemmrippen_': 'Klemmrippen im Schlitz, stehen 0,25 mm vor',
    'Beschriftung': 'Gravur 0,6 mm tief in der senkrechten Lippe',
    'Zwoelfkant_': 'Absätze im Zwölfkant der Backen',
}


# --- Netze aus den Ops ----------------------------------------------------------------------------

def orientiert(poly, aussen):
    """Außen gegen, Löcher im Uhrzeigersinn (Füllregel „positiv“ von manifold3d)."""
    f = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1]))
    return poly if (f > 0) == aussen else poly[::-1]


def op_netz(op):
    q = mf.CrossSection([orientiert(p, True) for p in op['polygone']] + [orientiert(p, False) for p in op['innen']])
    for cu, cv, d in op['kreise']:
        q = q + mf.CrossSection.circle(d / 2.0, w3.segmente(d)).translate([cu, cv])
    lo, _ = ms.n_bereich(op)
    k = mf.Manifold.extrude(q, op['tiefe'])
    iu, iv, inn = ms.ACHSEN[op['ebene']]
    m = np.zeros((3, 4))
    m[iu, 0] = m[iv, 1] = m[inn, 2] = 1.0
    m[inn, 3] = lo
    k = k.transform(m)
    if k.status() != mf.Error.NoError or k.is_empty() or k.volume() <= 0:
        sys.exit('{}: Netz ungültig'.format(op['name']))
    return k


def netz(teil, ohne=()):
    k = None
    for op in teil['ops']:
        if op['name'].startswith(tuple(ohne)) and ohne:
            continue
        n = op_netz(op)
        k = n if k is None else (k - n if op['op'] == 'weg' else k + n)
    return k


def vergleichen(name, teil, k):
    """Netz gegen das Modell (ms.im_teil) an Stichproben, ein zusammenhängender Körper."""
    if len(k.decompose()) != 1:
        sys.exit('{}: Netz besteht aus {} Stücken'.format(name, len(k.decompose())))
    bb = k.bounding_box()
    zufall = random.Random(name)
    pts = [tuple(zufall.uniform(bb[i] - 0.5, bb[i + 3] + 0.5) for i in range(3)) for _ in range(STICHPROBEN)]
    falsch = 0
    for p, w in zip(pts, k.winding_number(np.array(pts))):
        if (w != 0) != ms.im_teil(teil, p):
            # Punkte näher als 0,02 mm an einer Fläche zählen nicht (Kreise sind im Netz Vielecke)
            falsch += not any(ms.im_teil(teil, tuple(v + (s if i == a else 0) for i, v in enumerate(p)))
                              != ms.im_teil(teil, p) for a in range(3) for s in (-0.02, 0.02))
    if falsch:
        sys.exit('{}: Netz und Modell verschieden an {} von {} Stellen'.format(name, falsch, STICHPROBEN))


# --- Zusammenbau --------------------------------------------------------------------------------------

def drehen(k, cx, cz, grad):
    """Um die Zapfenachse (parallel y durch cx, cz) drehen, von vorn gesehen gegen den Uhrzeiger."""
    return k.translate([-cx, 0, -cz]).rotate([0, -grad, 0]).translate([cx, 0, cz])


def ueberdeckung(a, b):
    k = a ^ b
    return 0.0 if k.is_empty() else k.volume()


class Bericht:
    def __init__(self):
        self.zeilen, self.fehler = [], []

    def soll(self, ok, text):
        (self.zeilen if ok else self.fehler).append(text)


def zusammenbau(b):
    m = ms.masse()
    t = ms.teile()
    saeule, fuss = netz(t['Saeule']), netz(t['Fuss'])
    fuss_ohne = netz(t['Fuss'], ['Klemmrippen'])
    b.soll(ueberdeckung(saeule, fuss_ohne) < 1e-6, 'Balken passt ohne die Klemmrippen frei in den Schlitz')
    klemm = (saeule ^ fuss).decompose()
    tief = max((min(k.bounding_box()[4] - k.bounding_box()[1], 9) for k in klemm), default=0)
    b.soll(len(klemm) == 8 and abs(tief - ms.KLEMM_PRESS) < 0.01,
           'Fuß: {} Klemmrippen drücken {:.2f} mm in den Balken'.format(len(klemm), tief))

    # Schieber auf der Säule
    fest = saeule + fuss_ohne
    for z in (ms.SKALA_VON, 60, 104, 150, ms.SKALA_BIS):
        ops = ms.schieber(m, z)
        ohne = netz({'ops': ops}, ['Feder_Nocke'])
        mit = netz({'ops': ops})
        b.soll(ueberdeckung(ohne, fest) < 1e-3, 'Schieber bei {} mm frei von Säule und Fuß'.format(z))
        druck = saeule ^ mit
        dt = 0 if druck.is_empty() else druck.bounding_box()[4] - druck.bounding_box()[1]
        b.soll(abs(dt - ms.FEDER_VOR) < 0.01, 'Schieber bei {} mm: Feder {:.2f} mm vorgespannt'.format(z, dt))
        # beide Lippen liegen an: 0,05 mm nach hinten geschoben greifen sie in die Fasen
        an = ohne.translate([0, 0.05, 0]) ^ saeule
        seiten = [ueberdeckung(an, mf.Manifold.cube([60, 60, 300], True).translate([vz * 30.0, 0, 150]))
                  for vz in (-1, 1)]
        b.soll(min(seiten) > 1.0, 'Schieber bei {} mm: beide Lippen liegen an'.format(z))
    tiefer = netz({'ops': ms.schieber(m, ms.SKALA_VON - 0.5)}, ['Feder_Nocke'])
    b.soll(ueberdeckung(tiefer, fest) > 1.0, 'Unterer Anschlag bei {} mm (Balken)'.format(ms.SKALA_VON))

    # Halter auf dem Zapfen, in allen Stellungen, mit Dose
    z = 104.0
    schieber = netz({'ops': ms.schieber(m, z)})
    nur_zapfen = netz({'ops': [dict(o, op='neu') if o['name'] == 'Zapfen' else o for o in ms.schieber(m, z)
                               if o['name'].startswith('Zapfen')]})
    for d in ms.DOSEN:
        ops = ms.halter(d, m, ms.ARM_X, z, m['arm'][1])
        halter, dose = netz({'ops': ops}), netz({'ops': ms.dose_ref(d, m, ms.ARM_X, z, m['arm'][1])})
        werte = []
        for grad in range(0, 360, 30):
            hg, dg = drehen(halter, ms.ARM_X, z, grad), drehen(dose, ms.ARM_X, z, grad)
            klemmt = hg ^ schieber
            zone = klemmt.bounding_box()
            t0, t1 = -zone[4] - m['arm'][1], -zone[1] - m['arm'][1]
            werte.append((klemmt.volume(), len(klemmt.decompose()), t0, t1))
            if ueberdeckung(hg + dg, fest) > 1e-6 or ueberdeckung(dg, schieber) > 1e-6:
                b.soll(False, '{}: stößt bei {}° an'.format(d['name'], grad))
        v = [w[0] for w in werte]
        b.soll(all(w[1] == 2 for w in werte) and min(w[2] for w in werte) >= ms.TASCHE_KLEMM[0] - 0.01
               and max(w[3] for w in werte) <= ms.TASCHE_KLEMM[1] + 0.01 and max(v) - min(v) < 0.01 * max(v),
               'Halter {}: klemmt in allen 12 Stellungen gleich, nur {:.1f} bis {:.1f} mm vor dem Arm'.format(
                   d['name'], min(w[2] for w in werte), max(w[3] for w in werte)))
        # So weit müssen die Backen auseinander: gerastet und auf halbem Weg (15°, Kante auf Fläche)
        weite = []
        for grad in (0, 15):
            oben = max((halter ^ drehen(nur_zapfen, ms.ARM_X, z, grad)).decompose(), key=lambda k: k.bounding_box()[2])
            weite.append(oben.bounding_box()[5] - z - ms.TASCHE_SW / 2.0)
        b.soll(abs(weite[0] - (ms.ZAPFEN_SW - ms.TASCHE_SW) / 2.0) < 0.01 and 0.2 < weite[1] < 0.45,
               'Halter {}: Backen je {:.2f} mm gespreizt, beim Drehen bis {:.2f} mm (rastet)'.format(d['name'], *weite))

        # Dose im Halter: nur die Nocke der Blattfeder berührt sie, auch beim Einschieben
        ohne = netz({'ops': ops}, ['Blatt_Nocke'])
        weg = [ueberdeckung(dose.translate([s, 0, 0]), ohne) for s in np.arange(0, d['l'] + 2, 0.5)]
        b.soll(max(weg) < 1e-6, 'Dose {}: lässt sich frei einschieben'.format(d['name']))
        b.soll(ueberdeckung(dose.translate([-0.2, 0, 0]), ohne) > 1.0, 'Dose {}: Anschlag an der Kerbe'.format(d['name']))
        nocke = dose ^ halter
        dt = nocke.bounding_box()[4] - nocke.bounding_box()[1]
        b.soll(abs(dt - ms.BLATT_VOR) < 0.01, 'Dose {}: Feder {:.2f} mm vorgespannt'.format(d['name'], dt))
        # Deckel (2 mm oben auf der Dose, 16 mm breit) anheben: stößt an beide Lippen
        h = ms.halter_masse(d, m)
        x0 = ms.ARM_X - d['chip_x']
        deckel = mf.Manifold.cube([d['deckel'][1] - d['deckel'][0], 2.0, d['deckel_b']]).translate(
            [x0 + d['deckel'][0], -(m['arm'][1] + h['boden'] + d['h']), z - d['deckel_b'] / 2.0])
        hoch = deckel.translate([0, -0.3, 0]) ^ ohne
        b.soll(len(hoch.decompose()) == 2 and min(s.bounding_box()[3] - s.bounding_box()[0] for s in hoch.decompose())
               > d['deckel'][1] - d['deckel'][0] - 0.5,
               'Dose {}: Deckel liegt an beiden Längsseiten unter den Lippen'.format(d['name']))

        # Tiefste Stellungen: nichts unter dem Tisch
        for grad, unten in ((0, 14), (30, 20), (-30, 19), (90, 17), (-90, 19)):
            tief = drehen(halter + dose, ms.ARM_X, z, grad).bounding_box()[2] - z
            if unten + tief < -1e-6:
                b.soll(False, '{}: bei {}° erst ab {:.0f} mm frei'.format(d['name'], grad, -tief))

    # Ablesung: Kreuz auf der Dose gegen Unterkante der Lippen
    kante = netz({'ops': ms.schieber(m, z)}) ^ mf.Manifold.cube([2.0, 1.0, 100.0], True).translate(
        [ms.masse()['skala'] + 1.5, -ms.SAEULE_D + 0.5, z])
    b.soll(abs(kante.bounding_box()[2] - z) < 1e-6, 'Unterkante der Lippen liegt auf der Höhe der Zapfenachse')


def spule_messen(b):
    """Freie Öffnung des Wickelrahmens (cad/Kastenfalle) gegen SPULE_INNEN."""
    kf = w3.pruefen.laden()
    modell = w3.pruefen.modell(kf, w3.pruefen.auswerter(kf)[0])
    rahmen = mf.Manifold.batch_boolean([w3.teil_netz(t) for n, t in modell.teile.items()
                                        if n.startswith(('Wickelrahmen_vorn_', 'Wickelrahmen_hinten_'))], mf.OpType.Add)
    umriss = rahmen.transform([[0, 1, 0, 0], [0, 0, 1, 0], [1, 0, 0, 0]]).project()
    innen = max((np.ptp(np.array(p), axis=0) for p in umriss.to_polygons()
                 if mf.CrossSection([p]).is_empty()), key=lambda g: g[0] * g[1])     # Löcher laufen im Uhrzeigersinn
    b.soll(np.all(innen >= np.array(ms.SPULE_INNEN) - 0.05),
           'Napfspule (Kastenfalle Rev. {}): Öffnung {:.1f} x {:.1f} mm, das Stativ passt hinein'.format(
               kf.REVISION, *innen))


# --- Drucklage ----------------------------------------------------------------------------------------------

def drucklage(name, k):
    r = np.array(DRUCKLAGE[name], dtype=float)
    assert abs(np.linalg.det(r) - 1) < 1e-9, name          # nur drehen, nie spiegeln
    k = k.transform(np.hstack([r, np.zeros((3, 1))]))
    x0, y0, z0, x1, y1, z1 = k.bounding_box()
    v = np.array([-(x0 + x1) / 2, -(y0 + y1) / 2, -z0])
    return k.translate(list(v)), lambda p: np.asarray(p, dtype=float) @ r.T + v


def ausnahme_quader(teil, abbildung):
    out = []
    for op in teil['ops']:
        a = next((a for a in AUSNAHMEN if a in op['name']), None)
        if a is None:
            continue
        for q in ([dict(op, kreise=[kr], polygone=[]) for kr in op['kreise']]
                  or [dict(op, polygone=[p], innen=[]) for p in op['polygone']]):
            (x, y, z) = ms.op_box(q)
            e = abbildung([[i, j, k] for i in x for j in y for k in z])
            out.append((e.min(axis=0) - 0.05, e.max(axis=0) + 0.05, a))
    return out


def schichten(k, quader):
    """Flächen ohne Halt in der Schicht darunter (mehr als 45° hinaus), wie in testbox_3mf.py."""
    x0, y0, z0, x1, y1, z1 = k.bounding_box()
    fehler, erlaubt, vorher = [], {}, None
    for j in range(int(round((z1 - z0) / SCHICHT))):
        z = z0 + (j + 0.5) * SCHICHT
        s = k.slice(z)
        if vorher is not None:
            for teil in (s - vorher.offset(SCHICHT + 0.02, mf.JoinType.Round)).decompose():
                if teil.area() < 0.02:
                    continue
                bx0, by0, bx1, by1 = teil.bounds()
                p = np.array([(bx0 + bx1) / 2, (by0 + by1) / 2, z])
                treffer = [a for lo, hi, a in quader if np.all(p >= lo - SCHICHT) and np.all(p <= hi + SCHICHT)]
                if treffer:
                    erlaubt[treffer[0]] = max(erlaubt.get(treffer[0], 0), min(bx1 - bx0, by1 - by0))
                else:
                    fehler.append((round(z, 2), round(teil.area(), 2), tuple(round(v, 1) for v in (bx0, by0, bx1, by1))))
        vorher = s
    return fehler, erlaubt


def zahl(v):
    return '{:.1f}'.format(v).rstrip('0').rstrip('.')


def pfad(q, abbildung):
    """SVG-Pfad eines Querschnitts, abbildung(x, y) -> Bildpunkt."""
    return ' '.join('M' + ' '.join('{},{}'.format(*(zahl(v) for v in abbildung(x, y))) for x, y in poly) + 'Z'
                    for poly in q.to_polygons())


def vorschau(platten, ziel, titel):
    """Draufsicht der Platten (vorn unten)."""
    s, feld = 1.5, w3.BETT * 1.5 + 30
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="{:.0f}" height="{:.0f}" font-family="sans-serif" '
           'font-size="12">'.format(len(platten) * feld + 10, w3.BETT * s + 86), '<rect width="100%" height="100%" fill="#fff"/>',
           '<text x="20" y="24" font-size="15">{} – Druckplatten Bambu Lab A1 (Draufsicht, vorn = unten)</text>'.format(
               escape(titel))]
    for nr, p in enumerate(platten):
        ox, oy = 20 + nr * feld, 62
        out.append('<text x="{}" y="52" font-weight="bold">Platte {}: {}</text>'.format(ox, nr + 1, escape(p.name)))
        out.append('<rect x="{0}" y="{1}" width="{2}" height="{2}" fill="#f4f4f4" stroke="#444"/>'.format(ox, oy, w3.BETT * s))
        for lage, cx, cy in p.teile:
            out.append('<path d="{}" fill="{}" fill-rule="evenodd" stroke="#333" stroke-width="0.6"/>'.format(
                pfad(lage.umriss.translate([cx, cy]), lambda x, y: (ox + x * s, oy + (w3.BETT - y) * s)), FARBEN[lage.name]))
            x, y, _ = w3.text_stelle(lage.umriss.translate([cx, cy]), 8)
            klein = lage.b < 40 and lage.t < 40                    # Beschriftung daneben
            if klein:
                x, y = cx + lage.b / 2.0 + 3.0, cy
            out.append('<text x="{}" y="{}" text-anchor="{}" dominant-baseline="central">{}</text>'.format(
                zahl(ox + x * s), zahl(oy + (w3.BETT - y) * s), 'start' if klein else 'middle',
                escape(PLATTEN[nr][1][lage.name][2])))
        out.append('<text x="{}" y="{}">höchstes Teil {} mm</text>'.format(
            ox, zahl(oy + w3.BETT * s + 17), zahl(max(l.h for l, _, _ in p.teile)).replace('.', ',')))
    with open(ziel, 'w', encoding='utf-8') as f:
        f.write('\n'.join(out + ['</svg>']))


def ansichten(ziel, titel):
    """Vorderansicht und zwei Schnitte. Federn gezeichnet, wie sie eingebaut stehen (Überschneidung abgezogen)."""
    m, t, z = ms.masse(), ms.teile(), ms.ANSICHT_HOEHE
    d = ms.DOSEN[0]
    k = {n: netz(t[n]) for n in ('Saeule', 'Fuss', 'Schieber', 'Halter_2x12')}
    k['Dose'] = netz(t['REF_Chipdose_2x12'])
    k['Schieber'] -= k['Saeule']
    k['Halter_2x12'] -= k['Dose'] + k['Schieber']
    chip = mf.Manifold.cylinder(d['chip_l'], d['chip_d'] / 2.0, quality=32).rotate([0, 90, 0]).translate(
        [ms.ARM_X - d['chip_l'] / 2.0, -m['chip_t'], z])
    k['Dose'] -= chip
    k['Chip'] = chip
    von_vorn = [[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0]]             # (x, z), Tiefe t
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="650" font-family="sans-serif" font-size="13">',
           '<rect width="100%" height="100%" fill="#fff"/>',
           '<text x="20" y="26" font-size="17" font-weight="bold">{}</text>'.format(escape(titel))]

    def text(x, y, zeile, anker='start', groesse=13, fett=False):
        out.append('<text x="{}" y="{}" text-anchor="{}" font-size="{}"{}>{}</text>'.format(
            zahl(x), zahl(y), anker, groesse, ' font-weight="bold"' if fett else '', escape(zeile)))

    def linie(*p, farbe='#c0392b', strich=''):
        out.append('<polyline points="{}" fill="none" stroke="{}" stroke-width="1.2"{}/>'.format(
            ' '.join('{},{}'.format(zahl(x), zahl(y)) for x, y in p), farbe,
            ' stroke-dasharray="{}"'.format(strich) if strich else ''))

    # Vorderansicht: Scheiben von hinten nach vorn übereinander, so verdeckt das Vordere das Hintere
    s = 2.2
    P = lambda x, y: (205 + x * s, 590 - y * s)
    vorn = {n: netz_.transform(von_vorn) for n, netz_ in k.items()}
    grenzen = [-60.0, m['rueck'][0], -0.5, 0.0, m['arm'][1], 8.0, ms.SAEULE_D - ms.GRAVUR_T, ms.SAEULE_D, m['chip_t'], 80.0]
    grenzen += [m['arm'][1] + v for v in ms.halter_masse(d, m)['lippe']]
    grenzen = sorted(set(round(g, 3) for g in grenzen))
    for t0, t1 in zip(grenzen, grenzen[1:]):
        for n in ('Fuss', 'Saeule', 'Schieber', 'Halter_2x12', 'Dose'):
            q = vorn[n].trim_by_plane([0, 0, 1], t0 + 1e-4).trim_by_plane([0, 0, -1], -(t1 - 1e-4)).project()
            if not q.is_empty():
                if n == 'Saeule' and t1 > ms.SAEULE_D - 1e-3 and t0 < ms.SAEULE_D - 1e-3:      # Gravur dunkel
                    voll = mf.CrossSection([ms.rechteck(-m['skala'], m['skala'], ms.BALKEN_H, ms.SAEULE_H)])
                    out.append('<path d="{}" fill="#333"/>'.format(pfad(voll - q, P)))
                    continue
                out.append('<path d="{}" fill="{}" fill-rule="evenodd" stroke="#333" stroke-width="0.7"/>'.format(
                    pfad(q, P), FARBEN[n]))
    out.append('<path d="{}" fill="{}"/>'.format(pfad(k['Chip'].transform(von_vorn).project(), P), FARBEN['Chip']))
    linie(P(-88, 0), P(140, 0), farbe='#333')
    text(*P(-88, -7), 'Tisch oder Fallenboden = 0 mm')
    linie(P(-22, z), P(128, z), strich='5 3')
    text(*P(128, z + 26), 'Chipmitte = Kreuz', 'end')
    text(*P(128, z + 20), 'auf dem Deckel', 'end')
    text(*P(-24, z - 1.5), '{:.0f} mm'.format(z), 'end', 14, True)
    text(*P(-24, z - 8), 'Ablesen an der Unter-', 'end')
    text(*P(-24, z - 14), 'kante des Schiebers', 'end')
    linie(P(20, 24), P(20, 34), farbe='#333')
    linie(P(100, 24), P(100, z - 14), farbe='#333', strich='2 3')
    linie(P(20, 29), P(100, 29), farbe='#333')
    text(*P(60, 31), '{:.0f} mm'.format(m['chip_vor_fuss']), 'middle')
    text(*P(-24, 236), 'Säule', 'end')
    text(*P(21, z + 52), 'Schieber: hält durch die Feder')
    text(*P(21, z + 46), 'jede Höhe, ohne Schraube')

    # Schnitt durch den Schieber, von oben, in Höhe der Federnocke (Betrachter unten)
    s2 = 5.0
    Q = lambda x, y: (690 + x * s2, 110 - y * s2)
    text(560, 62, 'Schnitt durch Säule und Schieber (von oben)', fett=True)
    for n in ('Saeule', 'Schieber'):
        q = k[n].slice(z + ms.FEDER_NOCKE) ^ mf.CrossSection.square([64.0, 60.0], True).translate([13.0, 0.0])
        out.append('<path d="{}" fill="{}" fill-rule="evenodd" stroke="#333" stroke-width="0.8"/>'.format(
            pfad(q, Q), FARBEN[n]))
    linie(Q(0, 1.5), Q(-6, 6.2), farbe='#333')
    text(*Q(-7, 6.6), 'Blattfeder', 'end')
    text(*Q(25, -1.2), 'Arm')
    text(*Q(0, -6.4), 'Skala vorn', 'middle')
    linie(Q(13.2, -10.6), Q(19, -14.5), farbe='#333')
    text(*Q(19.6, -15.2), 'Lippe, 45°')

    # Schnitt quer durch Halter und Dose, durch die Chipmitte (Betrachter rechts)
    s3 = 9.0
    R = lambda x, y: (600 + x * s3, 420 - y * s3)
    text(560, 262, 'Schnitt durch Halter und Dose (Betrachter rechts)', fett=True)
    seite = [[0, -1, 0, 0], [0, 0, 1, -z], [-1, 0, 0, ms.ARM_X]]       # (t, z), Schnittebene x = ARM_X
    for n in ('Schieber', 'Halter_2x12', 'Dose', 'Chip'):
        q = k[n].transform(seite).slice(0.0) ^ mf.CrossSection.square([60.0, 34.0], True).translate([25.0, 0.0])
        out.append('<path d="{}" fill="{}" fill-rule="evenodd" stroke="#333" stroke-width="0.8"/>'.format(
            pfad(q, R), FARBEN[n]))
    h = ms.halter_masse(d, m)
    a = m['arm'][1]
    text(*R(a + 5.2, -0.5), 'Zapfen', 'middle')
    for (x0, y0), (x1, y1), zeile in (
            ((a + 4.0, 7.0), (4.0, 13.6), 'federnde Backen'),
            ((a + (h['blatt'][0] + h['blatt'][1]) / 2, -8.0), (12.0, -15.0), 'Blattfeder drückt die Dose nach vorn'),
            ((a + h['lippe'][1], 9.0), (30.5, 9.0), 'Lippen halten den Deckel zu'),
            ((m['chip_t'] + 0.9, 0.2), (30.5, 0.2), 'Chip')):
        linie(R(x0, y0), R(x1, y1), farbe='#333')
        x, y = R(x1, y1)
        text(x + (4 if x1 > 12 else 0), y + (4 if x1 > 12 else -5 if y1 > 0 else 15), zeile)
    with open(ziel, 'w', encoding='utf-8') as f:
        f.write('\n'.join(out + ['</svg>']))


def main():
    zeilen, fehler = ms.pruefen()
    if fehler:
        sys.exit('Messstativ.py meldet Fehler:\n' + '\n'.join(fehler))
    titel = 'Messstativ Rev. {}'.format(ms.REVISION)
    print(titel)
    t = ms.teile()
    b = Bericht()
    netze, gruende = {}, {}
    if set(DRUCKLAGE) != {n for n, teil in t.items() if teil['art'] == 'druck'}:
        sys.exit('DRUCKLAGE passt nicht zu den Teilen in Messstativ.py')
    for name in DRUCKLAGE:
        k = netz(t[name])
        vergleichen(name, t[name], k)
        p, abbildung = drucklage(name, k)
        quader = ausnahme_quader(t[name], abbildung)
        u, ok = w3.ueberhang(p, [(lo, hi) for lo, hi, _ in quader])
        b.soll(u < 0.01, '{}: {:.2f} mm² Überhang'.format(name, u))
        frei, erlaubt = schichten(p, quader)
        for f in frei[:6]:
            b.soll(False, '{}: Schicht {} mm: {} mm² ohne Halt bei {}'.format(name, *f))
        for a, breite in erlaubt.items():
            gruende[a] = max(gruende.get(a, 0), breite)
        netze[name] = p
        x0, y0, z0, x1, y1, z1 = p.bounding_box()
        print('  {:13s} {:5.1f} x {:5.1f} x {:4.1f} mm, {:5.1f} cm³, {} Dreiecke, liegt mit {:.0f} mm² auf'.format(
            name, x1 - x0, y1 - y0, z1 - z0, p.volume() / 1000, p.num_tri(), p.slice(0.05).area()))
    zusammenbau(b)
    spule_messen(b)
    print('\n'.join('  ' + z for z in b.zeilen if 'Überhang' not in z))
    for a, breite in gruende.items():
        print('  Ausnahme beim Überhang: {} ({:.1f} mm)'.format(AUSNAHMEN[a], breite))
    if b.fehler:
        sys.exit('\n'.join('FEHLER: ' + f for f in b.fehler))

    platten = []
    for name, teile in PLATTEN:
        p = w3.Platte(name)
        p.teile = [(w3.Lage(n, netze[n], grad), *mitte) for n, (grad, mitte, _) in teile.items()]
        platten.append(p)
    w3.anordnung_pruefen(platten)
    os.makedirs(AUSGABE, exist_ok=True)
    ziel = os.path.join(AUSGABE, DATEI)
    objekte = w3.schreiben_3mf(ziel, platten, titel, 'Halter mit Höhenskala für die Chipdosen, erzeugt mit '
                               'cad/Messstativ/messstativ_3mf.py aus Messstativ.py')
    w3.lesen_pruefen(ziel, objekte, platten)
    vorschau(platten, os.path.join(AUSGABE, VORSCHAU), titel)
    ansichten(os.path.join(HIER, 'ansichten.svg'), titel)
    print('geschrieben: druck/{} ({:.0f} kB, {} Teile auf {} Platten, ohne Stützen), druck/{}, ansichten.svg'.format(
        DATEI, os.path.getsize(ziel) / 1024, len(objekte), len(platten), VORSCHAU))


if __name__ == '__main__':
    main()
