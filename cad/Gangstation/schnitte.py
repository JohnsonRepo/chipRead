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
m = gs.masse(); T = gs.teile(m)
T = {n: t for n, t in T.items() if not t.get('aus')}

FARBE = [('REF_Spule', (200, 110, 40)), ('Deckel', (90, 200, 220)), ('Tor', (60, 110, 190)),
         ('REF_Dach', (170, 210, 240)), ('Wand', (235, 150, 60)), ('Boden', (150, 150, 150)),
         ('Rueckwand', (150, 110, 80)), ('Napfablage', (110, 170, 90)), ('REF_Napf', (225, 225, 215))]
def farbe(n):
    return next(f for p, f in FARBE if n.startswith(p))
reihe = sorted(T, key=lambda n: [p for p, _ in FARBE].index(next(p for p, _ in FARBE if n.startswith(p))))

try:
    FONT = ImageFont.truetype('DejaVuSans.ttf', 15)
    FONT_K = ImageFont.truetype('DejaVuSans.ttf', 12)
except OSError:
    FONT = FONT_K = ImageFont.load_default()


def schnitt(achse, wert, u_ber, v_ber, s):
    """Schnitt senkrecht zu achse ('x' oder 'y') bei wert; u, v = die anderen Achsen (v nach oben)."""
    us = np.arange(u_ber[0], u_ber[1], 1 / s) + 0.5 / s
    vs = np.arange(v_ber[1], v_ber[0], -1 / s) - 0.5 / s
    U, V = np.meshgrid(us, vs)
    W = np.full(U.shape, float(wert))
    if achse == 'y':
        P = np.stack([U, W, V], -1).reshape(-1, 3)
    else:
        P = np.stack([W, U, V], -1).reshape(-1, 3)
    bild = np.full(P.shape, 255, np.uint8)
    belegt = np.zeros(len(P), bool)
    for n in reihe:
        k = gs._innen(T[n], P, np) & ~belegt
        bild[k] = farbe(n)
        belegt |= k
    img = Image.fromarray(bild.reshape(U.shape + (3,)))
    return img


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


s1 = 1.8
a = rahmen(schnitt('y', 0, (-40, 445), (-5, 272), s1), 'Längsschnitt in der Mitte (Katze läuft nach rechts)',
           'Tor mit Spule | Gang 428 x 250 mm innen | Napfablage und Napf vor der Rückwand | Dach: 2 Polycarbonatplatten')
b = rahmen(schnitt('x', -27, (-130, 130), (-5, 272), s1).transpose(Image.FLIP_LEFT_RIGHT), 'Tor von vorn (Schnitt durch die Nut)',
           'Öffnung 190 x 220, Spule in der Nut, Zuleitung oben rechts')
c = rahmen(schnitt('x', 100, (-130, 130), (-5, 272), s1).transpose(Image.FLIP_LEFT_RIGHT), 'Querschnitt 10 cm hinter dem Tor, von vorn')
s2 = 9
d1 = rahmen(schnitt('x', 100, (104, 128), (238, 264), s2), 'Dachnut (Detail)')
d2 = rahmen(schnitt('x', 100, (104, 128), (-2, 40), s2), 'Wand in der Randleiste (Detail)')
d3 = rahmen(schnitt('y', 111, (-32, -20), (230, 262), s2), 'Spule im Tor')

W = a.size[0]
zeile2 = [b, c]
H2 = max(i.size[1] for i in zeile2)
zeile3 = [d1, d2, d3]
H3 = max(i.size[1] for i in zeile3)
gesamt = Image.new('RGB', (max(W, sum(i.size[0] for i in zeile2) + 10, sum(i.size[0] for i in zeile3) + 20),
                           a.size[1] + H2 + H3 + 60), 'white')
gesamt.paste(a, (0, 0))
x = 0
for i in zeile2:
    gesamt.paste(i, (x, a.size[1] + 10)); x += i.size[0] + 10
x = 0
for i in zeile3:
    gesamt.paste(i, (x, a.size[1] + H2 + 20)); x += i.size[0] + 10
dr = ImageDraw.Draw(gesamt)
y = gesamt.size[1] - 30
x = 10
for name, f in [('Tor', FARBE[2][1]), ('Deckel', FARBE[1][1]), ('Spule', FARBE[0][1]), ('Wand', FARBE[4][1]),
                ('Boden', FARBE[5][1]), ('Rückwand', FARBE[6][1]), ('Napfablage', FARBE[7][1]),
                ('Polycarbonat', FARBE[3][1]), ('Napf', FARBE[8][1])]:
    dr.rectangle([x, y, x + 16, y + 16], fill=f, outline=(90, 90, 90))
    dr.text((x + 22, y), name, fill=(0, 0, 0), font=FONT_K)
    x += 22 + dr.textlength(name, font=FONT_K) + 18
gesamt.save(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HIER, 'schnitte.png'))
print(gesamt.size)
