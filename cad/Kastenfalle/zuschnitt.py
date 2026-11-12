"""Zuschnitt-Zeichnungen für das Polycarbonat der Kastenfalle.

Liest Maße und Bohrungen direkt aus Kastenfalle.py (ohne Fusion): Die
Bau-Funktionen des Skripts laufen mit einem Aufzeichner statt mit Fusion,
die Zeichnungen passen also immer zum CAD-Modell. Ergebnis in zuschnitt/:

  Zuschnitt_Polycarbonat.html  alle Blätter (A4 quer). Im Browser öffnen und
                               als PDF drucken, Ränder "keine", Maßstab 100 %.
  <Teil>.dxf                   Kontur und Bohrungen 1:1 in mm, Nullpunkt wie
                               in der Zeichnung, für Händler mit CNC.

Aufruf:  python3 zuschnitt.py        (nur Python 3, keine Pakete)

Die Spanplatte sägt man selbst, sie steht nicht in diesen Zeichnungen.
"""
import datetime
import importlib.util
import math
import os
import re
import sys
import types

HIER = os.path.dirname(os.path.abspath(__file__))
AUSGABE = os.path.join(HIER, 'zuschnitt')

MASSSTAB_LANG = 4          # Dach und Seitenwände, 1:4 auf A4 quer
MASSSTAB_TUER = 3          # Tür, 1:3

# Bohrungen, die nicht bestellt werden: erst beim Einbau bohren (docs/07, Montage)
BEIM_EINBAU = {'Tuer_Riegelloch'}

# Bedeutung der Bohrungen nach dem Namen des Schnitts im Fusion-Skript
ZWECK = [
    ('Lueftung_',       'Lüftung'),
    ('Schrauben_Dach',  'Schraubloch für Spax 4 mit Karosseriescheibe. Luft für die Wärmedehnung, nicht kleiner bohren'),
    ('Lichtschranke_',  'Lichtschranke (M8-Fassung), links und rechts fluchtend'),
    ('Tuer_Riegelloch', 'Riegelloch, nur Tür vorn. Beim Einbau durch die Stiftführung bohren, NICHT bestellen'),
]

# Blätter: Teil, Stück, Ansicht (Zeichnungsachsen X und Y als Modellachse mit
# Vorzeichen), Beschriftung der Kanten, Hinweise. Modell: x = Länge (Tür vorn
# bei 0), y = Breite (+y = links), z = Höhe.
BLAETTER = [
    dict(teil='Dach', stueck=1, X='+x', Y='+y', massstab=MASSSTAB_LANG,
         blick='von oben (Außenseite)',
         kanten={'links': 'Vorderkante (Tür vorn)', 'rechts': 'Hinterkante (Tür hinten)'},
         hinweise=['Lochbild nicht symmetrisch: Vorn rechts (in der Ansicht unten links) fehlen Löcher, '
                   'dort sitzt die Kamerahaube. Vorderkante zur Tür vorn, Außenseite nach oben.',
                   'Liegt auf den Oberholmen, steckt vorn und hinten 6,5 mm tief in einer Nut.']),
    dict(teil='Seitenwand_links', stueck=1, X='-x', Y='+z', massstab=MASSSTAB_LANG,
         blick='von außen (links neben der Falle stehend)',
         kanten={'rechts': 'Vorderkante (Tür vorn)', 'links': 'Hinterkante (Tür hinten)',
                 'oben': 'Oberkante (Oberholm)'},
         hinweise=['Spiegelbild der Seitenwand rechts. Bei beidseitig UV-geschützter Platte sind '
                   'beide gleich: dann 2 × dieses Blatt.',
                   'Steckt ringsum 6,5 mm tief in Nuten, keine Schraublöcher.']),
    dict(teil='Seitenwand_rechts', stueck=1, X='+x', Y='+z', massstab=MASSSTAB_LANG,
         blick='von außen (rechts neben der Falle stehend)',
         kanten={'links': 'Vorderkante (Tür vorn)', 'rechts': 'Hinterkante (Tür hinten)',
                 'oben': 'Oberkante (Oberholm)'},
         hinweise=['Spiegelbild der Seitenwand links.',
                   'Steckt ringsum 6,5 mm tief in Nuten, keine Schraublöcher.']),
    dict(teil='Tuer', gleich=['Tuer_hinten'], stueck=2, X='-y', Y='+z', massstab=MASSSTAB_TUER,
         titel='Tür (vorn und hinten)', blick='von außen',
         kanten={'unten': 'Unterkante: runden und entgraten'},
         hinweise=['Ohne Bohrungen bestellen, beide Türen gleich.',
                   'Höhe 236 +0/−1: Ist die Tür höher, rastet der Riegel nicht mehr über ihr ein.',
                   'Schutzfolie bis zum Einbau drauf lassen, die Tür gleitet im Schlitz der Führung.']),
]

ALLGEMEIN = [
    'Polycarbonat massiv (keine Stegplatte), 4 mm, glasklar, UV-geschützt. Die Ansicht zeigt die '
    'Außenseite = UV-Schutzseite.',
    'Maße in mm. Lochmitten als Koordinaten ab dem Nullpunkt ⊕ (linke untere Ecke der Ansicht).',
    'Zuschnitt ±1, Lochlage ±0,5, Lochdurchmesser +0,3/−0. Alle Kanten und Bohrungen beidseitig '
    'entgraten, an Graten bleiben Krallen hängen.',
    'Die Zeichnung ist nicht zum Abmessen gedacht, es gelten die Maßzahlen. DXF 1:1 liegt bei.',
]


# --- Fusion-Skript ohne Fusion laden --------------------------------------------

def skript_laden():
    if 'adsk' not in sys.modules:
        adsk = types.ModuleType('adsk')
        core = types.ModuleType('adsk.core')
        fusion = types.ModuleType('adsk.fusion')
        fusion.FeatureOperations = types.SimpleNamespace(
            NewBodyFeatureOperation='NEU', JoinFeatureOperation='DAZU',
            CutFeatureOperation='WEG')
        adsk.core, adsk.fusion = core, fusion
        sys.modules.update({'adsk': adsk, 'adsk.core': core, 'adsk.fusion': fusion})
    spec = importlib.util.spec_from_file_location('Kastenfalle', os.path.join(HIER, 'Kastenfalle.py'))
    kf = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kf)
    return kf


def auswerter(kf):
    """Ausdruck -> mm, mit allen Parametern des Skripts (Standardwerte)."""
    werte = {}

    def ev(ausdruck):
        return float(eval(re.sub(r'\bmm\b', '', ausdruck), {'__builtins__': {}}, werte))

    for eintrag in kf.PARAMETER:
        if eintrag[2] != 'mm':
            continue            # Winkel (Kamera) braucht der Zuschnitt nicht
        werte[eintrag[0]] = ev(eintrag[1])
    for name, ausdruck, _ in kf.ABGELEITET + kf.STELLUNG:
        werte[name] = ev(ausdruck)
    return ev


class Aufzeichner:
    """Ersetzt den Bauer des Fusion-Skripts: zeichnet je Teil den Grundkörper
    und alle Schnitte auf, Maße in mm."""

    def __init__(self, kf, ev):
        self.kf, self.ev = kf, ev
        self.grund = {}         # Teil -> ('quader', [(x0, x1), (y0, y1), (z0, z1)]) oder Zylinder
        self.schnitte = []      # (Name, [Teile], Form)

    def wert(self, ausdruck):
        return self.ev(ausdruck) / 10.0       # cm wie in Fusion

    def mm(self, ausdruck):
        return self.ev(ausdruck)

    def koerper(self, name):
        return types.SimpleNamespace(isLightBulbOn=True)

    def quader(self, name, x0, x1, y0, y1, z0, z1, op, koerper):
        form = ('quader', [(self.ev(x0), self.ev(x1)), (self.ev(y0), self.ev(y1)),
                           (self.ev(z0), self.ev(z1))])
        self._ablegen(name, form, op, koerper)

    def zylinder(self, name, cx, cy, d, z0, z1, op, koerper):
        form = ('zylinder', 'z', {'x': self.ev(cx), 'y': self.ev(cy)}, self.ev(d),
                (self.ev(z0), self.ev(z1)))
        self._ablegen(name, form, op, koerper)

    def zylinder_achse(self, name, achse, mitte, d, a0, a1, op, koerper,
                       d_innen=None, durch=False):
        bereich = (-1e9, 1e9) if durch else (self.ev(a0), self.ev(a1))
        form = ('zylinder', achse, {m: self.ev(a) for m, a in mitte.items()}, self.ev(d), bereich)
        self._ablegen(name, form, op, koerper)

    def loecher(self, name, achse, punkte, d, koerper):
        for p in punkte:
            form = ('zylinder', achse, {m: v * 10 for m, v in p.items()}, self.ev(d), (-1e9, 1e9))
            self._ablegen(name, form, self.kf.WEG, koerper)

    def _ablegen(self, name, form, op, koerper):
        ziele = [koerper] if isinstance(koerper, str) else list(koerper)
        if op == self.kf.NEU:
            self.grund[koerper] = form
        elif op == self.kf.WEG:
            self.schnitte.append((name, ziele, form))
        # DAZU betrifft keine Polycarbonatteile


def modell_aufzeichnen(kf):
    b = Aufzeichner(kf, auswerter(kf))
    kf.geruest_bauen(b)
    kf.tuer_bauen(b)
    kf.riegel_bauen(b)
    kf.riegel_hinten_bauen(b)
    kf.lueftung_bauen(b)
    kf.lichtschranke_bauen(b)
    kf.verschraubung_bauen(b)
    kf.chipleser_referenz_bauen(b)
    kf.chipleser_aussen_bauen(b)
    return b


# --- Platte in Zeichnungskoordinaten ----------------------------------------------

class Loch:
    def __init__(self, name, X, Y, d):
        self.name, self.X, self.Y, self.d = name, X, Y, d
        self.einbau = name in BEIM_EINBAU

    @property
    def zweck(self):
        for praefix, text in ZWECK:
            if self.name.startswith(praefix):
                return text
        return self.name


def platte(b, teil, X, Y):
    """Größe (L, H, Dicke) und Bohrungen eines Plattenteils in der Ansicht.
    X/Y: Zeichnungsachse als Modellachse mit Vorzeichen, z. B. '-x'."""
    art, box = b.grund[teil]
    assert art == 'quader', teil
    i = {'x': 0, 'y': 1, 'z': 2}
    sx, ax = (1 if X[0] == '+' else -1), X[1]
    sy, ay = (1 if Y[0] == '+' else -1), Y[1]
    an = ({'x', 'y', 'z'} - {ax, ay}).pop()             # Plattennormale
    t0, t1 = box[i[an]]
    ox = min(sx * box[i[ax]][0], sx * box[i[ax]][1])
    oy = min(sy * box[i[ay]][0], sy * box[i[ay]][1])
    L = box[i[ax]][1] - box[i[ax]][0]
    H = box[i[ay]][1] - box[i[ay]][0]
    loecher = []
    for name, ziele, form in b.schnitte:
        if teil not in ziele:
            continue
        if form[0] != 'zylinder' or form[1] != an:
            raise NotImplementedError('{}: Schnitt {} ist keine Bohrung quer zur Platte'.format(teil, name))
        _, _, mitte, d, (a0, a1) = form
        if not (a0 <= t0 + 1e-6 and a1 >= t1 - 1e-6):
            raise NotImplementedError('{}: Bohrung {} geht nicht ganz durch'.format(teil, name))
        x, y = sx * mitte[ax] - ox, sy * mitte[ay] - oy
        if -d / 2 < x < L + d / 2 and -d / 2 < y < H + d / 2:
            if not (d / 2 <= x <= L - d / 2 and d / 2 <= y <= H - d / 2):
                raise ValueError('{}: Bohrung {} schneidet die Kante'.format(teil, name))
            loecher.append(Loch(name, round(x, 3), round(y, 3), d))
    return L, H, t1 - t0, loecher


def gruppen(loecher):
    """Bohrungen nach (Ø, Zweck, beim Einbau) gruppiert, größte Gruppe zuerst."""
    g = {}
    for h in loecher:
        g.setdefault((h.d, h.zweck, h.einbau), []).append(h)
    return sorted(g.values(), key=lambda l: (l[0].einbau, -len(l)))


# --- Zahlen und Texte ---------------------------------------------------------------

def z(v):
    """56.5 -> '56,5', 30.0 -> '30'."""
    s = '{:.2f}'.format(v + 0.0).rstrip('0').rstrip('.')
    return s.replace('.', ',').replace('-0', '0') if s != '-0' else '0'


def folge(werte):
    """Beschreibung einer Werteliste: gleichmäßig verteilt kompakt."""
    w = sorted(set(werte))
    if len(w) >= 4:
        t = w[1] - w[0]
        if all(abs((w[k + 1] - w[k]) - t) < 1e-6 for k in range(len(w) - 1)):
            return '{} bis {}, Teilung {} ({} ×)'.format(z(w[0]), z(w[-1]), z(t), len(w))
    if len(w) == 1:
        return z(w[0])
    return ', '.join(z(v) for v in w[:-1]) + ' und ' + z(w[-1])


def lage(loecher):
    xs, ys = {h.X for h in loecher}, {h.Y for h in loecher}
    # Raster, in dem höchstens wenige Löcher fehlen (Dach unter der Kamerahaube)
    fehlen = sorted({(x, y) for x in xs for y in ys} - {(h.X, h.Y) for h in loecher})
    if len(loecher) >= 4 and len(fehlen) <= 4 and 4 * len(fehlen) < len(loecher):
        text = 'X = {}; Y = {}'.format(folge(xs), folge(ys))
        if fehlen:
            text += '; ohne ' + ' und '.join('X {} | Y {}'.format(z(x), z(y)) for x, y in fehlen)
        return text
    teile = []
    for h in sorted(loecher, key=lambda h: (h.X, h.Y)):
        zusatz = ''
        m = re.match(r'Lichtschranke_(\w+)', h.name)
        if m:
            zusatz = ' (Lichtschranke {})'.format(
                {'T': 'T, Tür', 'A': 'A, Eingang', 'B': 'B, Napf'}.get(m.group(1), m.group(1)))
        teile.append('X {} | Y {}{}'.format(z(h.X), z(h.Y), zusatz))
    return '; '.join(teile)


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
TH = 2.5            # Texthöhe Maßzahlen
DUENN, MITTEL, DICK = 0.18, 0.3, 0.5


class Svg:
    def __init__(self):
        self.t = []

    def linie(self, x0, y0, x1, y1, w=DUENN, farbe='#000', strich=None):
        s = ' stroke-dasharray="{}"'.format(strich) if strich else ''
        self.t.append('<line x1="{:.3f}" y1="{:.3f}" x2="{:.3f}" y2="{:.3f}" stroke="{}" '
                      'stroke-width="{}"{}/>'.format(x0, y0, x1, y1, farbe, w, s))

    def pfad(self, punkte, w=DUENN, farbe='#000', fuellung='none'):
        d = 'M' + ' L'.join('{:.3f} {:.3f}'.format(x, y) for x, y in punkte)
        self.t.append('<path d="{}" fill="{}" stroke="{}" stroke-width="{}"/>'.format(
            d, fuellung, farbe, w))

    def rechteck(self, x, y, b, h, w=DICK, fuellung='none', farbe='#000'):
        self.t.append('<rect x="{:.3f}" y="{:.3f}" width="{:.3f}" height="{:.3f}" fill="{}" '
                      'stroke="{}" stroke-width="{}"/>'.format(x, y, b, h, fuellung, farbe, w))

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
                   (x - l * dx + b * dy, y - l * dy - b * dx), (x, y)], w=0.01, fuellung='#000')

    def svg(self):
        return ('<svg xmlns="http://www.w3.org/2000/svg" width="{0}mm" height="{1}mm" '
                'viewBox="0 0 {0} {1}">\n<rect width="{0}" height="{1}" fill="#fff"/>\n{2}\n</svg>'
                .format(W, H_SEITE, '\n'.join(self.t)))


def verteilen(soll, abstand):
    """Beschriftungen an den Sollpositionen, mindestens `abstand` auseinander
    und so nah wie möglich an ihrer Sollposition (Reihenfolge bleibt)."""
    bloecke = []                        # [Summe Soll, Anzahl]
    for p in soll:
        bloecke.append([p, 1])
        while len(bloecke) > 1:
            (sa, na), (sb, nb) = bloecke[-2], bloecke[-1]
            ende_a = sa / na + (na - 1) * abstand / 2
            anfang_b = sb / nb - (nb - 1) * abstand / 2
            if anfang_b - ende_a >= abstand - 1e-9:
                break
            bloecke[-2:] = [[sa + sb, na + nb]]
    lage_ = []
    for s, n in bloecke:
        m = s / n
        lage_ += [m + (k - (n - 1) / 2) * abstand for k in range(n)]
    return lage_


def ordinaten(svg, werte, seite, kante, abstand_quer, zu_papier, tiefe):
    """Koordinatenbemaßung: je Wert eine Hilfslinie vom Loch über die Kante
    hinaus, Maßzahl am Ende. werte: Liste (Wert in mm, Querposition des
    nächsten Lochrands auf Papier). seite: 'unten', 'oben', 'links', 'rechts'.
    kante: Papierkoordinate der Bauteilkante. Gibt die belegte Tiefe zurück."""
    werte = sorted(werte, key=lambda wr: zu_papier(wr[0]))      # nach Lage auf dem Papier
    soll = [zu_papier(w) for w, _ in werte]
    ziel = verteilen(soll, TH + 0.9)
    vz = 1 if seite in ('unten', 'rechts') else -1
    k1, k2, k3 = kante + vz * 2.0, kante + vz * 5.0, kante + vz * 6.5
    for (w, rand), p, q in zip(werte, soll, ziel):
        if seite in ('unten', 'oben'):
            svg.linie(p, rand + vz * 0.8, p, k1)
            svg.linie(p, k1, q, k2)
            svg.linie(q, k2, q, k3)
            svg.text(q + TH * 0.36, k3 + vz * 0.8, z(w), anker='end' if vz > 0 else 'start',
                     drehung=-90)
        else:
            svg.linie(rand + vz * 0.8, p, k1, p)
            svg.linie(k1, p, k2, q)
            svg.linie(k2, q, k3, q)
            svg.text(k3 + vz * 0.8, q + TH * 0.36, z(w), anker='start' if vz > 0 else 'end')
    breite = max([textbreite(z(w), TH) for w, _ in werte] + [0])
    return 6.5 + 0.8 + breite


def massketten_gesamt(svg, x0, y0, x1, y1, abstand, seite, text):
    """Gesamtmaß als klassische Maßlinie mit Pfeilen."""
    if seite == 'unten':
        y = y1 + abstand
        svg.linie(x0, y1 + 1, x0, y + 1.5)
        svg.linie(x1, y1 + 1, x1, y + 1.5)
        svg.linie(x0, y, x1, y)
        svg.pfeil(x0, y, -1, 0)
        svg.pfeil(x1, y, 1, 0)
        svg.text((x0 + x1) / 2, y - 0.8, text, anker='middle')
        return y
    x = x0 - abstand
    svg.linie(x0 - 1, y0, x - 1.5, y0)
    svg.linie(x0 - 1, y1, x - 1.5, y1)
    svg.linie(x, y0, x, y1)
    svg.pfeil(x, y0, 0, -1)
    svg.pfeil(x, y1, 0, 1)
    svg.text(x - 0.8, (y0 + y1) / 2, text, anker='middle', drehung=-90)
    return x


def schriftfeld(svg, zeilen, blatt, n_blatt):
    x0, y0, b, h = W - RAND - 112, H_SEITE - RAND - 38, 112, 38
    svg.rechteck(x0, y0, b, h, w=DICK)
    zh = h / 6
    for k in range(1, 6):
        svg.linie(x0, y0 + k * zh, x0 + b, y0 + k * zh, w=DUENN)
    for k, (text, fett) in enumerate(zeilen + [('Rev. {} · {} · Blatt {}/{}'.format(
            REVISION, datetime.date.today().strftime('%d.%m.%Y'), blatt, n_blatt), False)]):
        svg.text(x0 + 2, y0 + k * zh + zh * 0.68, text, groesse=3.0 if fett else 2.5, fett=fett)
    return x0, y0


def rahmen(svg):
    svg.rechteck(RAND, RAND, W - 2 * RAND, H_SEITE - 2 * RAND, w=DICK)


def blatt_teil(b, cfg, blatt, n_blatt):
    L, H, dicke, loecher = platte(b, cfg['teil'], cfg['X'], cfg['Y'])
    for anderes in cfg.get('gleich', []):
        L2, H2, d2, l2 = platte(b, anderes, cfg['X'], cfg['Y'])
        bestellt = lambda ls: sorted((h.X, h.Y, h.d) for h in ls if not h.einbau)
        if (abs(L2 - L), abs(H2 - H), abs(d2 - dicke)) != (0, 0, 0) or bestellt(l2) != bestellt(loecher):
            raise ValueError('{} und {} sind nicht gleich'.format(cfg['teil'], anderes))
    s = cfg['massstab']
    gr = gruppen(loecher)
    bemasst = [g for g in gr if not g[0].einbau]
    unten_links = bemasst[:1]
    oben_rechts = bemasst[1:]
    svg = Svg()
    rahmen(svg)

    # Platzbedarf rund um das Teil (Papier-mm)
    rand_l = 5 + 9 + (17 if unten_links else 0)
    rand_r = 5 + (17 if oben_rechts else 3)
    rand_o = 6 + (17 if oben_rechts else 2)
    rand_u = 9 + 6 + (17 if unten_links else 0)
    pb, ph = L / s, H / s
    bx0 = RAND + 2 + max(0, (W - 2 * RAND - 4 - (rand_l + pb + rand_r)) / 2)
    x0 = bx0 + rand_l
    y0 = RAND + 4 + rand_o
    x1, y1 = x0 + pb, y0 + ph
    P = lambda X, Y: (x0 + X / s, y1 - Y / s)

    # Bauteil
    svg.rechteck(x0, y0, pb, ph, w=DICK, fuellung='#eef6fb')
    # Nullpunkt
    svg.kreis(x0, y1, 1.2, w=DUENN, fuellung='#fff')
    svg.linie(x0 - 1.2, y1, x0 + 1.2, y1)
    svg.linie(x0, y1 - 1.2, x0, y1 + 1.2)

    # Bohrungen
    kennung = {}
    for k, g in enumerate(gr):
        kennung[id(g)] = 'E' if g[0].einbau else chr(ord('A') + k)
        for h in g:
            px, py = P(h.X, h.Y)
            r = h.d / 2 / s
            if h.einbau:
                svg.kreis(px, py, r, w=DUENN, strich='0.8 0.5', farbe='#666')
            else:
                svg.kreis(px, py, r, w=MITTEL, fuellung='#fff' if k == 0 else '#c8c8c8')
            c = r + 0.9
            svg.linie(px - c, py, px + c, py, w=0.1, farbe='#555')
            svg.linie(px, py - c, px, py + c, w=0.1, farbe='#555')
            if k > 0 or h.einbau:
                svg.text(px + r + 0.4, py - r - 0.3, kennung[id(g)], groesse=2.2, fett=True,
                         farbe='#666' if h.einbau else '#000')

    # Koordinatenbemaßung: größte Gruppe unten und links, die übrigen oben und rechts
    def spalten_zeilen(gs, unten):
        xs, ys = {}, {}
        for g in gs:
            for h in g:
                px, py = P(h.X, h.Y)
                r = h.d / 2 / s
                rand_x = py + r if unten else py - r
                rand_y = px - r if unten else px + r
                xs[h.X] = max(xs.get(h.X, -1e9), rand_x) if unten else min(xs.get(h.X, 1e9), rand_x)
                ys[h.Y] = min(ys.get(h.Y, 1e9), rand_y) if unten else max(ys.get(h.Y, -1e9), rand_y)
        return list(xs.items()), list(ys.items())

    def frei(h, richtung):
        """Läuft die Hilfslinie vom Loch zur Kante an keinem anderen Loch vorbei?"""
        for a in loecher:
            if a is h:
                continue
            luft = (a.d + h.d) / 2 + 2
            if richtung == 'oben' and abs(a.X - h.X) < luft and a.Y > h.Y:
                return False
            if richtung == 'rechts' and abs(a.Y - h.Y) < luft and a.X > h.X:
                return False
        return True

    tief_u = tief_l = 0
    xs_u, ys_l = [], []
    if unten_links:
        xs_u, ys_l = spalten_zeilen(unten_links, True)
        tief_u = ordinaten(svg, xs_u + [(0.0, y1)], 'unten', y1, None, lambda w: x0 + w / s, 0)
        tief_l = ordinaten(svg, ys_l + [(0.0, x0)], 'links', x0, None, lambda w: y1 - w / s, 0)
    if oben_rechts:
        # Werte, die unten bzw. links schon stehen, nicht doppelt; Hilfslinien
        # nur, wenn sie an keinem anderen Loch vorbeilaufen
        schon_x = {round(w, 3) for w, _ in xs_u}
        schon_y = {round(w, 3) for w, _ in ys_l}
        xs, ys = spalten_zeilen(oben_rechts, False)
        xs = [(w, r) for w, r in xs if round(w, 3) not in schon_x]
        ys = [(w, r) for w, r in ys if round(w, 3) not in schon_y]
        # Die Hilfslinie beginnt am obersten bzw. rechtesten Loch des Werts
        b_loecher = [h for g in oben_rechts for h in g]
        ohne_x = [w for w, _ in xs if not frei(max((h for h in b_loecher if abs(h.X - w) < 1e-6),
                                                   key=lambda h: h.Y), 'oben')]
        ohne_y = [w for w, _ in ys if not frei(max((h for h in b_loecher if abs(h.Y - w) < 1e-6),
                                                   key=lambda h: h.X), 'rechts')]
        if ohne_x or ohne_y:
            raise ValueError('{}: Hilfslinie kreuzt ein Loch bei X {} / Y {}'.format(
                cfg['teil'], ohne_x, ohne_y))
        if xs:
            ordinaten(svg, xs, 'oben', y0, None, lambda w: x0 + w / s, 0)
        if ys:
            ordinaten(svg, ys, 'rechts', x1, None, lambda w: y1 - w / s, 0)

    # Gesamtmaße
    yl = massketten_gesamt(svg, x0, y0, x1, y1, max(tief_u, 2) + 4, 'unten', z(L))
    xl = massketten_gesamt(svg, x0, y0, x1, y1, max(tief_l, 2) + 4, 'links', z(H))

    # Kanten beschriften
    kanten = cfg.get('kanten', {})
    if 'unten' in kanten:
        svg.text((x0 + x1) / 2, yl + 5, kanten['unten'], groesse=2.5, anker='middle', kursiv=True)
    if 'oben' in kanten:
        svg.text((x0 + x1) / 2, y0 - (rand_o - 3.5), kanten['oben'], groesse=2.5, anker='middle',
                 kursiv=True)
    if 'links' in kanten:
        svg.text(xl - 4.5, (y0 + y1) / 2, kanten['links'], groesse=2.5, anker='middle',
                 drehung=-90, kursiv=True)
    if 'rechts' in kanten:
        xr = x1 + rand_r - 2.5
        svg.text(xr, (y0 + y1) / 2, kanten['rechts'], groesse=2.5, anker='middle', drehung=90,
                 kursiv=True)

    # Bohrtabelle und Hinweise unter der Zeichnung
    ty = max(yl + 10, y1 + 30)
    tx, tb = RAND + 3, W - 2 * RAND - 118
    svg.text(tx, ty, 'Bohrungen (alle durchgehend)' if loecher else 'Bohrungen', groesse=3.0, fett=True)
    ty += 5
    if not [h for h in loecher if not h.einbau]:
        svg.text(tx, ty, 'keine zu bestellen', groesse=2.5)
        ty += 4.5
    for g in gr:
        h0 = g[0]
        kenn = kennung[id(g)]
        r = min(h0.d / 2 / s, 1.8)
        if h0.einbau:
            svg.kreis(tx + 2, ty - 0.9, r, w=DUENN, strich='0.8 0.5', farbe='#666')
        else:
            svg.kreis(tx + 2, ty - 0.9, r, w=MITTEL, fuellung='#fff' if g is gr[0] else '#c8c8c8')
        kopf = '{}  {} × Ø {}  {}'.format(kenn, len(g), z(h0.d), h0.zweck)
        zeilen = umbrechen(kopf, tb - 8, 2.5)
        if h0.einbau:
            hh = g[0]
            zeilen += umbrechen('Lage: Mitte, {} mm über der Unterkante'.format(z(hh.Y)), tb - 8, 2.5)
        else:
            zeilen += umbrechen('Lage: ' + lage(g), tb - 8, 2.5)
        for k, zeile in enumerate(zeilen):
            svg.text(tx + 6, ty, zeile, groesse=2.5, fett=(k == 0 and not h0.einbau),
                     farbe='#666' if h0.einbau else '#000')
            ty += 3.8
        ty += 1.2
    ty += 1.5
    svg.text(tx, ty, 'Hinweise', groesse=3.0, fett=True)
    ty += 4.6
    for hinweis in cfg.get('hinweise', []):
        for k, zeile in enumerate(umbrechen(hinweis, tb - 4, 2.5)):
            svg.text(tx + (0 if k == 0 else 2.5), ty, ('– ' if k == 0 else '') + zeile, groesse=2.5)
            ty += 3.6
    if ty > H_SEITE - RAND - 2:
        raise ValueError('Blatt {}: Text läuft über den Rand ({:.0f} mm)'.format(cfg['teil'], ty))

    titel = cfg.get('titel', cfg['teil'].replace('_', ' '))
    schriftfeld(svg, [
        ('Kastenfalle · Zuschnitt Polycarbonat', True),
        ('Teil: {}   ·   Stück: {}'.format(titel, cfg['stueck']), True),
        ('{} × {} × {} mm, Polycarbonat massiv, UV-geschützt'.format(z(L), z(H), z(dicke)), False),
        ('Ansicht {}, Maßstab 1:{} auf A4'.format(cfg['blick'], s) if len(cfg['blick']) < 30
         else 'Ansicht {}'.format(cfg['blick']), False),
        ('Maße in mm, Lochmitten ab Nullpunkt ⊕' + ('' if len(cfg['blick']) < 30
                                                    else ', 1:{} auf A4'.format(s)), False),
    ], blatt, n_blatt)
    return svg.svg(), dict(teil=cfg['teil'], titel=titel, stueck=cfg['stueck'], L=L, H=H, dicke=dicke,
                           loecher=loecher, gruppen=gr, kennung=kennung)


def blatt_uebersicht(infos, n_blatt):
    svg = Svg()
    rahmen(svg)
    x, y = RAND + 6, RAND + 14
    svg.text(x, y, 'Kastenfalle · Bestellung Polycarbonat-Zuschnitt', groesse=5.0, fett=True)
    y += 7
    svg.text(x, y, 'Material: Polycarbonat massiv, 4 mm, glasklar, UV-geschützt (Außenseite = '
             'Ansichtsseite der Zeichnungen)', groesse=3.0)
    y += 10
    spalten = [('Pos.', 12), ('Teil', 46), ('Stück', 14), ('Maß (B × H × D)', 36),
               ('Bohrungen je Stück', 70), ('Blatt', 13), ('Fläche', 18)]
    xs = [x]
    for _, b in spalten:
        xs.append(xs[-1] + b)
    zh = 7.0
    svg.rechteck(x, y - 5, xs[-1] - x, zh, w=DUENN, fuellung='#e8e8e8')
    for (kopf, _), xx in zip(spalten, xs):
        svg.text(xx + 1.5, y, kopf, groesse=2.8, fett=True)
    flaeche = 0.0
    loecher_ges = 0
    for k, info in enumerate(infos):
        y += zh
        bestellt = [h for h in info['loecher'] if not h.einbau]
        texte = []
        for g in info['gruppen']:
            if not g[0].einbau:
                texte.append('{} × Ø {}'.format(len(g), z(g[0].d)))
        a = info['L'] * info['H'] / 1e6 * info['stueck']
        flaeche += a
        loecher_ges += len(bestellt) * info['stueck']
        werte = [str(k + 1), info['titel'], str(info['stueck']),
                 '{} × {} × {}'.format(z(info['L']), z(info['H']), z(info['dicke'])),
                 ', '.join(texte) if texte else 'keine', str(k + 2), '{:.3f} m²'.format(a).replace('.', ',')]
        svg.rechteck(x, y - 5, xs[-1] - x, zh, w=DUENN)
        for wert, xx in zip(werte, xs):
            svg.text(xx + 1.5, y, wert, groesse=2.8)
    for xx in xs:
        svg.linie(xx, y - 5 - zh * len(infos), xx, y - 5 + zh, w=DUENN)
    y += zh
    stueck = sum(i['stueck'] for i in infos)
    svg.text(x + 1.5, y, 'Summe: {} Platten, {:.2f} m², {} Bohrungen'.format(
        stueck, flaeche, loecher_ges).replace('.', ','), groesse=2.8, fett=True)
    y += 12
    svg.text(x, y, 'Für alle Teile', groesse=3.4, fett=True)
    y += 6
    for hinweis in ALLGEMEIN:
        for k, zeile in enumerate(umbrechen(hinweis, W - 2 * RAND - 20, 2.8)):
            svg.text(x + (0 if k == 0 else 3), y, ('– ' if k == 0 else '') + zeile, groesse=2.8)
            y += 4.4
    y += 2
    svg.text(x, y, 'Erzeugt aus cad/Kastenfalle/Kastenfalle.py (Rev. {}) mit zuschnitt.py. '
             'Nach Änderungen am Modell neu erzeugen.'.format(REVISION), groesse=2.4, farbe='#555')
    schriftfeld(svg, [
        ('Kastenfalle · Zuschnitt Polycarbonat', True),
        ('Bestellliste', True),
        ('Polycarbonat massiv 4 mm, UV-geschützt', False),
        ('Innenmaß der Falle 750 × 250 × 250 mm', False),
        ('Maße in mm', False),
    ], 1, n_blatt)
    return svg.svg()


# --- DXF ------------------------------------------------------------------------

def dxf(pfad, L, H, loecher):
    """R12-DXF in mm: Kontur (Layer KONTUR) und bestellte Bohrungen (BOHRUNGEN)."""
    z_ = ['0', 'SECTION', '2', 'HEADER', '9', '$ACADVER', '1', 'AC1009',
          '9', '$INSUNITS', '70', '4', '0', 'ENDSEC', '0', 'SECTION', '2', 'ENTITIES']
    ecken = [(0, 0), (L, 0), (L, H), (0, H), (0, 0)]
    for (xa, ya), (xb, yb) in zip(ecken, ecken[1:]):
        z_ += ['0', 'LINE', '8', 'KONTUR', '10', '%.4f' % xa, '20', '%.4f' % ya, '30', '0',
               '11', '%.4f' % xb, '21', '%.4f' % yb, '31', '0']
    for h in loecher:
        if h.einbau:
            continue
        z_ += ['0', 'CIRCLE', '8', 'BOHRUNGEN', '10', '%.4f' % h.X, '20', '%.4f' % h.Y, '30', '0',
               '40', '%.4f' % (h.d / 2)]
    z_ += ['0', 'ENDSEC', '0', 'EOF']
    with open(pfad, 'w') as f:
        f.write('\n'.join(z_) + '\n')


# --- Ablauf ---------------------------------------------------------------------

REVISION = None


def main():
    global REVISION
    kf = skript_laden()
    REVISION = kf.REVISION
    b = modell_aufzeichnen(kf)
    os.makedirs(AUSGABE, exist_ok=True)
    n_blatt = len(BLAETTER) + 1
    seiten, infos = [], []
    for k, cfg in enumerate(BLAETTER):
        svg, info = blatt_teil(b, cfg, k + 2, n_blatt)
        seiten.append(svg)
        infos.append(info)
        dxf(os.path.join(AUSGABE, cfg['teil'] + '.dxf'), info['L'], info['H'], info['loecher'])
    seiten.insert(0, blatt_uebersicht(infos, n_blatt))
    html = ['<!DOCTYPE html><html lang="de"><head><meta charset="utf-8">',
            '<title>Kastenfalle Zuschnitt Polycarbonat</title>',
            '<style>@page { size: A4 landscape; margin: 0 } html, body { margin: 0; background: #888 }',
            '.seite { width: 297mm; height: 210mm; margin: 0 auto 8mm; background: #fff; '
            'page-break-after: always; break-after: page }',
            '.seite svg { display: block }',
            '@media print { body { background: #fff } .seite { margin: 0 } }</style></head><body>']
    for s in seiten:
        html.append('<div class="seite">{}</div>'.format(s))
    html.append('</body></html>')
    with open(os.path.join(AUSGABE, 'Zuschnitt_Polycarbonat.html'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(html))
    for info in infos:
        bestellt = [h for h in info['loecher'] if not h.einbau]
        print('{:28s} {} × {:>5} × {:>5} × {}  {:3d} Bohrungen'.format(
            info['titel'], info['stueck'], z(info['L']), z(info['H']), z(info['dicke']), len(bestellt)))
    print('->', AUSGABE)


if __name__ == '__main__':
    main()
