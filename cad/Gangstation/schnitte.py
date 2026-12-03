"""Schnittbilder der Gangstation aus dem Teilemodell von Gangstation.py (ohne Fusion).

Aufruf:  python3 cad/Gangstation/schnitte.py   -> cad/Gangstation/schnitte.png
Braucht numpy, Pillow und die Schrift DejaVu Sans (sonst die eingebaute).
"""
import importlib.util, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HIER = os.path.dirname(os.path.abspath(__file__))
sys.modules['adsk'] = None
spec = importlib.util.spec_from_file_location('gs', os.path.join(HIER, 'Gangstation.py'))
gs = importlib.util.module_from_spec(spec); spec.loader.exec_module(gs)
m = gs.masse()
T = {n: t for n, t in gs.teile(m).items() if not t.get('aus')}

FARBE = [('REF_Spule', (200, 110, 40)), ('Deckel', (90, 200, 220)), ('Tor', (60, 110, 190)),
         ('REF_Dach', (170, 210, 240)), ('Dachleiste', (120, 90, 170)), ('Verbinder', (215, 90, 90)),
         ('Wand', (235, 150, 60)), ('Boden', (150, 150, 150)), ('Rueckwand', (150, 110, 80)),
         ('Napfablage', (110, 170, 90)), ('REF_Napf', (225, 225, 215))]
PRAEFIXE = [p for p, _ in FARBE]
reihe = sorted(T, key=lambda n: next(i for i, p in enumerate(PRAEFIXE) if n.startswith(p)))
try:
    FONT = ImageFont.truetype('DejaVuSans.ttf', 15)
    FONT_K = ImageFont.truetype('DejaVuSans.ttf', 12)
except OSError:
    FONT = FONT_K = ImageFont.load_default()


def farbe(n):
    return next(f for p, f in FARBE if n.startswith(p))


def schnitt(achse, wert, u_ber, v_ber, s, spiegeln=False):
    """Schnitt senkrecht zu achse bei wert. achse 'y': u = x, v = z; 'x': u = y, v = z; 'z': u = x, v = y."""
    us = np.arange(u_ber[0], u_ber[1], 1 / s) + 0.5 / s
    vs = np.arange(v_ber[1], v_ber[0], -1 / s) - 0.5 / s
    U, V = np.meshgrid(us, vs)
    W = np.full(U.shape, float(wert))
    P = {'y': (U, W, V), 'x': (W, U, V), 'z': (U, V, W)}[achse]
    P = np.stack(P, -1).reshape(-1, 3)
    bild = np.full(P.shape, 255, np.uint8)
    belegt = np.zeros(len(P), bool)
    for n in reihe:
        k = gs._innen(T[n], P, np) & ~belegt
        bild[k] = farbe(n)
        belegt |= k
    img = Image.fromarray(bild.reshape(U.shape + (3,)))
    return img.transpose(Image.FLIP_LEFT_RIGHT) if spiegeln else img


def rahmen(img, titel, unter=None):
    w, h = img.size
    out = Image.new('RGB', (w + 20, h + 50 + (22 if unter else 0)), 'white')
    out.paste(img, (10, 34))
    d = ImageDraw.Draw(out)
    d.rectangle([9, 33, w + 10, h + 34], outline=(120, 120, 120))
    d.text((10, 8), titel, fill=(0, 0, 0), font=FONT)
    if unter:
        d.text((10, h + 42), unter, fill=(60, 60, 60), font=FONT_K)
    return out


def zeile(bilder, abstand=10):
    b = sum(i.size[0] for i in bilder) + abstand * (len(bilder) - 1)
    h = max(i.size[1] for i in bilder)
    out = Image.new('RGB', (b, h), 'white')
    x = 0
    for i in bilder:
        out.paste(i, (x, 0)); x += i.size[0] + abstand
    return out


s1 = 1.35
Y, zt, L = m['Y'], m['z_top'], m['L']
a = rahmen(schnitt('y', 20, (-40, m['x_ende'] + 10), (-5, zt + 8), s1), 'Längsschnitt 2 cm neben der Mitte (Katze läuft nach rechts)',
           'Tor mit Spule | Gang {:.0f} x {:.0f} x {:.0f} mm innen | Napfablage vor der Rückwand | Dach: '
           'Fensterstreifen aus 2 Polycarbonatplatten'.format(L, gs.INNEN_B, gs.INNEN_H))
b = rahmen(schnitt('x', -27, (-Y - 10, Y + 10), (-5, zt + 8), s1, True), 'Tor von vorn (Schnitt durch die Nut)',
           'Öffnung {:.0f} x {:.0f}, Spule in der Nut'.format(2 * m['oe'], m['zo1'] - m['zo']))
c = rahmen(schnitt('x', 100, (-Y - 10, Y + 10), (-5, zt + 8), s1, True), 'Querschnitt 10 cm hinter dem Tor, von vorn',
           'Wände in Randleiste, H-Leiste und Dachleiste')
d = rahmen(schnitt('z', m['zd'] + 2, (-40, m['x_ende'] + 10), (-Y - 10, Y + 10), s1),
           'Draufsicht in Höhe der Dachplatten (Tor links)', 'Fensterstreifen in der Mitte, Dachleisten links und rechts')
s2 = 6
e1 = rahmen(schnitt('x', 100, (105, Y + 4), (m['z_lb'] - 6, zt + 3), s2), 'Dachleiste')
e2 = rahmen(schnitt('x', 100, (165, Y + 4), (m['zh'] - 22, m['zh2'] + 22), s2), 'H-Leiste')
e3 = rahmen(schnitt('z', 250, (L - 20, m['x_ende'] + 4), (160, Y + 4), s2), 'Ecke hinten (Draufsicht)')
e4 = rahmen(schnitt('y', m['ys'], (m['xv'] - 3, 6), (m['zs1'] - 20, zt + 3), s2), 'Spule im Tor')
e5 = rahmen(schnitt('x', (m['xn0'] + m['xn1']) / 2, (m['ys'] - 14, m['ys'] + 8), (m['zs0'] - 8, m['zs0'] + 14), s2, True),
            'Nutecke von vorn', 'innere Ecke R {:.1f} (Spule nur als Platzhalter)'.format(gs.NUT_ECKE_R).replace('.', ','))

teile_ = [a, zeile([b, c]), d, zeile([e1, e2, e3, e4, e5])]
breite = max(i.size[0] for i in teile_)
hoehe = sum(i.size[1] for i in teile_) + 10 * len(teile_) + 40
gesamt = Image.new('RGB', (breite, hoehe), 'white')
y = 0
for i in teile_:
    gesamt.paste(i, (0, y)); y += i.size[1] + 10
dr = ImageDraw.Draw(gesamt)
x, y = 10, hoehe - 30
for name, f in [('Tor', FARBE[2][1]), ('Deckel', FARBE[1][1]), ('Spule', FARBE[0][1]), ('Wand', FARBE[6][1]),
                ('H-Leiste', FARBE[5][1]), ('Dachleiste', FARBE[4][1]), ('Boden', FARBE[7][1]),
                ('Rückwand', FARBE[8][1]), ('Napfablage', FARBE[9][1]), ('Polycarbonat', FARBE[3][1]),
                ('Napf', FARBE[10][1])]:
    dr.rectangle([x, y, x + 16, y + 16], fill=f, outline=(90, 90, 90))
    dr.text((x + 22, y), name, fill=(0, 0, 0), font=FONT_K)
    x += 22 + dr.textlength(name, font=FONT_K) + 16
gesamt.save(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HIER, 'schnitte.png'))
print(gesamt.size)
