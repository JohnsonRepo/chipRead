#!/usr/bin/env python3
"""Prüft Kastenfalle.py ohne Fusion.

Wertet alle Parameter mit ihren Standardwerten aus, baut das Modell mit einem
Aufzeichner nach (Quader, Zylinder und Prismen in mm, Reihenfolge wie im
Skript) und prüft:

  - Überschneidungen zwischen den Führungsschienen, den Teilen der
    Elektronik, dem Wickelrahmen der Napfspule (ab Rev. 29), den
    Abdeckungen der Lichtschranken und allen anderen Teilen, auf einem
    Raster von 0,5–2 mm
  - dass die Napfspule frei im Kanal des Wickelrahmens liegt: Jeder Punkt
    der Wicklung ist frei von Rahmen, Holz und Polycarbonat
  - den Zusammenbau um die Napfspule (Rev. 30): Der Rahmen steht in der
    Bodennut, dann gleiten die Seitenwände und das Dach von hinten durch
    ihn hindurch, und die Oberholme lassen sich von oben aufsetzen, ohne ihn
    zu berühren
  - den Druck des Wickelrahmens (Rev. 32): beide Lagen mit der Vorderseite
    auf dem Bett, in Querschnitten durch die Schenkel kein Überhang über
    45° (Brücken bis 2 mm erlaubt), und die Feder der vorderen Lage liegt
    frei in der Nut der hinteren; die Abdeckstreifen (Rev. 34) flach mit der
    Außenseite auf dem Bett
  - die Klebeflächen zwischen den Lagen des Wickelrahmens (Rev. 35): Jeder
    Stoß ist von einer Ecke der anderen Lage mit genug Fläche überbrückt,
    der Rahmen hält verklebt von allein
  - dass jeder Quader, Zylinder und jedes Prisma von klein nach groß
    angegeben ist (sonst bricht Fusion bei der Bemaßung ab)
  - die Klappe des Akkufachs beim Öffnen bis 90°
  - in der Testbox (Rev. 40, TESTBOX): den Akku von der Akkuplatte nehmen
  - die andere Variante des Gehäuses (TESTBOX umgeschaltet): Überschneidungen,
    Klappe, Bauraum und Bericht der Elektronik
  - die neuen Druckteile gegen den Bauraum des A1
  - die Berichte des Skripts zu Dach, Führungsschienen, Napfspule, Elektronik
    und Lichtschranken (Zeilen mit "!" sind Fehler)

Aufruf:  python3 pruefen.py        (nur Python 3, keine Pakete, ca. 1 min)
Rückgabe 1, wenn etwas nicht passt. Nach Änderungen am Skript laufen lassen.
"""
import importlib.util
import itertools
import math
import os
import re
import sys
import types

PFAD = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'Kastenfalle.py')
# Gewollte Überschneidungen (Paare von Teilnamen): Der Riegelstift steckt mit
# seinem Ende im Hubmagneten (Platzhalter), er ist dessen Anker.
ERWARTET = {frozenset(('REF_Hubmagnet', 'Riegelstift'))}
# Baufunktionen in der Reihenfolge von run()
BAUEN = ['geruest_bauen', 'tuer_bauen', 'riegel_bauen', 'riegel_hinten_bauen', 'lueftung_bauen',
         'lichtschranke_bauen', 'verschraubung_bauen', 'chipleser_referenz_bauen',
         'ls_bauteile_bauen', 'wickelrahmen_bauen', 'gehaeuse_bauen', 'kamera_bauen',
         'lesemodul_bauen',
         'kabelkanal_bauen', 'ls_abdeckungen_bauen', 'bohrlehre_wickelrahmen']
# Teile des Elektronikgehäuses bzw. der Testbox (Prüfung der anderen Variante)
GEHAEUSE_PRAEFIX = ('Gehaeuse_', 'Deckel_', 'Klappe_', 'Fuss_', 'Kamerahaube', 'Scharnierstift')
NEU_PRAEFIX = ('Fuehrung_', 'Gehaeuse_', 'Deckel_', 'Klappe_', 'Fuss_', 'Kamerahaube', 'Scharnierstift', 'REF_LS_',
               'Abdeckung_LS_', 'Wickelrahmen_', 'REF_Napfspule', 'REF_Lesemodul',
               'Daempfer_', 'Tuer', 'Riegelstift', 'Magnethalter', 'Dach',
               'Schraube_Wickelrahmen_', 'Mutter_Wickelrahmen_')


def laden(testbox=None):
    """Lädt Kastenfalle.py mit einer Attrappe der Fusion-API. testbox True/False setzt
    den Schalter TESTBOX (Rev. 40) vor dem Laden, None lässt ihn, wie er im Skript steht."""
    adsk = types.ModuleType('adsk')
    core = types.ModuleType('adsk.core')
    fusion = types.ModuleType('adsk.fusion')
    fusion.FeatureOperations = types.SimpleNamespace(
        NewBodyFeatureOperation='NEU', JoinFeatureOperation='DAZU', CutFeatureOperation='WEG')
    adsk.core, adsk.fusion = core, fusion
    sys.modules.update({'adsk': adsk, 'adsk.core': core, 'adsk.fusion': fusion})
    spec = importlib.util.spec_from_file_location('Kastenfalle', PFAD)
    kf = importlib.util.module_from_spec(spec)
    if testbox is None:
        spec.loader.exec_module(kf)
    else:
        with open(PFAD, encoding='utf-8') as f:
            quelle, n = re.subn(r'^TESTBOX = (True|False)\b', 'TESTBOX = {}'.format(bool(testbox)), f.read(),
                                flags=re.M)
        assert n == 1, 'Schalter TESTBOX nicht gefunden'
        exec(compile(quelle, PFAD, 'exec'), kf.__dict__)
    return kf


def auswerter(kf):
    werte = {}

    def ev(a):
        a = re.sub(r'\b(mm|deg)\b', '', a)
        return float(eval(a, {'__builtins__': {}}, werte))

    for e in kf.PARAMETER:
        werte[e[0]] = ev(e[1])          # Winkel in Grad
    for name, ausdruck, _ in kf.ABGELEITET + kf.STELLUNG:
        werte[name] = ev(ausdruck)
    return ev, werte


class Teil:
    def __init__(self, name):
        self.name, self.ops, self.isLightBulbOn = name, [], True


class Mock:
    def __init__(self, kf, ev):
        self.kf, self.ev = kf, ev
        self.teile = {}
        self.verdreht = []      # Bereiche, die groß vor klein stehen

    def _ordnung(self, name, *paare):
        for a, b in paare:
            if self.ev(a) > self.ev(b) + 1e-9:
                self.verdreht.append('{}: {} > {}'.format(name, a, b))

    def wert(self, a):
        return self.ev(a) / 10.0

    def mm(self, a):
        return self.ev(a)

    def winkel(self, a):
        return math.radians(self.ev(a))

    def koerper(self, name):
        return self.teile[name]

    def _ablegen(self, name, form, op, koerper):
        ziele = [koerper] if isinstance(koerper, str) else list(koerper)
        if op == 'NEU':
            assert koerper not in self.teile, 'doppelt angelegt: ' + koerper
            self.teile[koerper] = Teil(koerper)
        for z in ziele:
            assert z in self.teile, (name, z)
            self.teile[z].ops.append((op, form, name))

    def quader(self, name, x0, x1, y0, y1, z0, z1, op, koerper):
        self._ordnung(name, (x0, x1), (y0, y1), (z0, z1))
        form = ('box', sorted((self.ev(x0), self.ev(x1))), sorted((self.ev(y0), self.ev(y1))),
                sorted((self.ev(z0), self.ev(z1))))
        self._ablegen(name, form, op, koerper)

    def zylinder(self, name, cx, cy, d, z0, z1, op, koerper):
        self._ordnung(name, (z0, z1))
        form = ('zyl', 'z', {'x': self.ev(cx), 'y': self.ev(cy)}, self.ev(d), None,
                sorted((self.ev(z0), self.ev(z1))))
        self._ablegen(name, form, op, koerper)

    def zylinder_achse(self, name, achse, mitte, d, a0, a1, op, koerper, d_innen=None, durch=False):
        if not durch:
            self._ordnung(name, (a0, a1))
        bereich = (-1e9, 1e9) if durch else sorted((self.ev(a0), self.ev(a1)))
        form = ('zyl', achse, {m: self.ev(v) for m, v in mitte.items()}, self.ev(d),
                self.ev(d_innen) if d_innen else None, bereich)
        self._ablegen(name, form, op, koerper)

    def loecher(self, name, achse, punkte, d, koerper):
        for p in punkte:
            form = ('zyl', achse, {m: v * 10 for m, v in p.items()}, self.ev(d), None, (-1e9, 1e9))
            self._ablegen(name, form, 'WEG', koerper)

    def prisma(self, name, achse, punkte, a0, a1, op, koerper):
        self._ordnung(name, (a0, a1))
        quer = [m for m in 'xyz' if m != achse]
        poly = [(p[quer[0]] * 10, p[quer[1]] * 10) for p in punkte]
        form = ('prisma', achse, quer, poly, sorted((self.ev(a0), self.ev(a1))))
        self._ablegen(name, form, op, koerper)


def im_vieleck(pt, poly):
    x, y = pt
    innen = False
    for i in range(len(poly)):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % len(poly)]
        if (y1 > y) != (y2 > y):
            xs = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
            if x < xs:
                innen = not innen
    return innen


def drin(form, p):
    art = form[0]
    if art == 'box':
        _, bx, by, bz = form
        return bx[0] < p['x'] < bx[1] and by[0] < p['y'] < by[1] and bz[0] < p['z'] < bz[1]
    if art == 'zyl':
        _, achse, mitte, d, di, (a0, a1) = form
        if not a0 < p[achse] < a1:
            return False
        r2 = sum((p[m] - v) ** 2 for m, v in mitte.items())
        return r2 < (d / 2) ** 2 and not (di and r2 <= (di / 2) ** 2)
    _, achse, quer, poly, (a0, a1) = form
    return a0 < p[achse] < a1 and im_vieleck((p[quer[0]], p[quer[1]]), poly)


def im_teil(teil, p):
    innen = False
    for op, form, _ in teil.ops:
        if op in ('NEU', 'DAZU'):
            if not innen and drin(form, p):
                innen = True
        elif innen and drin(form, p):
            innen = False
    return innen


def huelle(form):
    art = form[0]
    if art == 'box':
        return {'x': form[1], 'y': form[2], 'z': form[3]}
    if art == 'zyl':
        _, achse, mitte, d, _, (a0, a1) = form
        h = {m: (v - d / 2, v + d / 2) for m, v in mitte.items()}
        h[achse] = (a0, a1)
        return h
    _, achse, quer, poly, (a0, a1) = form
    h = {quer[0]: (min(q[0] for q in poly), max(q[0] for q in poly)),
         quer[1]: (min(q[1] for q in poly), max(q[1] for q in poly))}
    h[achse] = (a0, a1)
    return h


def aabb(teil):
    lo, hi = {m: 1e9 for m in 'xyz'}, {m: -1e9 for m in 'xyz'}
    for op, form, _ in teil.ops:
        if op in ('NEU', 'DAZU'):
            h = huelle(form)
            for m in 'xyz':
                lo[m], hi[m] = min(lo[m], h[m][0]), max(hi[m], h[m][1])
    return lo, hi


def schnitt(a, b):
    lo = {m: max(a[0][m], b[0][m]) for m in 'xyz'}
    hi = {m: min(a[1][m], b[1][m]) for m in 'xyz'}
    if all(hi[m] - lo[m] > 1e-6 for m in 'xyz'):
        return lo, hi
    return None


def raster(lo, hi, schritt):
    achsen = []
    for m in 'xyz':
        n = max(1, int(math.ceil((hi[m] - lo[m]) / schritt)))
        achsen.append([lo[m] + (k + 0.5) * (hi[m] - lo[m]) / n for k in range(n)])
    for x, y, z in itertools.product(*achsen):
        yield {'x': x, 'y': y, 'z': z}


def modell(kf, ev):
    """Baut das Modell mit dem Aufzeichner nach, wie run() im Skript."""
    b = Mock(kf, ev)
    for f in BAUEN:
        getattr(kf, f)(b)
    return b


def ueberschneidungen(b, neu):
    """Jedes neue Teil gegen alle anderen. Gibt die Zahl der Fehler zurück."""
    boxen = {n: aabb(t) for n, t in b.teile.items()}
    fehler, gefunden = 0, 0
    print('\nÜberschneidungen (Raster 0,5–2 mm):')
    for a, c in itertools.combinations(sorted(b.teile), 2):
        if a not in neu and c not in neu:
            continue
        if not (b.teile[a].isLightBulbOn and b.teile[c].isLightBulbOn):
            continue        # ausgeblendet: Bohrlehre in Arbeitslage, eigene Prüfung
        s = schnitt(boxen[a], boxen[c])
        if not s:
            continue
        lo, hi = s
        vol = (hi['x'] - lo['x']) * (hi['y'] - lo['y']) * (hi['z'] - lo['z'])
        schritt = 0.5 if vol < 2e4 else 1.0 if vol < 4e5 else 2.0
        treffer = [p for p in raster(lo, hi, schritt) if im_teil(b.teile[a], p) and im_teil(b.teile[c], p)]
        if treffer:
            gefunden += 1
            tlo = {m: min(p[m] for p in treffer) for m in 'xyz'}
            thi = {m: max(p[m] for p in treffer) for m in 'xyz'}
            gewollt = frozenset((a, c)) in ERWARTET
            fehler += 0 if gewollt else 1
            print('  {} <-> {}: {} Punkte, x {:.1f}..{:.1f} y {:.1f}..{:.1f} z {:.1f}..{:.1f}{}'.format(
                a, c, len(treffer), tlo['x'], thi['x'], tlo['y'], thi['y'], tlo['z'], thi['z'],
                '  (gewollt)' if gewollt else '  FEHLER'))
    if not gefunden:
        print('  keine')
    return fehler


def klappe_pruefen(b, werte):
    """Klappe öffnen: Punkte der Klappe um die Scharnierachse drehen."""
    fehler = 0
    klappe = b.teile['Klappe_Akkufach']
    ax, az = werte['sch_x'], werte['sch_z']
    lo, hi = aabb(klappe)
    punkte = [p for p in raster(lo, hi, 1.5) if im_teil(klappe, p)]
    hindernisse = [b.teile[n] for n in ('Gehaeuse_Elektronik', 'Stirnbrett', 'Deckel_Elektronik', 'Scharnierstift')]
    print('\nKlappe öffnen ({} Punkte):'.format(len(punkte)))
    for grad in (5, 15, 30, 45, 60, 75, 90, 95):
        w = math.radians(grad)
        kollision = 0
        for p in punkte:
            dx, dz = p['x'] - ax, p['z'] - az
            q = {'x': ax + dx * math.cos(w) - dz * math.sin(w), 'y': p['y'],
                 'z': az + dx * math.sin(w) + dz * math.cos(w)}
            if any(im_teil(t, q) for t in hindernisse):
                kollision += 1
        if grad <= 90 and kollision:
            fehler += 1
        print('  {:3d}°: {} Punkte stoßen an{}'.format(
            grad, kollision, '  FEHLER' if grad <= 90 and kollision else
            '  (lehnt am Stirnbrett)' if kollision else ''))
    return fehler


def spule_in_nut(b):
    """Jeder Punkt der Wicklung (Raster 0,5 mm) liegt frei von allen Teilen
    außer ihr selbst: Der Kanal des Wickelrahmens ist groß genug. Gibt die
    Zahl der Fehler zurück."""
    spule = b.teile['REF_Napfspule']
    lo, hi = aabb(spule)
    punkte = [p for p in raster(lo, hi, 0.5) if im_teil(spule, p)]
    andere = [t for n, t in b.teile.items() if n != 'REF_Napfspule']
    treffer = {}
    for p in punkte:
        for t in andere:
            if im_teil(t, p):
                treffer[t.name] = treffer.get(t.name, 0) + 1
    print('\nNapfspule im Kanal des Wickelrahmens ({} Punkte): {}'.format(
        len(punkte), 'frei' if not treffer else ', '.join('{} {} Punkte FEHLER'.format(n, k)
                                                          for n, k in sorted(treffer.items()))))
    return len(treffer)


def einsetzen(b, werte):
    """Zusammenbau um die Napfspule (Rev. 30). Der Wickelrahmen steht schon in
    der Bodennut, danach werden eingesetzt:
      - die Seitenwände von hinten: Sie gleiten in x durch den Rahmen. Geprüft
        wird der ganze Querschnitt ihrer Nuten (y nut_y0 bis nut_y1, z vom
        Grund der Bodennut bis zum Grund der Nut im Oberholm), ab der
        Vorderkante der Platte nach hinten
      - die Oberholme von oben: Unter keinem Rahmenpunkt in ihrem Grundriss
        darf Holz des Oberholms liegen (der Punkt steckt dann in der Nut)
      - das Dach von hinten: Querschnitt der Dachnut, y ±dach_y, z innen_h
        bis dach_nut_z1
    Raster 0,5 mm. Gibt die Zahl der Fehler zurück."""
    w = werte
    rahmen = {n: t for n, t in b.teile.items() if n.startswith('Wickelrahmen_')}

    def im_querschnitt(x0, y0, y1, z0, z1):
        k = 0
        for t in rahmen.values():
            s = schnitt(aabb(t), ({'x': x0, 'y': y0, 'z': z0}, {'x': 1e6, 'y': y1, 'z': z1}))
            if s:
                k += sum(1 for p in raster(s[0], s[1], 0.5) if im_teil(t, p))
        return k

    ergebnis = []
    z_sw = (-w['nut_t'], w['holm_z0'] + w['nut_t'])
    for seite, y0, y1 in (('links', w['nut_y0'], w['nut_y1']), ('rechts', -w['nut_y1'], -w['nut_y0'])):
        ergebnis.append(('Seitenwand_{} von hinten'.format(seite), im_querschnitt(-w['sw_rand'], y0, y1, *z_sw)))
    ergebnis.append(('Dach von hinten', im_querschnitt(-w['sw_rand'], -w['dach_y'], w['dach_y'],
                                                       w['innen_h'], w['dach_nut_z1'])))
    for seite in ('links', 'rechts'):
        holm = b.teile['Oberholm_' + seite]
        hlo, hhi = aabb(holm)
        k = 0
        for t in rahmen.values():
            s = schnitt(aabb(t), (hlo, {'x': hhi['x'], 'y': hhi['y'], 'z': 1e6}))
            if not s:
                continue
            for p in raster(s[0], s[1], 0.5):
                if not im_teil(t, p):
                    continue
                z = hlo['z'] + 0.25
                while z <= p['z']:
                    if im_teil(holm, {'x': p['x'], 'y': p['y'], 'z': z}):
                        k += 1
                        break
                    z += 0.5
        ergebnis.append(('Oberholm_{} von oben'.format(seite), k))
    print('\nZusammenbau um die Napfspule (Rahmen steht in der Bodennut):')
    for titel, k in ergebnis:
        print('  {:28s} {}'.format(titel, 'frei' if not k else '{} Punkte stoßen an  FEHLER'.format(k)))
    return sum(1 for _, k in ergebnis if k)


def wickelrahmen_druck(b, werte):
    """Druck des Wickelrahmens (Rev. 32). Die vorderen Ecken liegen mit der
    Vorderseite (kleinstes x) auf dem Bett, gedruckt wird in +x, die hinteren
    seit Rev. 37 mit der Rückseite (größtes x), gedruckt in -x; Schichten von
    0,2 mm.
      - Überhang: In Querschnitten quer zu den Schenkeln (Raster 0,1 mm) muss
        jeder Punkt über der ersten Schicht in der Schicht darunter gestützt
        sein, höchstens 45° seitlich versetzt, oder eine Brücke bis 2 mm
        überspannen (die Nut der hinteren Lage).
      - Feder und Nut: Kein Punkt der Feder steckt in einer hinteren Ecke, und
        über jedem liegt eine (die Feder steckt in ihrer Nut). Im Spalt eines
        Schwalbenschwanzes der hinteren Lage (sr_sw_spiel) zählt die
        Nachbarschaft.
    Gibt die Zahl der Fehler zurück."""
    S, H, BRUECKE = 0.1, 0.2, 2.0
    seitlich = int(round(H / S))            # 45°
    w = werte
    rahmen = {n: t for n, t in sorted(b.teile.items()) if n.startswith(('Wickelrahmen_vorn_', 'Wickelrahmen_hinten_'))}
    hinten = {n: t for n, t in rahmen.items() if n.startswith('Wickelrahmen_hinten_')}
    streifen = {n: t for n, t in sorted(b.teile.items()) if n.startswith('Wickelrahmen_Abdeckung_')}
    ry = w.get('sr_ry', w['sr_y'])
    baender = {'y': [(w['sr_fy'] - 1, ry + 1), (-ry - 1, -w['sr_fy'] + 1)],
               'z': [(w['sr_z0'] - 1, w['sr_fz0'] + 1), (w['sr_fz1'] - 1, w['sr_z2'] + 1)]}
    # Senkung und Mutterntasche der Schrauben (Rev. 38) prüft verschraubung() genauer
    # (Stufen von 45°, Brückenschichten über der Tasche)
    achsen = [t.ops[0][1][2] for n, t in b.teile.items() if n.startswith('Schraube_Wickelrahmen_')]
    r_aus = max(w.get('sr_senk_d', 0.0), w.get('sr_mu_s', 0.0) * 2 / math.sqrt(3)) / 2 + 0.5

    def bei_schraube(p):
        return any((p['y'] - a['y']) ** 2 + (p['z'] - a['z']) ** 2 < r_aus ** 2 for a in achsen)

    def ueberhang(teil, achse='x', richtung=1, baender=baender):
        # Druckrichtung entlang `achse`, das Bett liegt bei der kleinsten (richtung +1)
        # bzw. größten Koordinate (-1). Ohne Bänder wird der ganze Querschnitt geprüft
        lo, hi = aabb(teil)
        start = lo[achse] if richtung > 0 else hi[achse]
        schichten = [start + richtung * (H / 2 + k * H) for k in range(int(round((hi[achse] - lo[achse]) / H)))]
        fehler = []
        andere = [m for m in 'xyz' if m != achse]
        # quer: Achse im Schnitt (u), fest: Lage des Schnitts längs des Schenkels
        for quer, fest in ((andere[0], andere[1]), (andere[1], andere[0])):
            for k in range(1, 10):
                f = lo[fest] + (hi[fest] - lo[fest]) * k / 10.0
                for u0, u1 in (baender[quer] if baender else [(lo[quer], hi[quer])]):
                    u0, u1 = max(u0, lo[quer]), min(u1, hi[quer])
                    if u1 - u0 < S:
                        continue
                    us = [u0 + (i + 0.5) * S for i in range(int((u1 - u0) / S))]
                    feld = [[im_teil(teil, {achse: x, quer: u, fest: f}) for u in us] for x in schichten]
                    for j in range(1, len(schichten)):
                        unten, reihe = feld[j - 1], feld[j]
                        n = len(us)
                        for i in range(n):
                            if not reihe[i] or any(unten[m] for m in range(max(0, i - seitlich),
                                                                         min(n, i + seitlich + 1))):
                                continue
                            if achsen and bei_schraube({achse: schichten[j], quer: us[i], fest: f}):
                                continue
                            stuetze = []
                            for schritt in (-1, 1):
                                m = i
                                while 0 <= m < n and reihe[m] and abs(m - i) * S <= BRUECKE:
                                    if unten[m]:
                                        stuetze.append(m)
                                        break
                                    m += schritt
                            if len(stuetze) < 2:
                                fehler.append((abs(schichten[j] - start), quer, us[i], fest, f))
        return fehler

    print('\nDruck des Wickelrahmens (vorn Vorderseite, hinten Rückseite auf dem Bett, Schnitte quer zu den '
          'Schenkeln):')
    anzahl = 0
    for name, teil in rahmen.items():
        f = ueberhang(teil, 'x', -1 if name in hinten else 1)
        if f:
            anzahl += 1
            h, q, u, fe, fw = f[0]
            print('  {:34s} {} Punkte hängen über, z. B. {:.1f} mm über dem Bett bei {} {:.1f}, {} {:.1f}  '
                  'FEHLER'.format(name, len(f), h, q, u, fe, fw))
        else:
            print('  {:34s} kein Überhang'.format(name))
    # Abdeckstreifen (Rev. 34): flach, die Außenseite auf dem Bett, die Rippe oben
    for name, teil in streifen.items():
        lo, _ = aabb(teil)
        f = ueberhang(teil, 'y', -1 if lo['y'] > 0 else 1, None)
        if f:
            anzahl += 1
            print('  {:34s} {} Punkte hängen über (Außenseite auf dem Bett)  FEHLER'.format(name, len(f)))
        else:
            print('  {:34s} kein Überhang (Außenseite auf dem Bett, Rippe oben)'.format(name))
    if len(streifen) != 2:
        anzahl += 1
        print('  Abdeckstreifen: {} statt 2  FEHLER'.format(len(streifen)))

    # Feder der vorderen Lage in der Nut der hinteren
    stecken, frei, punkte = 0, 0, 0
    boxen = {n: aabb(t) for n, t in hinten.items()}
    for name, teil in rahmen.items():
        if name in hinten:
            continue
        for op, form, opname in teil.ops:
            if op != 'DAZU' or '_Feder' not in opname:
                continue
            h = huelle(form)
            schritt = {m: 0.1 if h[m][1] - h[m][0] < 5 else 0.5 for m in 'xyz'}
            achsen = [[h[m][0] + (k + 0.5) * schritt[m] for k in range(int(round((h[m][1] - h[m][0]) / schritt[m])))]
                      for m in 'xyz']
            for x, y, z in itertools.product(*achsen):
                p = {'x': x, 'y': y, 'z': z}
                if not im_teil(teil, p):
                    continue
                # 1 mm hinter dem Kanalgrund: in der Klebezunge (Rev. 35) geht die Feder auf, sonst
                # liegt dort die hintere Lage (seit Rev. 36 ist sie hinten gerundet, deshalb nicht am Ende)
                darueber = dict(p, x=w['sr_kx1'] + 1.0)
                if im_teil(teil, darueber):
                    continue
                punkte += 1
                ziele = [n for n, (lo, hi) in boxen.items()
                         if lo['y'] <= y <= hi['y'] and lo['z'] <= z <= hi['z']]
                if any(im_teil(hinten[n], p) for n in ziele):
                    stecken += 1
                # Ein Punkt genau auf einem Stoß der hinteren Lage oder im Spalt ihres
                # Schwalbenschwanzes (Rev. 37) liegt in keiner Ecke: dann zählt die Nachbarschaft
                r = w.get('sr_sw_spiel', 0.0) + 0.05
                nah = [darueber] + [dict(darueber, **{m: p[m] + d}) for m in 'yz' for d in (-r, -0.01, 0.01, r)]
                if not any(im_teil(hinten[n], q) for n in ziele for q in nah):
                    frei += 1
    print('  Feder ({} Punkte): {} stecken in der hinteren Lage, {} ohne hintere Ecke darüber{}'.format(
        punkte, stecken, frei, '' if not (stecken or frei) and punkte else '  FEHLER'))
    return anzahl + (1 if stecken or frei or not punkte else 0)


KLEBE_MIN = 150.0               # mm² je Brücke zwischen den Lagen (unten hielt Rev. 34 mit ca. 270)


def klebeflaechen(b, werte):
    """Klebeflächen zwischen den Lagen des Wickelrahmens (Rev. 35). Gezählt
    werden Flächen, an denen eine vordere und eine hintere Ecke höchstens
    sr_kl_spiel auseinanderliegen: Rückseite von Kanalgrund, Füllstücken und
    Steg (x = sr_kx1) und Klebezunge an den Seitenschenkeln (|y| = nw_yi; bis
    Rev. 36 auch unter dem Steg). Raster 0,1 mm quer, 1 mm längs. Die Ecken bilden
    einen Ring: Jede muss mit zwei Ecken der anderen Lage je mindestens
    KLEBE_MIN mm² teilen, und alle hängen zusammen. Gibt die Zahl der Fehler
    zurück."""
    w = werte
    rahmen = {n: t for n, t in sorted(b.teile.items()) if n.startswith(('Wickelrahmen_vorn_', 'Wickelrahmen_hinten_'))}
    vorn = {n: (t, aabb(t)) for n, t in rahmen.items() if '_vorn_' in n}
    hinten = {n: (t, aabb(t)) for n, t in rahmen.items() if '_hinten_' in n}
    d, spalt = 0.05, w.get('sr_kl_spiel', 0.0)

    def stufen(a, b_, s):
        return [a + (k + 0.5) * s for k in range(int(round((b_ - a) / s)))]

    def wer(teile, p):
        for n, (t, (lo, hi)) in teile.items():
            if all(lo[m] <= p[m] <= hi[m] for m in 'xyz') and im_teil(t, p):
                return n
        return None

    flaeche = {}

    def zaehlen(punkte, achse, ebene, vz, a):
        # punkte: Dicts ohne `achse`; vorn liegt auf der Seite -vz der Ebene, hinten auf +vz
        for p in punkte:
            nv = wer(vorn, dict(p, **{achse: ebene - vz * d}))
            if not nv:
                continue
            nh = wer(hinten, dict(p, **{achse: ebene + vz * (spalt + d)}))
            if nh is None and spalt > 0:
                nh = wer(hinten, dict(p, **{achse: ebene + vz * d}))
            if nh:
                flaeche[(nv, nh)] = flaeche.get((nv, nh), 0.0) + a

    sy, sz, x0, x2 = w['sr_y'], w['sr_z2'], w['sr_kx1'], w['sr_x1']
    # Rückseite von Kanalgrund und Füllstücken: oben, unten, an den Seiten dazwischen
    zaehlen(({'y': y, 'z': z} for z in stufen(w['sr_fz1'] - 1, sz, 0.1) for y in stufen(-sy, sy, 1.0)),
            'x', x0, 1, 0.1)
    zaehlen(({'y': y, 'z': z} for z in stufen(w['sr_z0'], w['sr_fz0'] + 1, 0.1) for y in stufen(-sy, sy, 1.0)),
            'x', x0, 1, 0.1)
    for vz in (1, -1):
        zaehlen(({'y': vz * y, 'z': z} for y in stufen(w['sr_iy'], sy, 0.1)
                 for z in stufen(w['sr_fz0'] + 1, w['sr_fz1'] - 1, 1.0)), 'x', x0, 1, 0.1)
    # Klebezunge an den Seitenschenkeln
    for vz in (1, -1):
        zaehlen(({'x': x, 'z': z} for x in stufen(x0, x2, 0.1) for z in stufen(w['sr_z0'], sz, 1.0)),
                'y', vz * w['nw_yi'], vz, 0.1)

    kurz = lambda n: n.replace('Wickelrahmen_', '')
    print('\nKlebeflächen zwischen den Lagen des Wickelrahmens (Spalt bis {:.1f} mm, Brücke mindestens {:.0f} '
          'mm²):'.format(spalt, KLEBE_MIN))
    for (nv, nh), a in sorted(flaeche.items()):
        print('  {:20s} an {:22s} {:6.0f} mm²{}'.format(kurz(nv), kurz(nh), a, '' if a >= KLEBE_MIN else '  (schwach)'))
    # Ring: jede Ecke mit zwei starken Brücken, alles verbunden
    stark = [k for k, a in flaeche.items() if a >= KLEBE_MIN]
    grad = {n: sum(1 for k in stark if n in k) for n in rahmen}
    nachbarn = {n: {m for k in stark if n in k for m in k if m != n} for n in rahmen}
    erreicht, offen = set(), [next(iter(rahmen))]
    while offen:
        n = offen.pop()
        if n not in erreicht:
            erreicht.add(n)
            offen.extend(nachbarn[n] - erreicht)
    fehler = [kurz(n) for n, g in grad.items() if g < 2]
    ganz = len(erreicht) == len(rahmen)
    print('  Ring: {} Ecken, {} Brücken ab {:.0f} mm², kleinste {:.0f} mm², {}{}'.format(
        len(rahmen), len(stark), KLEBE_MIN, min(flaeche[k] for k in stark) if stark else 0,
        'alle verbunden' if ganz else 'NICHT verbunden',
        '' if ganz and not fehler else '  FEHLER (zu wenig Brücken: {})'.format(', '.join(fehler) or '-')))
    return 0 if ganz and not fehler else 1


def steckverbindungen(kf, b, ev):
    """Steckverbindungen am Wickelrahmen (Rev. 37).
      - Schwalbenschwanz je Stoß: Der Kopf des Zapfens liegt in der Ecke mit
        dem Zapfen, nicht in der Nachbarecke. Neben dem Hals hat die
        Nachbarecke Material, das weiter außen liegt als der Hals breit ist,
        der Kopf reicht dort hin (hinterschnitten): In der Rahmenebene lassen
        sich die Ecken nicht auseinanderziehen. Berührungen prüft
        ueberschneidungen().
      - Steckstifte: Jeder steckt in einer vorderen und einer hinteren Ecke,
        beide Löcher haben einen Grund und ringsum eine Wand (dünnste Wand
        mindestens WAND_MIN).
    Gibt die Zahl der Fehler zurück."""
    WAND_MIN = 1.6                      # vier Bahnen mit der 0,4-mm-Düse
    if not hasattr(kf, 'sr_schwalben'):
        return 0
    teile = b.teile
    fehler = 0
    l, b1, kx1 = ev('sr_sw_l'), ev('sr_sw_b1'), ev('sr_kx1')

    def drin(name, p):
        return name in teile and im_teil(teile[name], p)

    print('\nSteckverbindungen am Wickelrahmen (Rev. 37):')
    for lage_x, art, vz, mit, ohne, stoss in kf.sr_schwalben():
        t_mit, t_ohne = 'Wickelrahmen_{}_{}'.format(lage_x, mit), 'Wickelrahmen_{}_{}'.format(lage_x, ohne)
        baender = [tuple(ev(a) for a in bd) for bd in kf.sr_baender(lage_x, art)]
        uc, j = (baender[0][0] + baender[-1][1]) / 2, ev(stoss)

        def punkt(t, u):
            for u0, u1, x0, x1 in baender:
                if u0 < u < u1:
                    x = (x0 + x1) / 2
                    return {'x': x, 'y': vz * u, 'z': j - t} if art == 'seite' else {'x': x, 'y': j - vz * t, 'z': u}
            return None

        kopf = punkt(l - 0.3, uc)
        ok = kopf is not None and drin(t_mit, kopf) and not drin(t_ohne, kopf)
        for sg in (-1, 1):
            u = uc + sg * (b1 / 2 - 0.1)
            aussen, hals = punkt(l - 0.3, u), punkt(0.3, u)
            ok = ok and aussen is not None and hals is not None and drin(t_mit, aussen) and drin(t_ohne, hals)
        fehler += not ok
        print('  {:6s} {:5s} {:7s} Zapfen an {:12s} in {:12s} {}'.format(
            lage_x, art, {1: 'links', -1: 'rechts'}[vz] if art == 'seite' else '', mit, ohne,
            'hinterschnitten' if ok else 'hält nicht  FEHLER'))
    r_loch, tief = ev('sr_stift_dl') / 2, ev('sr_stift_l / 2 + sr_stift_luft')
    duenn = 1e9
    stifte = kf.sr_stifte(b)
    for name, y, z, vorn, hinten in stifte:
        cy, cz = ev(y), ev(z)
        ok = name in teile and drin(vorn, {'x': kx1 - tief - 0.3, 'y': cy, 'z': cz}) and \
            drin(hinten, {'x': kx1 + tief + 0.3, 'y': cy, 'z': cz})
        for teil, x in ((vorn, kx1 - 2.0), (hinten, kx1 + 2.0)):
            for k in range(16):
                a = 2 * math.pi * k / 16
                wand = 0.0
                while wand < 5.0 and drin(teil, {'x': x, 'y': cy + (r_loch + wand + 0.025) * math.cos(a),
                                                 'z': cz + (r_loch + wand + 0.025) * math.sin(a)}):
                    wand += 0.05
                duenn = min(duenn, wand)
        fehler += not ok
        if not ok:
            print('  {} steckt nicht in {} und {}  FEHLER'.format(name, vorn, hinten))
    zu_duenn = duenn < WAND_MIN
    fehler += zu_duenn
    print('  {} Steckstifte, je zur Hälfte in einer vorderen und einer hinteren Ecke, dünnste Wand am Loch '
          '{:.2f} mm (mindestens {:.1f}){}'.format(len(stifte), duenn, WAND_MIN, '  FEHLER' if zu_duenn else ''))
    return fehler


def lokal(teil, lo, hi):
    """Teil nur mit den Schritten, deren Hülle den Bereich lo..hi berührt (für
    Punkte darin gleichwertig, nur schneller)."""
    t = Teil(teil.name)
    for op, form, name in teil.ops:
        h = huelle(form)
        if all(h[m][0] < hi[m] and h[m][1] > lo[m] for m in 'xyz'):
            t.ops.append((op, form, name))
    return t


def druck_lokal(teil, bett, richtung, mitte, halb, tiefe, BRUECKE=6.5):
    """Druck eines Teils um eine Bohrung entlang x (Rev. 38): Schichten von
    0,2 mm ab dem Bett (x = bett, gedruckt in Richtung `richtung`) bis
    `tiefe`, Raster 0,1 mm in y und z im Quadrat ±halb um `mitte`. Jeder Punkt
    über der ersten Schicht muss gestützt sein: in der Schicht darunter
    höchstens 0,3 mm daneben (45° und Raster) oder als Brücke in y oder z, die
    auf beiden Seiten aufliegt, Spannweite höchstens BRUECKE (Brückenschichten
    über der Mutterntasche, 5,8 mm; der A1 überbrückt mit PETG deutlich mehr).
    Gibt die Liste der Fehlstellen zurück."""
    H, S = 0.2, 0.1
    n = int(round(2 * halb / S))
    us = [mitte['y'] - halb + (i + 0.5) * S for i in range(n)]
    vs = [mitte['z'] - halb + (i + 0.5) * S for i in range(n)]
    lagen = int(round(tiefe / H))
    xs = [bett + richtung * (H / 2 + k * H) for k in range(lagen)]
    lo = {'x': min(xs) - 1, 'y': us[0] - 1, 'z': vs[0] - 1}
    hi = {'x': max(xs) + 1, 'y': us[-1] + 1, 'z': vs[-1] + 1}
    t = lokal(teil, lo, hi)
    feld = [[[im_teil(t, {'x': x, 'y': u, 'z': v}) for v in vs] for u in us] for x in xs]
    nah = [(di, dj) for di in range(-3, 4) for dj in range(-3, 4) if di * di + dj * dj <= 9]
    weit = int(round(BRUECKE / S))
    fehler = []
    for k in range(1, lagen):
        unten, reihe = feld[k - 1], feld[k]
        for i in range(n):
            for j in range(n):
                if not reihe[i][j]:
                    continue
                if any(0 <= i + di < n and 0 <= j + dj < n and unten[i + di][j + dj] for di, dj in nah):
                    continue
                gut = False
                for di, dj in ((1, 0), (0, 1)):
                    stuetze = []
                    for vz in (-1, 1):
                        for m in range(1, weit + 1):
                            a, c = i + vz * m * di, j + vz * m * dj
                            if not (0 <= a < n and 0 <= c < n) or not reihe[a][c]:
                                break
                            if unten[a][c]:
                                stuetze.append(m)
                                break
                    gut = gut or (len(stuetze) == 2 and sum(stuetze) <= weit)
                if not gut:
                    fehler.append((abs(xs[k] - bett), us[i], vs[j]))
    return fehler


def verschraubung(kf, b, ev):
    """Verschraubung der Stöße oben und unten (Rev. 38, seit Rev. 39 für
    Senkschrauben M3 x 12 mit dem Kopf in einer Bohrung), seit Rev. 42 auch an
    den Seiten (durch beide Rippen, dazwischen ein Klotz im Schlitz).
      - Je Stoß eine Schraube durch die vordere Ecke und die hintere Ecke, die
        den Stoß überbrückt; neben ihr zwei Stifte in denselben Ecken.
        Berührungen mit Schraube und Mutter prüft ueberschneidungen().
      - Länge: Kopf unter der Vorderseite, Spitze ganz durch die Mutter und vor
        der Rückseite; Auflage der Mutter auf der hinteren Ecke; unter dem
        Kopf Material, das er gegen die Mutter zieht.
      - Wände um Bohrung, Senkung, Durchgangsloch und Tasche (mindestens
        WAND_MIN), auch zum Kanal und zur gefasten Unterkante des Stegs.
      - Druck: Bohrung und Senkung (vordere Ecke, Vorderseite auf dem Bett)
        und Tasche mit Brückenschichten (hintere Ecke, Rückseite auf dem Bett).
      - Bohrlehre: liegt unten und oben (um 180° um ihre Mitte gedreht) auf
        der vorderen Ecke, ohne sie zu durchdringen, die Zapfen in den Löchern
        der Stifte, die Führung über der Schraube.
      - An den Seiten (Rev. 42) statt der Stifte der Klotz: füllt den Schlitz
        zwischen den Rippen (Luft zu Rippen und Abdeckstreifen, Loch über der
        Schraube, Wand mindestens KLOTZ_MIN), die Rippen beider Ecken liegen
        an ihm an; die hintere Ecke überbrückt den Stoß der vorderen in z.
    Gibt die Zahl der Fehler zurück."""
    WAND_MIN, AUFLAGE_MIN, KLOTZ_MIN = 1.6, 5.0, 1.0
    if not hasattr(kf, 'sr_schrauben'):
        return 0
    teile, fehler = b.teile, 0
    x0, x1, kx1 = ev('sr_x0'), ev('sr_x1'), ev('sr_kx1')
    print('\nVerschraubung der Stöße (oben und unten Rev. 38/39, an den Seiten Rev. 42):')
    stifte = kf.sr_stifte(b)
    schrauben = kf.sr_schrauben(b)
    for lage, y, z, vorn, hinten in schrauben:
        seitlich = lage in ('links', 'rechts')
        cy, cz = ev(y), ev(z)
        sl, sh = aabb(teile['Schraube_Wickelrahmen_' + lage])
        ml, mh = aabb(teile['Mutter_Wickelrahmen_' + lage])
        tv, th = teile[vorn], teile[hinten]
        senk_x = ev('sr_senk_x')
        klotz, klotz_text = None, ''
        if seitlich:
            # An der Seite (Rev. 42): die hintere Ecke überbrückt den Stoß der vorderen Lage
            # (bei z = sr_zm) in ihrer Rippe; der Kopf zieht die vordere Rippe über den Klotz
            # gegen die hintere
            vz = 1 if lage == 'links' else -1
            jz = ev(kf.sr_stoss(vz, 'unten', False)[1])
            rx1, rx2 = ev('sr_rx1'), ev('sr_rx2')
            x_loch, x_hinten = rx1 - 0.15, rx2 + 0.75
            bruecke = all(im_teil(th, {'x': x_hinten, 'y': cy, 'z': jz + dz}) for dz in (-1.0, 1.0))
            klotz = teile.get('Wickelrahmen_Klotz_' + lage)
            klemmt = klotz is not None and all(
                im_teil(tv, {'x': senk_x + 1.0, 'y': cy, 'z': cz + dz}) and
                im_teil(klotz, {'x': (rx1 + rx2) / 2, 'y': cy, 'z': cz + dz}) and
                im_teil(th, {'x': x_hinten, 'y': cy, 'z': cz + dz}) for dz in (-2.5, 2.5))
            paar = []
            if klotz is not None:
                kl, kh = aabb(klotz)
                abd = teile['Wickelrahmen_Abdeckung_' + lage]
                al, ah = aabb(abd)
                luft_x = min(kl['x'] - rx1, rx2 - kh['x'])
                luft_y = (kl['y'] - ah['y']) if vz > 0 else (al['y'] - kh['y'])
                luft_rand = ev('aussen_y') - max(abs(kl['y']), abs(kh['y']))
                # Loch des Klotzes über der Schraube, Rippen beider Ecken auf seiner ganzen Länge
                loch = not im_teil(klotz, {'x': (rx1 + rx2) / 2, 'y': cy, 'z': cz})
                anlage = all(im_teil(tv, {'x': rx1 - 0.15, 'y': cy + 2.8 * vz, 'z': zz}) and
                             im_teil(th, {'x': rx2 + 0.15, 'y': cy + 2.8 * vz, 'z': zz})
                             for zz in (kl['z'] + 0.3, cz, kh['z'] - 0.3))
                k_wand = 1e9
                for k in range(24):
                    a = 2 * math.pi * k / 24
                    r = 0.0
                    p = lambda rr: {'x': (rx1 + rx2) / 2, 'y': cy + rr * math.cos(a), 'z': cz + rr * math.sin(a)}
                    while r < 6 and not im_teil(klotz, p(r)):
                        r += 0.05
                    d = 0.0
                    while d < 6 and im_teil(klotz, p(r + d)):
                        d += 0.05
                    k_wand = min(k_wand, d)
                k_ok = (luft_x >= 0.05 and luft_y >= 0.1 and luft_rand >= 0.5 and loch and anlage
                        and k_wand >= KLOTZ_MIN)
                klemmt = klemmt and k_ok
                klotz_text = ('; Klotz {:.1f} x {:.1f} x {:.0f} mm, Luft zu den Rippen {:.2f}, zum Abdeckstreifen '
                              '{:.2f}, zur Holzkante {:.1f} mm, Rippen liegen an: {}, dünnste Wand {:.2f} mm'
                              .format(kh['x'] - kl['x'], kh['y'] - kl['y'], kh['z'] - kl['z'], luft_x, luft_y,
                                      luft_rand, 'ja' if anlage else 'NEIN', k_wand))
            else:
                klotz_text = '; Klotz fehlt'
        else:
            # Die hintere Ecke überbrückt den Stoß der vorderen Lage (bei y = sr_ju bzw. sr_jo, 0
            # außer beim breiteren Rahmen) auf Höhe der Schraube
            jv = ev(kf.sr_stoss(1, lage, False)[0])
            x_loch, x_hinten = kx1 - 1.5, kx1 + 1.0
            bruecke = all(im_teil(th, {'x': x_hinten, 'y': jv + dy, 'z': cz}) for dy in (-1.0, 1.0))
            klemmt = im_teil(tv, {'x': senk_x + 2.0, 'y': cy, 'z': cz + 2.5}) and \
                im_teil(th, {'x': x_hinten, 'y': cy, 'z': cz + 2.5})
            paar = [n for n, _, _, v, h in stifte if v == vorn and h == hinten]
        kopf, spitze = sl['x'] - x0, sh['x']
        ok_l = kopf >= 0.1 and spitze >= mh['x'] - 0.05 and spitze <= x1 - 0.5
        # Auflage der Mutter: Material der hinteren Ecke direkt vor ihr, in ihrem Umriss
        r_m, d_s = ev('sr_mu_sw') / 2, ev('sr_schr_d') / 2
        auflage = 0.0
        for i in range(-70, 70):
            for k in range(-70, 70):
                u, v = (i + 0.5) * 0.05, (k + 0.5) * 0.05
                a, c = (v, u) if seitlich else (u, v)      # a längs der Ecken, c quer zu den Flächen
                if u * u + v * v <= d_s ** 2 or abs(c) > r_m or abs(a) * math.sqrt(3) / 2 + abs(c) / 2 > r_m:
                    continue
                if im_teil(th, {'x': ml['x'] - 0.05, 'y': cy + u, 'z': cz + v}):
                    auflage += 0.0025
        # Wände: vom Rand der Bohrung (vorn an der Vorderseite und in der Mitte),
        # der Senkung, des Durchgangslochs neben dem Kanal bzw. der Tasche und
        # des Lochs der hinteren Ecke nach außen
        wand, wo = 1e9, ''
        for t, x, name in ((tv, x0 + 0.7, 'Bohrung vorn'), (tv, (x0 + senk_x) / 2, 'Bohrung Mitte'),
                           (tv, senk_x + 0.3, 'Senkung'),
                           (tv, x_loch, 'Loch vor dem Klotz' if seitlich else 'Loch am Kanal'),
                           (th, x_hinten, 'Loch hinten'), (th, x1 - 2.0, 'Tasche')):
            for k in range(24):
                a = 2 * math.pi * k / 24
                r = 0.0
                while r < 6 and not im_teil(t, {'x': x, 'y': cy + r * math.cos(a), 'z': cz + r * math.sin(a)}):
                    r += 0.05
                d = 0.0
                while d < 6 and im_teil(t, {'x': x, 'y': cy + (r + d) * math.cos(a), 'z': cz + (r + d) * math.sin(a)}):
                    d += 0.05
                if d < wand:
                    wand, wo = d, name
        # Druck: Senkung auf dem Bett der vorderen, Tasche und Brücken auf dem Bett der hinteren Ecke
        f_v = druck_lokal(tv, x0, 1, {'y': cy, 'z': cz}, 4.0, senk_x - x0 + 2.0)
        f_h = druck_lokal(th, x1, -1, {'y': cy, 'z': cz}, 4.5, ev('sr_mu_t') + 1.0)
        ok = bruecke and klemmt and (seitlich or len(paar) >= 2) and ok_l and auflage >= AUFLAGE_MIN \
            and wand >= WAND_MIN
        fehler += (not ok) + bool(f_v) + bool(f_h)
        kurz = lambda n: n.replace('Wickelrahmen_', '')
        print('  {:6s} y {:+.2f} z {:.2f}: durch {} und {} (überbrückt den Stoß: {}){}; Kopf '
              '{:.1f} mm unter der Vorderseite (Bohrung Ø {:.0f}), Spitze {:.1f} mm hinter der Mutter und {:.1f} mm '
              'vor der Rückseite, Auflage der Mutter {:.1f} mm², dünnste Wand {:.2f} mm ({}){}{}'.format(
                  lage, cy, cz, kurz(vorn), kurz(hinten), 'ja' if bruecke else 'NEIN',
                  '' if seitlich else ', Stifte daneben: ' + (', '.join(kurz(n) for n in paar) or '-'),
                  kopf, ev('sr_senk_d'), spitze - mh['x'], x1 - spitze,
                  auflage, wand, wo, klotz_text, '' if ok else '  FEHLER'))
        for titel, f in (('Bohrung und Senkung (Vorderseite auf dem Bett)', f_v), ('Tasche mit Brücken (Rückseite auf dem Bett)', f_h)):
            print('        Druck {}: {}'.format(titel, 'gestützt' if not f else
                                              '{} Punkte hängen über, z. B. {:.1f} mm über dem Bett bei y {:.1f}, '
                                              'z {:.1f}  FEHLER'.format(len(f), *f[0])))
    # Bohrlehre: in Arbeitslage am unteren Stoß, oben um 180° gedreht (sie ist symmetrisch)
    lehre = teile.get('Bohrlehre_Wickelrahmen')
    if lehre is None:
        print('  Bohrlehre_Wickelrahmen fehlt  FEHLER')
        return fehler + 1
    lo, hi = aabb(lehre)
    _, yu, _, _, _ = schrauben[0]
    mu = {'y': ev(yu), 'z': ev('sr_stift_zu')}       # Mitte der Lehre: Schraube in y, Stifte in z
    zapfen = [f[2] for op, f, n in lehre.ops if '_Zapfen_' in n]
    fuehrung = [f[2] for op, f, n in lehre.ops if n.endswith('_Fuehrung')]
    sym = all(abs((lo[m] + hi[m]) / 2 - mu[m]) < 1e-6 for m in 'yz')
    for lage, y, z, vorn, hinten in schrauben:
        if lage not in ('unten', 'oben'):
            continue                    # an den Seiten (Rev. 42) ohne Lehre: neue Ecken
        # Lage der Lehre an diesem Stoß: unten wie modelliert, oben um 180° um
        # ihre Mitte gedreht (y und z gespiegelt) auf Höhe der oberen Stifte
        c = {'y': ev(y), 'z': ev('sr_stift_zu' if lage == 'unten' else 'sr_stift_zo')}
        vz = 1 if lage == 'unten' else -1

        def q(p, c=c, vz=vz):
            return {'x': p.get('x', 0.0), 'y': c['y'] + vz * (p['y'] - mu['y']), 'z': c['z'] + vz * (p['z'] - mu['z'])}
        ql, qh = q(lo), q(hi)
        tv = lokal(teile[vorn], {m: min(ql[m], qh[m]) - 1 for m in 'xyz'},
                   {m: max(ql[m], qh[m]) + 1 for m in 'xyz'})
        stoesst, liegt = 0, 0.0
        for p in raster(lo, hi, 0.2):
            if im_teil(lehre, p) and im_teil(tv, q(p)):
                stoesst += 1
        n_y, n_z = int(round((hi['y'] - lo['y']) / 0.2)), int(round((hi['z'] - lo['z']) / 0.2))
        for i in range(n_y):
            for k in range(n_z):
                p = {'x': kx1 + 0.05, 'y': lo['y'] + (i + 0.5) * 0.2, 'z': lo['z'] + (k + 0.5) * 0.2}
                if im_teil(lehre, p) and im_teil(tv, dict(q(p), x=kx1 - 0.05)):
                    liegt += 0.04
        loecher = {(round(ev(sy), 6), round(ev(sz), 6)) for n, sy, sz, v, h in stifte if v == vorn}
        in_loch = all((round(q(p)['y'], 6), round(q(p)['z'], 6)) in loecher for p in zapfen)
        ueber = all(abs(q(p)['y'] - ev(y)) < 1e-6 and abs(q(p)['z'] - ev(z)) < 1e-6 for p in fuehrung)
        ok = sym and stoesst == 0 and liegt >= 100 and in_loch and ueber and len(zapfen) == 2 and fuehrung
        fehler += not ok
        print('  Bohrlehre {:5s} auf {}: {} Punkte in der Ecke, liegt auf {:.0f} mm², Zapfen in den Stiftlöchern: '
              '{}, Führung über der Schraube: {}{}'.format(lage, vorn.replace('Wickelrahmen_', ''), stoesst, liegt,
                                                           'ja' if in_loch else 'NEIN', 'ja' if ueber else 'NEIN',
                                                           '' if ok else '  FEHLER'))
    return fehler


def modell_pruefen(kf, ev, werte):
    b = modell(kf, ev)
    neu = {n for n in b.teile if kf.gruppe_von(n) == 'Elektronik' or n.startswith(NEU_PRAEFIX)}
    titel = 'Kastenfalle Rev. {}'.format(kf.REVISION)
    print('\n' + '=' * 78)
    print('{}: {} Teile, davon geprüft: {}'.format(titel, len(b.teile), len(neu)))
    for g, _ in kf.GRUPPEN:
        print('  {:20s} {}'.format(g, sorted(n for n in b.teile if kf.gruppe_von(n) == g and n in neu)))
    print('ohne Gruppe:', [n for n in b.teile if kf.gruppe_von(n) == 'Sonstiges'])
    mehrfach = [n for n in b.teile if not any(op == 'NEU' for op, _, _ in b.teile[n].ops)]
    fehler = len(b.verdreht) + len(mehrfach)
    print('\nBereiche groß vor klein:', b.verdreht or 'keine')
    if mehrfach:
        print('Teile ohne Grundkörper:', mehrfach)
    fehler += ueberschneidungen(b, neu)
    fehler += spule_in_nut(b)
    fehler += einsetzen(b, werte)
    fehler += wickelrahmen_druck(b, werte)
    fehler += klebeflaechen(b, werte)
    fehler += steckverbindungen(kf, b, ev)
    fehler += verschraubung(kf, b, ev)
    fehler += klappe_pruefen(b, werte)
    fehler += akku_entnehmen(b, werte)
    fehler += ls_bauteile_einsetzen(kf, b)

    print('\nDruckteile (AABB in mm):')
    for n in sorted(neu):
        if n.startswith(('REF_', 'Dach')) or n == 'Scharnierstift':     # Dach und Dachleisten: Platten
            continue
        lo, hi = aabb(b.teile[n])
        d = [hi[m] - lo[m] for m in 'xyz']
        if max(d) > 250:
            fehler += 1
        print('  {:30s} {:6.1f} x {:6.1f} x {:6.1f}{}'.format(n, *d, '  ZU GROSS' if max(d) > 250 else ''))

    print('\nBericht Dach, Führungsschienen, Napfspule, Elektronik und Lichtschranken:')
    zeilen = (kf.hinweise_dach(b) + kf.hinweise_fuehrung(b) + kf.hinweise_napfspule(b)
              + kf.hinweise_elektronik(b) + kf.hinweise_lichtschranken(b))
    for zeile in zeilen:
        fehler += zeile.startswith('!')
        print('  -', zeile)
    print('\n{}: {}'.format(titel, 'alles passt.' if not fehler else '{} Fehler.'.format(fehler)))
    return fehler


def ls_bauteile_einsetzen(kf, b):
    """Lichtschranken (Rev. 43): IR-LED bzw. Fototransistor (REF_LS_*) von außen in die
    Fassung der Abdeckung schieben, in 0,5-mm-Schritten vom Rand der Abdeckung bis an den
    Anschlag. Kein Punkt des Bauteils darf dabei in der Abdeckung liegen. Bis Rev. 42 schloss
    die Rückwand die Fassung ganz ein, das Bauteil kam nicht hinein. Dazu: Der Lichtkanal ist
    von der Bohrung in der Seitenwand bis zum Bauteil frei."""
    fehler = 0
    w = b.wert
    print('\nLichtschranken: Bauteil von außen in die Fassung schieben:')
    for name, x, z in kf.LICHTSCHRANKEN:
        for seite, vz in (('links', 1), ('rechts', -1)):
            bt, ab = b.teile['REF_LS_{}_{}'.format(name, seite)], b.teile['Abdeckung_LS_{}_{}'.format(name, seite)]
            lo, hi = aabb(bt)
            punkte = [p for p in raster(lo, hi, 0.5) if im_teil(bt, p)]
            weg = w('lsh_y1') * 10 - w('lsh_y_b') * 10 + 1
            stoss = 0
            for k in range(int(math.ceil(weg / 0.5)) + 1):
                dy = vz * k * 0.5
                stoss += sum(im_teil(ab, {'x': p['x'], 'y': p['y'] + dy, 'z': p['z']}) for p in punkte)
            # Achse des Lichtkanals von der Innenseite der Seitenwand bis zur Spitze des Bauteils
            xm, zm = w(x) * 10, w(z) * 10
            achse = [{'x': xm + dx, 'y': vz * yy, 'z': zm + dz}
                     for yy in [w('innen_b / 2') * 10 + 0.25 * i for i in
                                range(int((w('lsh_y_b') - w('innen_b / 2')) * 40))]
                     for dx, dz in ((0, 0), (1.5, 0), (-1.5, 0), (0, 1.5), (0, -1.5))]
            zu = [t.name for t in b.teile.values() if t.isLightBulbOn and t is not bt
                  and any(im_teil(t, q) for q in achse)]
            fehler += bool(stoss) + bool(zu)
            print('  {} {:6s}: {} Punkte, {:.1f} mm Weg, {}; Lichtkanal {}'.format(
                name, seite, len(punkte), weg, 'frei' if not stoss else 'stößt an ({} Treffer)  FEHLER'.format(stoss),
                'frei' if not zu else 'verdeckt durch ' + ', '.join(zu) + '  FEHLER'))
    return fehler


def akku_entnehmen(b, werte):
    """Testbox (Rev. 40): den NP-F-Akku von der Akkuplatte nehmen, bei offener Klappe.
    Er schiebt längs (x) bis 15 mm ab, nach vorn oder nach hinten (je nach Platte), geht
    4 mm von der Platte weg (y) und dann nach oben aus dem Fach. Geprüft wird jeder
    Schritt gegen alle Teile außer Akku und Klappe."""
    akku = b.teile.get('REF_Akku_NPF')
    if akku is None or 'REF_Stecker_8V' not in b.teile:
        return 0
    lo, hi = aabb(akku)
    punkte = [p for p in raster(lo, hi, 3.0)]
    weg = {n: t for n, t in b.teile.items()
           if n not in ('REF_Akku_NPF', 'Klappe_Akkufach') and t.isLightBulbOn}
    boxen = {n: aabb(t) for n, t in weg.items()}
    hoch = werte['geh_z1'] + 5 - lo['z']
    print('\nAkku abnehmen (Testbox, Klappe offen):')
    fehler = 0
    for richtung, vz in (('nach vorn', -1), ('nach hinten', 1)):
        schritte = ([(vz * dx, 0, 0) for dx in (5, 10, 15)] + [(vz * 15, 4, 0)]
                    + [(vz * 15, 4, dz) for dz in range(5, int(hoch) + 5, 5)])
        stoss = set()
        for dx, dy, dz in schritte:
            vlo = {'x': lo['x'] + dx, 'y': lo['y'] + dy, 'z': lo['z'] + dz}
            vhi = {'x': hi['x'] + dx, 'y': hi['y'] + dy, 'z': hi['z'] + dz}
            nahe = [n for n, bx in boxen.items() if schnitt(bx, (vlo, vhi))]
            for p in punkte:
                q = {'x': p['x'] + dx, 'y': p['y'] + dy, 'z': p['z'] + dz}
                stoss |= {n for n in nahe if im_teil(weg[n], q)}
        fehler += bool(stoss)
        print('  {} schieben, 4 mm weg, {:.0f} mm hoch: {}'.format(
            richtung, hoch, 'frei' if not stoss else 'stößt an ' + ', '.join(sorted(stoss)) + '  FEHLER'))
    return fehler


def gehaeuse_pruefen(kf):
    """Die andere Variante des Gehäuses (TESTBOX umgeschaltet), nur was sie betrifft:
    Überschneidungen ihrer Teile und der Elektronik, Klappe, Bauraum und Bericht."""
    ev, werte = auswerter(kf)
    b = modell(kf, ev)
    titel = 'Kastenfalle Rev. {} mit {}'.format(
        kf.REVISION, 'Testbox (TESTBOX = True)' if kf.TESTBOX else 'Elektronikgehäuse (TESTBOX = False)')
    print('\n' + '=' * 78)
    print(titel)
    neu = {n for n in b.teile if kf.gruppe_von(n) == 'Elektronik' or n.startswith(GEHAEUSE_PRAEFIX)}
    fehler = len(b.verdreht)
    print('Bereiche groß vor klein:', b.verdreht or 'keine')
    fehler += ueberschneidungen(b, neu) + klappe_pruefen(b, werte) + akku_entnehmen(b, werte)
    print('\nDruckteile (AABB in mm):')
    for n in sorted(neu):
        if n.startswith('REF_') or n == 'Scharnierstift':
            continue
        lo, hi = aabb(b.teile[n])
        d = [hi[m] - lo[m] for m in 'xyz']
        fehler += max(d) > 250
        print('  {:30s} {:6.1f} x {:6.1f} x {:6.1f}{}'.format(n, *d, '  ZU GROSS' if max(d) > 250 else ''))
    print('\nBericht Elektronik:')
    for zeile in kf.hinweise_elektronik(b) + [z for z in kf.hinweise_napfspule(b) if 'Elektronik weit' in z]:
        fehler += zeile.startswith('!')
        print('  -', zeile)
    print('\n{}: {}'.format(titel, 'alles passt.' if not fehler else '{} Fehler.'.format(fehler)))
    return fehler


def main():
    kf = laden()
    ev, werte = auswerter(kf)
    fehler = modell_pruefen(kf, ev, werte)
    fehler += gehaeuse_pruefen(laden(not kf.TESTBOX))
    print('\n' + ('Alles passt.' if not fehler else '{} Fehler.'.format(fehler)))
    return 1 if fehler else 0


if __name__ == '__main__':
    sys.exit(main())
