#!/usr/bin/env python3
"""Fräsplan für die zwei Testplatten aus ChipLeser_Fraestest.py.

Liest Maße, Tasche, Nuten und Druckteile direkt aus dem Fusion-Skript (ohne
Fusion, mit dem Aufzeichner aus pruefen.py), die Zeichnung passt also immer
zum CAD-Modell. Ergebnis in fraesplan/:

  Fraesplan.html   5 Blätter A4 quer: Übersicht, Platte R von unten, Platte K
                   von unten, Oberseite mit Napfmarken und Messpunkten,
                   Schnitte. Im Browser öffnen und als PDF drucken, Ränder
                   "keine", Maßstab 100 %.

Aufruf:  python3 fraesplan.py        (nur Python 3, keine Pakete)
Nach Änderungen am Skript neu erzeugen.
"""
import datetime
import math
import os

import pruefen

HIER = os.path.dirname(os.path.abspath(__file__))
AUSGABE = os.path.join(HIER, 'fraesplan')
MASSSTAB = 3            # Plattenansichten 1:3 auf A4 quer
SCHNITT_R = 2           # Schnitt durch die Tasche 2:1
SCHNITT_K = 4           # Schnitt durch die Kreisnut 4:1
REVISION = None

HOLZ, NUT, DRUCK, KUPFER, GUMMI = '#f3ead8', '#c8c8c8', '#9fb4c7', '#d98a3a', '#444'
BLAU = '#2f6fb0'


# --- Zahlen und Text (wie cad/Kastenfalle/zuschnitt.py) ---------------------------

def z(v):
    """56.5 -> '56,5', 30.0 -> '30'."""
    s = '{:.2f}'.format(v + 0.0).rstrip('0').rstrip('.')
    return s.replace('.', ',') if s not in ('-0', '') else '0'


def textbreite(text, groesse):
    """Grobe Breite in mm für DejaVu Sans/Arial."""
    schmal = sum(1 for c in text if c in ',.;:|il1 ')
    return groesse * (0.6 * (len(text) - schmal) + 0.3 * schmal)


def umbrechen(text, breite, groesse):
    zeilen, zeile = [], ''
    for wort in text.split(' '):
        probe = (zeile + ' ' + wort).strip()
        if zeile and textbreite(probe, groesse) > breite:
            zeilen.append(zeile)
            zeile = wort
        else:
            zeile = probe
    if zeile:
        zeilen.append(zeile)
    return zeilen


def esc(t):
    return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


# --- SVG ------------------------------------------------------------------------

SCHRIFT = "font-family=\"DejaVu Sans, Arial, Helvetica, sans-serif\""
W, H_SEITE, RAND = 297.0, 210.0, 10.0
TH = 2.5            # Texthöhe
ZEILE = 3.7         # Zeilenabstand im Fließtext
DUENN, MITTEL, DICK = 0.18, 0.3, 0.5


class Svg:
    def __init__(self):
        self.t = []

    def linie(self, x0, y0, x1, y1, w=DUENN, farbe='#000', strich=None):
        s = ' stroke-dasharray="{}"'.format(strich) if strich else ''
        self.t.append('<line x1="{:.3f}" y1="{:.3f}" x2="{:.3f}" y2="{:.3f}" stroke="{}" '
                      'stroke-width="{}"{}/>'.format(x0, y0, x1, y1, farbe, w, s))

    def pfad(self, punkte, w=DUENN, farbe='#000', fuellung='none', strich=None):
        d = 'M' + ' L'.join('{:.3f} {:.3f}'.format(x, y) for x, y in punkte) + ' Z'
        s = ' stroke-dasharray="{}"'.format(strich) if strich else ''
        self.t.append('<path d="{}" fill="{}" stroke="{}" stroke-width="{}"{}/>'.format(
            d, fuellung, farbe, w, s))

    def rechteck(self, x, y, b, h, w=DICK, fuellung='none', farbe='#000', strich=None):
        s = ' stroke-dasharray="{}"'.format(strich) if strich else ''
        rand = 'stroke="{}" stroke-width="{}"'.format(farbe, w) if w else 'stroke="none"'
        self.t.append('<rect x="{:.3f}" y="{:.3f}" width="{:.3f}" height="{:.3f}" fill="{}" '
                      '{}{}/>'.format(x, y, b, h, fuellung, rand, s))

    def kreis(self, x, y, r, w=MITTEL, fuellung='none', strich=None, farbe='#000'):
        s = ' stroke-dasharray="{}"'.format(strich) if strich else ''
        self.t.append('<circle cx="{:.3f}" cy="{:.3f}" r="{:.3f}" fill="{}" stroke="{}" '
                      'stroke-width="{}"{}/>'.format(x, y, r, fuellung, farbe, w, s))

    def text(self, x, y, text, groesse=TH, anker='start', drehung=0, fett=False, farbe='#000',
             kursiv=False):
        tr = ' transform="rotate({} {:.3f} {:.3f})"'.format(drehung, x, y) if drehung else ''
        st = (' font-weight="bold"' if fett else '') + (' font-style="italic"' if kursiv else '')
        self.t.append('<text x="{:.3f}" y="{:.3f}" font-size="{}" text-anchor="{}" fill="{}" {}{}{}>'
                      '{}</text>'.format(x, y, groesse, anker, farbe, SCHRIFT, st, tr, esc(text)))

    def pfeil(self, x, y, dx, dy):
        """Pfeilspitze bei (x, y), zeigt in Richtung (dx, dy)."""
        n = math.hypot(dx, dy)
        dx, dy = dx / n, dy / n
        l, b = 2.5, 0.45
        self.pfad([(x, y), (x - l * dx - b * dy, y - l * dy + b * dx),
                   (x - l * dx + b * dy, y - l * dy - b * dx)], w=0.01, fuellung='#000')

    def kreuz(self, x, y, r=2.0, w=DUENN):
        self.linie(x - r, y, x + r, y, w=w)
        self.linie(x, y - r, x, y + r, w=w)

    def svg(self):
        return ('<svg xmlns="http://www.w3.org/2000/svg" width="{0}mm" height="{1}mm" '
                'viewBox="0 0 {0} {1}">\n<rect width="{0}" height="{1}" fill="#fff"/>\n{2}\n</svg>'
                .format(W, H_SEITE, '\n'.join(self.t)))


def verteilen(soll, abstand):
    """Beschriftungen an den Sollpositionen, mindestens `abstand` auseinander
    und so nah wie möglich an ihrer Sollposition (Reihenfolge bleibt)."""
    bloecke = []
    for p in soll:
        bloecke.append([p, 1])
        while len(bloecke) > 1:
            (sa, na), (sb, nb) = bloecke[-2], bloecke[-1]
            ende_a = sa / na + (na - 1) * abstand / 2
            anfang_b = sb / nb - (nb - 1) * abstand / 2
            if anfang_b - ende_a >= abstand - 1e-9:
                break
            bloecke[-2:] = [[sa + sb, na + nb]]
    lage = []
    for s, n in bloecke:
        m = s / n
        lage += [m + (k - (n - 1) / 2) * abstand for k in range(n)]
    return lage


def ordinaten(svg, werte, seite, kante, zu_papier):
    """Koordinatenbemaßung: je Wert eine Hilfslinie vom Element über die Kante
    hinaus, Maßzahl am Ende. werte: Liste (Wert in mm, Startpunkt der
    Hilfslinie auf Papier, quer). seite: 'unten' oder 'links'."""
    werte = sorted(werte, key=lambda wr: zu_papier(wr[0]))
    soll = [zu_papier(w) for w, _ in werte]
    ziel = verteilen(soll, TH + 0.9)
    vz = 1 if seite == 'unten' else -1
    k1, k2, k3 = kante + vz * 2.0, kante + vz * 5.0, kante + vz * 6.5
    for (w, rand), p, q in zip(werte, soll, ziel):
        if seite == 'unten':
            svg.linie(p, rand + 0.8, p, k1)
            svg.linie(p, k1, q, k2)
            svg.linie(q, k2, q, k3)
            svg.text(q + TH * 0.36, k3 + 0.8, z(w), anker='end', drehung=-90)
        else:
            svg.linie(rand - 0.8, p, k1, p)
            svg.linie(k1, p, k2, q)
            svg.linie(k2, q, k3, q)
            svg.text(k3 - 0.8, q + TH * 0.36, z(w), anker='end')


def mass(svg, x0, y0, x1, y1, text, versatz=0.0, text_seite=-1, groesse=TH):
    """Maßlinie mit Pfeilen von (x0, y0) nach (x1, y1), waagerecht oder
    senkrecht. versatz verschiebt den Text entlang der Linie."""
    svg.linie(x0, y0, x1, y1)
    waag = abs(y1 - y0) < 1e-6
    lang = abs(x1 - x0) + abs(y1 - y0)
    if lang >= 7:
        svg.pfeil(x0, y0, x0 - x1, y0 - y1)
        svg.pfeil(x1, y1, x1 - x0, y1 - y0)
    else:                               # kurzes Maß: Pfeile von außen
        ex, ey = ((1, 0) if waag else (0, 1))
        a, e = (min(x0, x1), min(y0, y1)), (max(x0, x1), max(y0, y1))
        svg.linie(a[0] - 4 * ex, a[1] - 4 * ey, a[0], a[1])
        svg.linie(e[0], e[1], e[0] + 4 * ex, e[1] + 4 * ey)
        svg.pfeil(a[0], a[1], ex, ey)
        svg.pfeil(e[0], e[1], -ex, -ey)
    if waag:
        svg.text((x0 + x1) / 2 + versatz, y0 + (text_seite * 0.9 if text_seite < 0 else groesse + 0.6),
                 text, anker='middle', groesse=groesse)
    else:
        svg.text(x0 + text_seite * 0.9 + (0 if text_seite < 0 else groesse * 0.8), (y0 + y1) / 2 + versatz,
                 text, anker='middle', drehung=-90, groesse=groesse)


def schriftfeld(svg, zeilen, blatt, n_blatt):
    x0, y0, b, h = W - RAND - 112, H_SEITE - RAND - 38, 112, 38
    svg.rechteck(x0, y0, b, h, w=DICK, fuellung='#fff')
    zh = h / 6
    for k in range(1, 6):
        svg.linie(x0, y0 + k * zh, x0 + b, y0 + k * zh, w=DUENN)
    for k, (text, fett) in enumerate(zeilen + [('Rev. {} · {} · Blatt {}/{}'.format(
            REVISION, datetime.date.today().strftime('%d.%m.%Y'), blatt, n_blatt), False)]):
        svg.text(x0 + 2, y0 + k * zh + zh * 0.68, text, groesse=3.0 if fett else 2.5, fett=fett)


def rahmen(svg):
    svg.rechteck(RAND, RAND, W - 2 * RAND, H_SEITE - 2 * RAND, w=DICK)


def absatz(svg, x, y, text, breite, groesse=TH, fett=False, farbe='#000', einzug=0.0):
    """Umgebrochener Text, gibt die y-Lage der nächsten Zeile zurück."""
    for k, zeile in enumerate(umbrechen(text, breite - einzug, groesse * (1.1 if fett else 1.0))):
        svg.text(x + (einzug if k else 0), y, zeile, groesse=groesse, fett=fett, farbe=farbe)
        y += ZEILE * groesse / TH
    return y


def liste(svg, x, y, titel, punkte, breite):
    """Überschrift und Spiegelstriche, gibt die y-Lage danach zurück."""
    svg.text(x, y, titel, groesse=3.2, fett=True)
    y += 5.0
    for p in punkte:
        y = absatz(svg, x, y, '– ' + p, breite, einzug=2.4)
    return y + 1.5


# --- Modell ---------------------------------------------------------------------

class Modell:
    """Maße aus dem Fusion-Skript: Parameter (mm) und die Schnitte der Platten."""

    def __init__(self):
        self.mod = pruefen.laden()
        self.ev, self.w = pruefen.auswerter(self.mod)
        self.b = pruefen.modell(self.mod, self.ev)

    def platte(self, s):
        """Umriss (x0, x1, y0, y1) der Platte und ihre Schnitte nach Namen."""
        ops = self.b.teile['Platte_' + s].ops
        (x0, x1), (y0, y1), _ = ops[0][1][1:]
        return (x0, x1, y0, y1), {name: form for op, form, name in ops if op == 'WEG'}

    def huelle(self, teil):
        lo, hi = pruefen.aabb(self.b.teile[teil])
        return lo, hi

    def messpunkte(self, s):
        """Messpunkte P1 bis P5 der Lesekarte: Abstand vor der Antennenmitte in
        mm, wie in sim/teststation.py (Mitte, halb zum Rand, Rand, 3 und 6 cm davor)."""
        halb = self.w['ant_a'] / 2 if s == 'R' else self.w['ring_d'] / 2
        return [0.0, halb / 2, halb, halb + 30, halb + 60]


class Ansicht:
    """Plattenansicht auf dem Blatt. unten=True: Blick auf die Unterseite, die
    linke Längskante der Platte (links von der Katze) liegt dann unten."""

    def __init__(self, umriss, unten, px0=46.0, py0=44.0):
        self.x0, self.x1, self.y0, self.y1 = umriss
        self.unten, self.px0, self.py0 = unten, px0, py0
        self.L, self.B = self.x1 - self.x0, self.y1 - self.y0
        self.pb, self.ph = self.L / MASSSTAB, self.B / MASSSTAB

    def X(self, x):                 # Zeichnungsmaß X ab Vorderkante
        return x - self.x0

    def Y(self, y):                 # Zeichnungsmaß Y ab der unteren Kante der Ansicht
        return (self.y1 - y) if self.unten else (y - self.y0)

    def px(self, X):
        return self.px0 + X / MASSSTAB

    def py(self, Y):
        return self.py0 + self.ph - Y / MASSSTAB

    def punkt(self, x, y):          # Modell -> Papier
        return self.px(self.X(x)), self.py(self.Y(y))

    def box(self, svg, bx, by, **kw):
        """Achsparalleles Rechteck aus Modellbereichen, auf die Platte beschnitten."""
        xa, xb = max(bx[0], self.x0), min(bx[1], self.x1)
        ya, yb = max(by[0], self.y0), min(by[1], self.y1)
        (p0x, p0y), (p1x, p1y) = self.punkt(xa, ya), self.punkt(xb, yb)
        svg.rechteck(min(p0x, p1x), min(p0y, p1y), abs(p1x - p0x), abs(p1y - p0y), **kw)

    def grundriss(self, svg, kanten):
        svg.rechteck(self.px0, self.py0, self.pb, self.ph, w=DICK, fuellung=HOLZ)
        mx, my = self.px0 + self.pb / 2, self.py0 + self.ph / 2
        svg.text(self.px0 - 30, my, kanten['links'], anker='middle', drehung=-90, kursiv=True)
        svg.text(self.px0 + self.pb + 5.5, my, kanten['rechts'], anker='middle', drehung=90, kursiv=True)
        svg.text(mx, self.py0 + self.ph + 26.5, kanten['unten'], anker='middle', kursiv=True)
        svg.text(mx, self.py0 - kanten.get('oben_abstand', 3.0), kanten['oben'], anker='middle', kursiv=True)
        # Nullpunkt und Gesamtmaße
        svg.kreis(self.px0, self.py0 + self.ph, 1.2, w=DUENN)
        svg.kreuz(self.px0, self.py0 + self.ph, 1.2)
        yb = self.py0 + self.ph + 20
        svg.linie(self.px0, self.py0 + self.ph + 1, self.px0, yb + 1.5)
        svg.linie(self.px0 + self.pb, self.py0 + self.ph + 1, self.px0 + self.pb, yb + 1.5)
        mass(svg, self.px0, yb, self.px0 + self.pb, yb, z(self.L))
        xl = self.px0 - 22
        svg.linie(self.px0 - 1, self.py0, xl - 1.5, self.py0)
        svg.linie(self.px0 - 1, self.py0 + self.ph, xl - 1.5, self.py0 + self.ph)
        mass(svg, xl, self.py0, xl, self.py0 + self.ph, z(self.B))

    def halter(self, svg, m, s):
        """Elektronikhalter und Haube neben der Platte, gestrichelt."""
        for teil, text in (('Elektronikhalter_' + s, 'Elektronikhalter'), ('Haube_' + s, None)):
            lo, hi = m.huelle(teil)
            (ax, ay), (bx, by) = self.punkt(lo[0], lo[1]), self.punkt(hi[0], hi[1])
            svg.rechteck(min(ax, bx), min(ay, by), abs(bx - ax), abs(by - ay), w=DUENN,
                         strich='1.2 0.8', farbe='#555')
            if text:
                svg.text(min(ax, bx) + 3, (ay + by) / 2 + 0.9, text + ' (Batterie vorn, Modul unter der Haube)',
                         groesse=2.2, farbe='#555')


def kopf(svg, titel, zeilen, blatt, n):
    rahmen(svg)
    schriftfeld(svg, [('Frästest · Fräsplan', True), (titel, True)] + [(t, False) for t in zeilen], blatt, n)


# --- Blätter --------------------------------------------------------------------

KANTEN_UNTEN = {'links': 'Vorderkante (von hier kommt die Katze)', 'rechts': 'Hinterkante (Napfseite)',
                'unten': 'linke Längskante (links von der Katze)',
                'oben': 'Kante zum Elektronikhalter (rechts von der Katze)', 'oben_abstand': 19.5}
KANTEN_OBEN = {'links': 'Vorderkante (von hier kommt die Katze)', 'rechts': 'Hinterkante, an die Wand stellen',
               'unten': 'Kante zum Elektronikhalter (rechts von der Katze)',
               'oben': 'linke Längskante (links von der Katze)'}


def blatt_r(m, blatt, n):
    w, svg = m.w, Svg()
    umriss, weg = m.platte('R')
    a = Ansicht(umriss, unten=True)
    a.grundriss(svg, KANTEN_UNTEN)
    a.halter(svg, m, 'R')
    _, tx, ty, tz = weg['Tasche_R']
    _, nx, ny, nz = weg['Zuleitungsnut_R']
    a.box(svg, nx, ny, w=MITTEL, fuellung=NUT)
    a.box(svg, tx, ty, w=MITTEL, fuellung=NUT)
    # Antenne in der Tasche, grau gestrichelt
    lo, hi = m.huelle('REF_Antenne_R')
    for d in (0.0, w['ant_w']):
        a.box(svg, (lo[0] + d, hi[0] - d), (lo[1] + d, hi[1] - d), w=DUENN, strich='1 0.7', farbe='#666')
    mx, my = a.punkt((tx[0] + tx[1]) / 2, (ty[0] + ty[1]) / 2)
    svg.text(mx, my + 1.2, 'T', groesse=3.6, fett=True, anker='middle')
    px, py = a.punkt(nx[1], umriss[2])
    svg.text(px + 1.5, py + 9, 'N', groesse=3.0, fett=True)
    tiefe_t, tiefe_n = tz[1] - w['z_u'], nz[1] - w['z_u']
    X0, X1, Y0, Y1 = a.X(tx[0]), a.X(tx[1]), a.Y(ty[1]), a.Y(ty[0])
    xn = (nx[0] + nx[1]) / 2
    unten = a.py0 + a.ph
    ordinaten(svg, [(0.0, unten), (X0, a.py(Y0)), (X1, a.py(Y0)), (a.X(xn), a.py(Y1))], 'unten', unten, a.px)
    ordinaten(svg, [(0.0, a.px0), (Y0, a.px(X0)), (Y1, a.px(X0))], 'links', a.px0, a.py)

    y = liste(svg, 16, 160, 'Bearbeitung, alles von der Unterseite', [
        'T  Tasche {} × {}, {} tief, für die Antenne {} × {}. Lage: X {} bis {}, Y {} bis {}. Ecken mit dem '
        'Fräserradius, höchstens R {}. Über der Tasche bleiben {} mm stehen.'.format(
            z(X1 - X0), z(Y1 - Y0), z(tiefe_t), z(w['ant_a']), z(w['ant_a']), z(X0), z(X1), z(Y0), z(Y1),
            z(w['fuell_ecke']), z(w['rest'])),
        'N  Nut {} breit, {} tief, für die Zuleitung. Lage: Fräsermitte X {}, von der Kante am '
        'Elektronikhalter (Y {}) bis in die Tasche.'.format(
            z(nx[1] - nx[0]), z(tiefe_n), z(a.X(xn)), z(a.B)),
        'Grau gestrichelt: Antenne am Taschengrund, daneben Elektronikhalter und Haube (nicht fräsen).',
    ], 150)
    liste(svg, 206, 30, 'Hinweise', [
        'Erst die Antenne messen (außen, Dicke, Länge der Zuleitung) und im Fusion-Skript eintragen: '
        'Tasche = Antenne + {} mm.'.format(z(2 * w['tasche_luft'])),
        'Brett mit der Unterseite nach oben auflegen, Vorderkante und Halterkante anzeichnen. Die '
        'Oberseite bleibt unberührt.',
        'Frästiefe an einem Reststück einstellen und nachmessen. Lieber 0,5 mm zu tief als zu flach: '
        'Das Füllstück darf unten nicht überstehen.',
        'Tasche mit Anschlagleisten oder einem Rahmen fräsen, der Grund muss eben sein. Die Ecken '
        'werden rund: Antenne probeweise einlegen, bei Bedarf die Ecken nachstechen.',
        'Nut N bis in die Tasche durchfräsen, sie mündet in die Taschenecke. Kanten brechen, die '
        'Zuleitung ist dünner Lackdraht.',
        'Antenne so drehen, dass ihre Zuleitung an dieser Ecke herauskommt.',
    ], 78)
    kopf(svg, 'Teil: Platte R, Unterseite · Stück: 1',
         ['{} × {} × {} mm, Spanplatte'.format(z(a.L), z(a.B), z(w['span_d'])),
          'Ansicht von unten, Maßstab 1:{} auf A4'.format(MASSSTAB), 'Maße in mm ab Nullpunkt ⊕'], blatt, n)
    return svg.svg()


def blatt_k(m, blatt, n):
    w, svg = m.w, Svg()
    umriss, weg = m.platte('K')
    a = Ansicht(umriss, unten=True)
    a.grundriss(svg, KANTEN_UNTEN)
    a.halter(svg, m, 'K')
    _, cx, cy, d, di, kz = weg['Kreisnut_K']
    _, nx, ny, nz = weg['Zuleitungsnut_K']
    _, _, _, zd, _, zz = weg['Zirkelloch_K']
    a.box(svg, nx, ny, w=MITTEL, fuellung=NUT)
    mx, my = a.punkt(cx, cy)
    r_mitte = (d + di) / 4
    svg.kreis(mx, my, d / 2 / MASSSTAB, w=MITTEL, fuellung=NUT)
    svg.kreis(mx, my, di / 2 / MASSSTAB, w=MITTEL, fuellung=HOLZ)
    svg.kreis(mx, my, zd / 2 / MASSSTAB, w=DUENN, fuellung='#fff')
    for dx, dy in ((1, 0), (0, 1)):         # Mittellinien
        l = r_mitte / MASSSTAB + 5
        svg.linie(mx - dx * l, my - dy * l, mx + dx * l, my + dy * l, farbe='#777', strich='4 1 1 1')
    # Radius von der Mitte zur Nutmitte, unter 35° nach rechts oben
    wi = math.radians(35)
    ex, ey = math.cos(wi), -math.sin(wi)
    rx, ry = mx + ex * r_mitte / MASSSTAB, my + ey * r_mitte / MASSSTAB
    svg.linie(mx, my, rx, ry)
    svg.pfeil(rx, ry, ex, ey)
    svg.text(mx + ex * 9, my + ey * 9 - 1.0, 'R {} bis Fräsermitte'.format(z(r_mitte)),
             drehung=-35, groesse=TH)
    svg.text(mx - 20, my + 13, 'K', groesse=3.6, fett=True, anker='middle')
    svg.text(mx - 3.2, my + 4.2, 'Z', groesse=2.8, fett=True, anker='middle')
    px, py = a.punkt(nx[1], umriss[2])
    svg.text(px + 1.5, py + 9, 'N', groesse=3.0, fett=True)
    xn = (nx[0] + nx[1]) / 2
    unten = a.py0 + a.ph
    ordinaten(svg, [(0.0, unten), (a.X(xn), a.py(a.Y(ny[1]))), (a.X(cx), my + r_mitte / MASSSTAB)],
              'unten', unten, a.px)
    ordinaten(svg, [(0.0, a.px0), (a.Y(cy), mx - r_mitte / MASSSTAB)], 'links', a.px0, a.py)

    liste(svg, 16, 160, 'Bearbeitung, alles von der Unterseite', [
        'K  Kreisnut Ø {} (Nutmitte), {} breit, {} tief, für den Spulenträger. Lage: Mitte X {} | Y {}. '
        'Fräszirkel: Radius {} bis Fräsermitte. Außen Ø {}, innen Ø {}, darüber bleiben {} mm stehen.'.format(
            z(2 * r_mitte), z((d - di) / 2), z(kz[1] - w['z_u']), z(a.X(cx)), z(a.Y(cy)), z(r_mitte),
            z(d), z(di), z(w['rest'])),
        'N  Nut {} breit, {} tief, für die Zuleitung. Lage: Fräsermitte X {}, von der Kante am '
        'Elektronikhalter (Y {}) {} mm weit, bis sie in die Kreisnut durchbricht.'.format(
            z(nx[1] - nx[0]), z(nz[1] - w['z_u']), z(a.X(xn)), z(a.B), z(a.B - a.Y(ny[1]))),
        'Z  Loch Ø {} für den Dorn des Fräszirkels in der Mitte, höchstens {} tief. Es darf oben nicht '
        'durchkommen.'.format(z(zd), z(zz[1] - w['z_u'])),
    ], 150)
    liste(svg, 206, 30, 'Hinweise', [
        'Zuerst den Spulenträger drucken und an einer Probenut im Reststück prüfen: Er muss sich leicht '
        'einlegen und drehen lassen ({} mm Luft je Seite).'.format(z(w['nut_spalt'])),
        'Klemmt er, den Radius nachstellen oder die Nut mit einem zweiten Durchgang 0,5 mm breiter '
        'fräsen.',
        'Kreisnut in zwei bis drei Zustellungen fräsen. Tiefe am Reststück einstellen: Lieber 0,5 mm zu '
        'tief als zu flach, der Spulenträger darf unten nicht überstehen.',
        'Brett mit der Unterseite nach oben, Vorderkante und Halterkante anzeichnen.',
        'Nut N erst nach der Kreisnut fräsen, Kanten brechen.',
    ], 78)
    kopf(svg, 'Teil: Platte K, Unterseite · Stück: 1',
         ['{} × {} × {} mm, Spanplatte'.format(z(a.L), z(a.B), z(w['span_d'])),
          'Ansicht von unten, Maßstab 1:{} auf A4'.format(MASSSTAB), 'Maße in mm ab Nullpunkt ⊕'], blatt, n)
    return svg.svg()


def blatt_oben(m, blatt, n):
    """Oberseite beider Platten: nichts fräsen, nur anzeichnen."""
    w, svg = m.w, Svg()
    umriss, _ = m.platte('K')
    a = Ansicht(umriss, unten=False, py0=30.0)
    a.grundriss(svg, KANTEN_OBEN)
    a.halter(svg, m, 'K')
    cx, cy = w['ant_x'], 0.0
    mx, my = a.punkt(cx, cy)
    svg.linie(a.px0, my, a.px0 + a.pb, my, farbe='#777', strich='4 1 1 1')
    # Antennen unter der Oberfläche: Ring (K) und Quadrat (R), blau gestrichelt
    r = w['ring_d'] / 2 / MASSSTAB
    svg.kreis(mx, my, r, w=MITTEL, strich='0.8 0.8', farbe=BLAU)
    h = w['ant_a'] / 2 / MASSSTAB
    svg.rechteck(mx - h, my - h, 2 * h, 2 * h, w=MITTEL, strich='0.8 0.8', farbe=BLAU)
    svg.text(mx + r * 0.72, my - r * 0.72 - 1.0, 'Antenne K', groesse=2.2, farbe=BLAU)
    svg.text(mx + h - 1.0, my + h - 1.4, 'Antenne R', groesse=2.2, farbe=BLAU, anker='end')
    # Nackenzone für den Napf an der mittleren Marke (Annahme der Simulation)
    napf = cx + w['napf_schritt']
    (zx0, zy0), (zx1, zy1) = a.punkt(napf - 150, 50), a.punkt(napf - 80, -50)
    svg.rechteck(zx0, zy0, zx1 - zx0, zy1 - zy0, w=DUENN, fuellung='#e3d3b3', farbe='#8a6d3b', strich='0.6 0.6')
    svg.text((zx0 + zx1) / 2, zy0 - 1.2, 'Nacken beim Fressen', groesse=2.2, anker='middle', farbe='#6b5226')
    svg.text((zx0 + zx1) / 2, zy1 + 3.2, '(Napf an Marke 5)', groesse=2.2, anker='middle', farbe='#6b5226')
    # Napfmarken
    for k in range(3):
        nx_ = cx + k * w['napf_schritt']
        px, py = a.punkt(nx_, cy)
        svg.kreis(px, py, w['napf_d'] / 2 / MASSSTAB, w=DUENN if k != 1 else MITTEL,
                  strich=None if k == 1 else '2 1', farbe='#000' if k == 1 else '#555')
        svg.kreuz(px, py, 1.8, w=MITTEL)
        svg.text(px, py - w['napf_d'] / 2 / MASSSTAB + 5.0, z(k * w['napf_schritt'] / 10), groesse=3.0,
                 fett=True, anker='middle')
    # Messpunkte der Lesekarte: Platte K oberhalb der Mittellinie, Platte R unterhalb
    for s, vz in (('K', -1), ('R', 1)):
        punkte = m.messpunkte(s)
        for k, ab in enumerate(punkte):
            px, py = a.punkt(cx - ab, cy)
            svg.linie(px, py, px, py + vz * 3.0, w=MITTEL)
            svg.text(px, py + vz * 5.4 + (0.9 if vz > 0 else 0), 'P{}'.format(k + 1), groesse=2.0,
                     anker='middle')
        px, py = a.punkt(cx - punkte[-1], cy)
        svg.text(px - 5, py + vz * 5.4 + (0.9 if vz > 0 else 0), 'Platte {}:'.format(s), groesse=2.0,
                 anker='end')
    # Pfeil: Laufrichtung
    ay = a.py0 + a.ph - 5
    svg.linie(a.px0 + 4, ay, a.px0 + 24, ay, w=MITTEL)
    svg.pfeil(a.px0 + 24, ay, 1, 0)
    svg.text(a.px0 + 4, ay - 1.5, 'Katze', groesse=2.4, kursiv=True)

    mp = lambda s: ', '.join(z(a.X(cx - ab)) for ab in m.messpunkte(s))
    liste(svg, 16, 150, 'Anzeichnen auf der Oberseite, beide Platten gleich (Bleistift oder Klebeband)', [
        'Mittellinie Y {}. Napfmarken 0, {} und {}: Napfmitte bei X {}, {} und {}, also 0, {} und {} mm '
        'hinter der Antennenmitte. Laut Modell liest Marke {} am besten.'.format(
            z(a.Y(cy)), z(w['napf_schritt'] / 10), z(2 * w['napf_schritt'] / 10), z(a.X(cx)),
            z(a.X(cx + w['napf_schritt'])), z(a.X(cx + 2 * w['napf_schritt'])), z(w['napf_schritt']),
            z(2 * w['napf_schritt']), z(w['napf_schritt'] / 10)),
        'Messpunkte der Lesekarte auf der Mittellinie (Mitte, halb zum Rand, vorderer Rand, 3 und 6 cm '
        'davor). Platte R: P1 bis P5 bei X {}. Platte K: X {}. P6 liegt {} mm links von P1.'.format(
            mp('R'), mp('K'), z(40)),
        'Blau gestrichelt: Antennen unter der Oberfläche (Quadrat Platte R, Kreis Platte K). Braun: Dort '
        'liegt laut Annahme der Nacken, wenn der Napf an Marke {} steht.'.format(z(w['napf_schritt'] / 10)),
    ], 152)
    liste(svg, 206, 30, 'Hinweise', [
        'Die Oberseite wird nicht bearbeitet. Beschichtete Spanplatte lässt sich abwischen.',
        'Napf aus Kunststoff oder Keramik, Ø ca. {} mm. Kein Edelstahl, kein Metallrand.'.format(z(w['napf_d'])),
        'Platte mit der Hinterkante an eine Wand stellen, links und rechts je einen Karton, damit die '
        'Katze von vorn kommt wie in der Falle.',
        'Nicht auf Metall und nicht auf Böden mit Alufolie in der Trittschalldämmung testen: einmal '
        'die Lesehöhe am Boden und auf einem 20 cm hohen Karton vergleichen.',
        'Elektronikhalter an der rechten Kante, Haube aufgesetzt, Kabelkanal abgeklebt.',
    ], 78)
    kopf(svg, 'Teil: Platte R und K, Oberseite',
         ['{} × {} × {} mm, nur anzeichnen'.format(z(a.L), z(a.B), z(w['span_d'])),
          'Ansicht von oben, Maßstab 1:{} auf A4'.format(MASSSTAB), 'Maße in mm ab Nullpunkt ⊕'], blatt, n)
    return svg.svg()


def marke(svg, px, py, nr, dx, dy):
    """Hinweislinie vom Punkt (px, py) zu einer Nummer im Kreis bei (px + dx, py + dy)."""
    tx, ty = px + dx, py + dy
    n = math.hypot(dx, dy)
    svg.linie(px, py, tx - dx / n * 2.3, ty - dy / n * 2.3)
    svg.kreis(px, py, 0.35, w=0.01, fuellung='#000')
    svg.kreis(tx, ty, 2.3, w=DUENN, fuellung='#fff')
    svg.text(tx, ty + 0.95, str(nr), groesse=2.6, anker='middle', fett=True)


def legende(svg, x, y, eintraege, breite):
    """Nummerierte Zeilen zu den Marken, gibt die y-Lage danach zurück."""
    for k, text in enumerate(eintraege):
        svg.text(x, y, str(k + 1), fett=True)
        y = absatz(svg, x + 4.5, y, text, breite - 4.5)
    return y + 1.5


def blatt_schnitte(m, blatt, n):
    w, svg = m.w, Svg()
    d, rest, tiefe = w['span_d'], w['rest'], w['tasche_t']
    svg.text(16, 22, 'Schnitte', groesse=5.0, fett=True)

    # --- Platte R: halber Schnitt quer durch die Tasche, Mittellinie links ---
    f = SCHNITT_R
    x0, y0 = 26.0, 47.0                       # Papier: Mittellinie, Plattenoberseite
    P = lambda v, zz: (x0 + v * f, y0 - zz * f)        # v = Abstand von der Mittellinie, zz = z
    th, fh, kh = w['tasche_h'], w['fuell_h'], w['kern_h']
    breite = th + 14
    unten = y0 + d * f
    svg.text(16, 31, 'Platte R: Tasche mit Antenne und Füllstück, halber Querschnitt {}:1'.format(f),
             groesse=3.2, fett=True)
    svg.pfad([P(0, 0), P(breite, 0), P(breite, -d), P(th, -d), P(th, -rest), P(0, -rest)],
             w=MITTEL, fuellung=HOLZ)
    g = w['griff_d'] / 2
    svg.pfad([P(g, -d), P(fh, -d), P(fh, w['fuell_oben']), P(kh, w['fuell_oben']), P(kh, w['kern_oben']),
              P(g, w['kern_oben'])], w=MITTEL, fuellung=DRUCK)
    ai, aa = w['ant_a'] / 2 - w['ant_w'], w['ant_a'] / 2
    ax, ay = P(ai, -rest)
    svg.rechteck(ax, ay, (aa - ai) * f, w['ant_d'] * f, w=MITTEL, fuellung=KUPFER)
    gx, gy = P(ai, -rest - w['ant_d'])
    svg.rechteck(gx, gy, (aa - ai) * f, w['fuell_polster'] * f, w=DUENN, fuellung=GUMMI)
    svg.linie(x0, y0 - 5, x0, unten + 5, farbe='#777', strich='4 1 1 1')
    svg.text(x0, unten + 8.5, 'Mitte', groesse=2.2, anker='middle', farbe='#555')
    # Maße rechts: Rest, Tiefe, Plattendicke
    rechts = x0 + breite * f
    for k, (za, zb, text) in enumerate(((0, -rest, z(rest)), (-rest, -d, z(tiefe)), (0, -d, z(d)))):
        xm = rechts + 5 + 7 * k
        mass(svg, xm, y0 - za * f, xm, y0 - zb * f, text, text_seite=1)
    svg.linie(rechts + 1, y0, rechts + 20.5, y0)
    svg.linie(rechts + 1, unten, rechts + 20.5, unten)
    svg.linie(rechts + 1, y0 + rest * f, rechts + 13.5, y0 + rest * f)
    # Marken, Erklärung in der Legende
    yo, yu = y0 - 8.0, unten + 9.0
    for nr, (v, zz), ziel in ((1, (th * 0.30, -rest / 2), (P(th * 0.30, 0)[0] + 6, yo)),
                              (2, ((ai + aa) / 2, -rest - w['ant_d'] / 2), (P(aa, 0)[0] - 14, yo)),
                              (3, (aa - 1.2, -rest - w['ant_d'] - w['fuell_polster'] / 2), (P(aa, 0)[0] + 10, yo)),
                              (4, (fh - 5, -d + 3.5), (P(fh, 0)[0] - 4, yu)),
                              (5, (kh * 0.55, (w['kern_oben'] + w['fuell_oben']) / 2), (P(kh * 0.55, 0)[0] + 8, yu)),
                              (6, (g * 0.5, -d + 5), (P(g, 0)[0] + 6, yu))):
        px, py = P(v, zz)
        marke(svg, px, py, nr, ziel[0] - px, ziel[1] - py)
    y = legende(svg, 16, unten + 22, [
        'Spanplatte: Über der Tasche bleiben {} mm stehen, die Oberseite bleibt glatt.'.format(z(rest)),
        'Antenne {} × {} am Taschengrund (Wicklung {} × {}), Tasche {} × {}.'.format(
            z(w['ant_a']), z(w['ant_a']), z(w['ant_w']), z(w['ant_d']), z(2 * th), z(2 * th)),
        'Moosgummi unter der Wicklung, dafür {} mm Luft.'.format(z(w['fuell_polster'])),
        'Füllstück, bündig mit der Unterseite, {} mm Luft zur Taschenwand.'.format(z(w['fuell_spalt'])),
        'Kern im Inneren der Antenne: stützt die dünne Stelle, {} mm unter dem Taschengrund.'.format(
            z(w['kern_spalt'])),
        'Griffloch Ø {}.'.format(z(w['griff_d'])),
    ], 150)

    # --- Platte K: Schnitt durch die Kreisnut mit Spulenträger ---
    f2 = SCHNITT_K
    profil = next(form for op, form, _ in m.b.teile['Spulentraeger_K'].ops if form[0] == 'dreh')[3]
    r_mitte = w['ring_d'] / 2
    r0, r1 = r_mitte - 9, r_mitte + 11
    kx, ky = 200.0, 47.0                      # Papier: r0, Plattenoberseite
    Q = lambda r, zz: (kx + (r - r0) * f2, ky - zz * f2)
    k_unten = ky + d * f2
    svg.text(186, 31, 'Platte K: Kreisnut mit Spulenträger {}:1'.format(f2), groesse=3.2, fett=True)
    svg.text(186, 36, 'links geht es zur Mitte des Rings', groesse=2.3, farbe='#555')
    ni, na = r_mitte - w['nut_b'] / 2, r_mitte + w['nut_b'] / 2
    svg.pfad([Q(r0, 0), Q(r1, 0), Q(r1, -d), Q(na, -d), Q(na, -rest), Q(ni, -rest), Q(ni, -d), Q(r0, -d)],
             w=MITTEL, fuellung=HOLZ)
    svg.pfad([Q(r, zz) for r, zz in profil], w=MITTEL, fuellung=DRUCK)
    dx, dy = Q(w['sp_rs'], -rest - w['sp_flansch'])
    svg.rechteck(dx, dy, w['draht_b'] * f2, w['draht_b'] * f2, w=MITTEL, fuellung=KUPFER)
    # Zuleitungsnut liegt an einer anderen Stelle des Umfangs: gestrichelt
    zx, zy = Q(na, -d + w['zul_t'])
    svg.rechteck(zx, zy, (r1 - na) * f2, w['zul_t'] * f2, w=DUENN, strich='1.2 0.8', farbe='#555')
    svg.linie(Q(r_mitte, 0)[0], ky - 4, Q(r_mitte, 0)[0], k_unten + 4, farbe='#777', strich='4 1 1 1')
    svg.text(Q(r_mitte, 0)[0], k_unten + 7.5, 'Nutmitte, Radius {}'.format(z(r_mitte)), groesse=2.2,
             anker='middle', farbe='#555')
    # Maße links: Rest und Tiefe, oben die Nutbreite
    xm = kx - 5
    mass(svg, xm, ky, xm, ky + rest * f2, z(rest))
    mass(svg, xm, ky + rest * f2, xm, k_unten, z(tiefe))
    for yy in (ky, ky + rest * f2, k_unten):
        svg.linie(kx - 1, yy, xm - 1.5, yy)
    yn = ky - 5
    for r in (ni, na):
        svg.linie(Q(r, 0)[0], ky - 1, Q(r, 0)[0], yn - 1.5)
    mass(svg, Q(ni, 0)[0], yn, Q(na, 0)[0], yn, z(w['nut_b']))
    # Marken: rechts im Holz, links im Holz
    xr, xl = Q(r1, 0)[0] - 9, Q(r0, 0)[0] + 8
    for nr, (r, zz), ziel in ((1, (w['sp_ra'] - 0.5, -rest - w['sp_flansch'] / 2), (xr, ky + 14)),
                              (2, (w['sp_rs'] + w['draht_b'] / 2, -rest - w['sp_flansch'] - w['draht_b'] / 2),
                               (xr, ky + 27)),
                              (3, (w['sp_ra'] - 0.8, -rest - w['sp_kopf'] + 1.0), (xr, ky + 40)),
                              (4, (w['sp_ri'] + w['sp_steg'] / 2, -d + 3.0), (xl, k_unten - 10)),
                              (5, (ni + w['nut_spalt'] / 2, -rest - 5.0), (xl, ky + 34)),
                              (6, (na + 3.5, -d + w['zul_t'] / 2), (xr, k_unten - 9))):
        px, py = Q(r, zz)
        marke(svg, px, py, nr, ziel[0] - px, ziel[1] - py)
    legende(svg, 176, k_unten + 15, [
        'Flacher Flansch {} mm am Nutgrund (beim Drucken unten).'.format(z(w['sp_flansch'])),
        'Wicklung: Startwert {:.0f} Windungen Kupferlackdraht {} mm.'.format(
            m.mod.spule_windungen(w['ring_d']), z(w['draht_d'])),
        'Schräger Flansch 45°, Wickelraum {} bis {} breit, {} tief.'.format(
            z(w['sp_kanal']), z(w['sp_kanal'] + w['sp_tiefe']), z(w['sp_tiefe'])),
        'Steg {} mm bis zur Unterseite: hält die Wicklung am Nutgrund.'.format(z(w['sp_steg'])),
        '{} mm Luft je Seite zwischen Träger und Nutwand.'.format(z(w['nut_spalt'])),
        'Zuleitungsnut {} × {}, nur an einer Stelle des Umfangs.'.format(z(w['zul_b']), z(w['zul_t'])),
    ], 108)

    liste(svg, 16, y + 6, 'Zusammenbau', [
        'Platte R: Antenne in die Tasche, Zuleitung durch den Eckschacht in die Nut N. Moosgummi auf das '
        'Füllstück, Füllstück einsetzen, zwei Streifen Klebeband quer darüber.',
        'Platte K: Spule auf dem Wickelkern wickeln, abgleichen, mit Klebeband sichern. Den Träger mit dem '
        'flachen Flansch voran in die Kreisnut legen, Spulenenden durch die Kerbe in die Nut N.',
        'Liegt die Platte auf dem Boden, drücken Füllstück und Steg die Antenne an den Nutgrund. Zum '
        'Ausbau das Klebeband abziehen und die Platte anheben.',
    ], 152)
    kopf(svg, 'Schnitte durch Tasche und Kreisnut',
         ['Spanplatte {} mm, Tasche und Nut {} tief'.format(z(d), z(tiefe)),
          'Maßstab {}:1 und {}:1 auf A4'.format(SCHNITT_R, SCHNITT_K), 'Maße in mm'], blatt, n)
    return svg.svg()


def blatt_uebersicht(m, blatt, n):
    w, svg = m.w, Svg()
    svg.text(16, 24, 'Frästest · Fräsplan', groesse=5.0, fett=True)
    svg.text(16, 31, 'Zwei Spanplatten mit von unten eingefräster Antenne. Die Katze frisst von der Platte, '
             'ohne Falle. Alles lässt sich wieder ausbauen.', groesse=3.0)
    spalten = [(16, 'Pos.'), (28, 'Teil'), (84, 'Stück'), (98, 'Maß in mm'), (140, 'Material, Hinweis'),
               (258, 'Blatt')]
    zeilen = [
        ('1', 'Platte R', '1', '{} × {} × {}'.format(z(w['platte_l']), z(w['platte_b']), z(w['span_d'])),
         'Spanplatte, möglichst beschichtet. Tasche {} × {} und 1 Nut von unten'.format(
             z(2 * w['tasche_h']), z(2 * w['tasche_h'])), '2'),
        ('2', 'Platte K', '1', '{} × {} × {}'.format(z(w['platte_l']), z(w['platte_b']), z(w['span_d'])),
         'Spanplatte. Kreisnut Ø {}, 1 Nut und Zirkelloch von unten'.format(z(w['ring_d'])), '3'),
    ]
    druck = {'Fuellstueck_R': ('Füllstück R', 'in der Tasche unter der Antenne'),
             'Spulentraeger_K': ('Spulenträger K', 'trägt die Wicklung, steckt in der Kreisnut'),
             'Wickelkern': ('Wickelkern', 'Rad zum Wickeln, Achse M8 oder Stift'),
             'Elektronikhalter_K': ('Elektronikhalter', 'an der Plattenkante: Lesemodul und 9-V-Block'),
             'Haube_K': ('Haube', 'über dem Lesemodul, helles Filament'),
             'Chipwinkel': ('Chipwinkel', 'hält den Test-Transponder waagerecht, 30°, 60° oder senkrecht')}
    for k, (name, stueck) in enumerate(m.mod.DRUCKTEILE):
        lo, hi = m.huelle(name)
        masse = sorted((hi[i] - lo[i] for i in range(3)), reverse=True)
        zeilen.append((str(k + 3), druck[name][0], str(stueck), ' × '.join(z(round(v, 1)) for v in masse),
                       'Druckteil PLA, ' + druck[name][1], '5' if k < 2 else '–'))
    y = 38.0
    svg.rechteck(16, y, 263, 7, w=DUENN, fuellung='#e8e8e8')
    for x, titel in spalten:
        svg.text(x + 1.5, y + 5, titel, groesse=2.8, fett=True)
    y += 7
    for zl in zeilen:
        svg.rechteck(16, y, 263, 6.4, w=DUENN)
        for (x, _), text in zip(spalten, zl):
            svg.text(x + 1.5, y + 4.5, text, groesse=2.6)
        y += 6.4
    for x, _ in spalten[1:]:
        svg.linie(x, 38, x, y)
    wickeln = int(math.ceil(m.mod.spule_windungen(w['ring_d']))) + 3
    y = liste(svg, 16, y + 9, 'Dazu', [
        'Kupferlackdraht {} mm, ca. 25 m ({} Windungen wickeln, dann abnehmen). Moosgummi 2 mm, '
        'Gewebe- oder Malerband, Schrumpfschlauch.'.format(z(w['draht_d']), wickeln),
        '4 Schrauben 3,5 × 20 für die Elektronikhalter, am besten Messing. 2 × 9-V-Block mit Clip, je '
        'eine Schottky-Diode (z. B. 1N5817) in der Plusleitung.',
        '2 Lesemodule mit ihren Antennen (eine bleibt übrig), Test-Transponder, Napf aus Kunststoff oder '
        'Keramik, LCR-Meter.',
    ], 258)
    liste(svg, 16, y + 2, 'Reihenfolge', [
        'Messen: Antenne (außen, Wicklungsbreite, Dicke, Zuleitung, Widerstand, Induktivität), Bauhöhe '
        'des Moduls, Fräser. Werte im Fusion-Skript eintragen, python3 pruefen.py und fraesplan.py '
        'laufen lassen.',
        'Drucken. Spulenträger zuerst, für die Probenut.',
        'Spule wickeln und abgleichen, frei auf dem Tisch testen (Lesehöhe über der Spule notieren).',
        'Fräsen nach Blatt 2 und 3, Oberseite anzeichnen nach Blatt 4.',
        'Einbauen nach Blatt 5, Elektronikhalter anschrauben, Haube auf, Kabel abkleben.',
        'Lesekarte mit dem Test-Transponder, dann die Katzen (docs/11-teststation-fraesen.md). '
        'Ergebnisse in docs/06-testplan.md.',
    ], 258)
    svg.text(16, 196, 'Erzeugt aus cad/ChipLeser_Fraestest/ChipLeser_Fraestest.py (Rev. {}) mit fraesplan.py. '
             'Nach Änderungen am Modell neu erzeugen.'.format(REVISION), groesse=2.2, farbe='#555')
    kopf(svg, 'Übersicht', ['2 Spanplatten {} × {} × {} mm'.format(z(w['platte_l']), z(w['platte_b']),
                                                                  z(w['span_d'])),
                            'Antenne {} × {} und Ring Ø {}'.format(z(w['ant_a']), z(w['ant_a']), z(w['ring_d'])),
                            'Maße in mm'], blatt, n)
    return svg.svg()


def main():
    global REVISION
    m = Modell()
    REVISION = m.mod.REVISION
    blaetter = [blatt_uebersicht, blatt_r, blatt_k, blatt_oben, blatt_schnitte]
    seiten = [f(m, k + 1, len(blaetter)) for k, f in enumerate(blaetter)]
    html = ['<!DOCTYPE html><html lang="de"><head><meta charset="utf-8">',
            '<title>Frästest Fräsplan</title>',
            '<style>@page { size: A4 landscape; margin: 0 } html, body { margin: 0; background: #888 }',
            '.seite { width: 297mm; height: 210mm; margin: 0 auto 8mm; background: #fff; '
            'page-break-after: always; break-after: page }',
            '.seite svg { display: block }',
            '@media print { body { background: #fff } .seite { margin: 0 } }</style></head><body>']
    html += ['<div class="seite">{}</div>'.format(s) for s in seiten]
    html.append('</body></html>')
    os.makedirs(AUSGABE, exist_ok=True)
    ziel = os.path.join(AUSGABE, 'Fraesplan.html')
    with open(ziel, 'w', encoding='utf-8') as f:
        f.write('\n'.join(html))
    print('Fräsplan Rev. {}: {} Blätter -> {}'.format(REVISION, len(seiten), ziel))


if __name__ == '__main__':
    main()
