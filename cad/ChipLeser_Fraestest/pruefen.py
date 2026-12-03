#!/usr/bin/env python3
"""Prüft ChipLeser_Fraestest.py ohne Fusion.

Wertet alle Parameter mit ihren Standardwerten aus, baut das Modell mit einem
Aufzeichner nach (Quader, Zylinder, Ringe, Prisma und Drehteil in mm,
Reihenfolge wie im Skript) und prüft:

  - dass jeder Bereich von klein nach groß angegeben ist (sonst bricht Fusion
    bei der Bemaßung ab) und jedes Teil mit einem Grundkörper beginnt
  - dass jeder Schnitt Material trifft und jeder Anbau den Körper berührt
    (ein Schnitt ins Leere bricht in Fusion ab)
  - Überschneidungen zwischen allen Teilen auf einem Raster von 0,25–2 mm
  - dass Füllstück und Spulenträger ganz in der Platte stecken und nichts
    unter der Plattenunterseite herausschaut
  - dass Elektronikhalter und Haube neben der Platte bleiben
  - den Überhang des Spulenträgers beim Drucken (höchstens 45°)
  - die Druckteile gegen den Bauraum des A1
  - dass jedes Material in MATERIAL_PRAEFIX ein Schlüssel in MATERIALIEN
    (Standardblock) ist
  - den Bericht des Skripts (Zeilen mit "!" sind Fehler, bis auf die zwei
    festen Hinweise zum Messen und zur Sicherheit)

Der Teil des Skripts, der mit Fusion spricht, läuft hier nicht. Den prüft
trockenlauf.py.

Aufruf:  python3 pruefen.py        (nur Python 3, keine Pakete)
Rückgabe 1, wenn etwas nicht passt. Nach Änderungen am Skript laufen lassen.
"""
import importlib.util
import itertools
import math
import os
import re
import sys
import types

PFAD = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ChipLeser_Fraestest.py')
# Berichtszeilen mit "!", die immer erscheinen (Erinnerungen, keine Fehler)
FESTE_HINWEISE = ('! Vor dem Fräsen und Drucken messen', '! Sicherheit:')


def laden(pfad=PFAD):
    """Das Fusion-Skript als Modul laden, adsk wird durch Attrappen ersetzt."""
    adsk = types.ModuleType('adsk')
    core = types.ModuleType('adsk.core')
    fusion = types.ModuleType('adsk.fusion')
    fusion.FeatureOperations = types.SimpleNamespace(
        NewBodyFeatureOperation='NEU', JoinFeatureOperation='DAZU', CutFeatureOperation='WEG')
    adsk.core, adsk.fusion = core, fusion
    sys.modules.update({'adsk': adsk, 'adsk.core': core, 'adsk.fusion': fusion})
    spec = importlib.util.spec_from_file_location('ChipLeser_Fraestest', pfad)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def auswerter(mod):
    """Ausdrücke wie in Fusion auswerten, Ergebnis in mm."""
    werte = {}

    def ev(a):
        a = re.sub(r'\b(mm|deg)\b', '', a)
        return float(eval(a, {'__builtins__': {}}, werte))

    for name, ausdruck, _, _ in mod.PARAMETER:
        werte[name] = ev(ausdruck)
    for name, ausdruck, _ in mod.ABGELEITET:
        werte[name] = ev(ausdruck)
    return ev, werte


class Teil:
    def __init__(self, name):
        self.name, self.ops, self.isLightBulbOn = name, [], True


class Aufzeichner:
    """Nimmt die Aufrufe der Bau-Funktionen statt Fusion entgegen. Formen in mm."""

    def __init__(self, ev):
        self.ev = ev
        self.teile = {}
        self.verdreht = []      # Bereiche, die groß vor klein stehen
        self.ungebunden = []

    def _ordnung(self, name, *paare):
        for a, b in paare:
            if self.ev(a) > self.ev(b) + 1e-9:
                self.verdreht.append('{}: {} > {}'.format(name, a, b))

    def wert(self, a):
        return self.ev(a) / 10.0

    def mm(self, a):
        return self.ev(a)

    def koerper(self, name):
        return self.teile[name]

    def _ablegen(self, name, form, op, koerper):
        if op == 'NEU':
            assert koerper not in self.teile, 'doppelt angelegt: ' + koerper
            self.teile[koerper] = Teil(koerper)
        assert koerper in self.teile, 'kein Grundkörper: {} ({})'.format(koerper, name)
        self.teile[koerper].ops.append((op, form, name))

    def quader(self, name, x0, x1, y0, y1, z0, z1, op, koerper):
        self._ordnung(name, (x0, x1), (y0, y1), (z0, z1))
        self._ablegen(name, ('box', (self.ev(x0), self.ev(x1)), (self.ev(y0), self.ev(y1)),
                             (self.ev(z0), self.ev(z1))), op, koerper)

    def zylinder(self, name, cx, cy, d, z0, z1, op, koerper, d_innen=None):
        self._ordnung(name, (z0, z1))
        if d_innen:
            self._ordnung(name, (d_innen, d))
        self._ablegen(name, ('zyl', self.ev(cx), self.ev(cy), self.ev(d),
                             self.ev(d_innen) if d_innen else None, (self.ev(z0), self.ev(z1))), op, koerper)

    def prisma(self, name, punkte, z0, z1, op, koerper):
        self._ordnung(name, (z0, z1))
        self._ablegen(name, ('prisma', [(x * 10, y * 10) for x, y in punkte],
                             (self.ev(z0), self.ev(z1))), op, koerper)

    def drehteil(self, name, cx, profil, op, koerper):
        self._ablegen(name, ('dreh', self.ev(cx), 0.0, [(r * 10, z * 10) for r, z in profil]), op, koerper)

    def loch_y(self, name, cx, cz, d, y0, y1, koerper):
        self._ordnung(name, (y0, y1))
        self._ablegen(name, ('zyl_y', self.ev(cx), self.ev(cz), self.ev(d), (self.ev(y0), self.ev(y1))),
                      'WEG', koerper)


def im_vieleck(pt, poly):
    x, y = pt
    innen = False
    for i in range(len(poly)):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % len(poly)]
        if (y1 > y) != (y2 > y):
            if x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
                innen = not innen
    return innen


def drin(form, p):
    art = form[0]
    x, y, z = p
    if art == 'box':
        _, bx, by, bz = form
        return bx[0] < x < bx[1] and by[0] < y < by[1] and bz[0] < z < bz[1]
    if art == 'zyl':
        _, cx, cy, d, di, (z0, z1) = form
        if not z0 < z < z1:
            return False
        r2 = (x - cx) ** 2 + (y - cy) ** 2
        return r2 < (d / 2) ** 2 and not (di and r2 <= (di / 2) ** 2)
    if art == 'zyl_y':
        _, cx, cz, d, (y0, y1) = form
        return y0 < y < y1 and (x - cx) ** 2 + (z - cz) ** 2 < (d / 2) ** 2
    if art == 'prisma':
        _, poly, (z0, z1) = form
        return z0 < z < z1 and im_vieleck((x, y), poly)
    _, cx, cy, poly = form
    return im_vieleck((math.hypot(x - cx, y - cy), z), poly)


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
    """Achsparallele Hülle einer Form: ((x0, x1), (y0, y1), (z0, z1))."""
    art = form[0]
    if art == 'box':
        return form[1], form[2], form[3]
    if art == 'zyl':
        _, cx, cy, d, _, zz = form
        return (cx - d / 2, cx + d / 2), (cy - d / 2, cy + d / 2), zz
    if art == 'zyl_y':
        _, cx, cz, d, yy = form
        return (cx - d / 2, cx + d / 2), yy, (cz - d / 2, cz + d / 2)
    if art == 'prisma':
        _, poly, zz = form
        return ((min(q[0] for q in poly), max(q[0] for q in poly)),
                (min(q[1] for q in poly), max(q[1] for q in poly)), zz)
    _, cx, cy, poly = form
    r = max(q[0] for q in poly)
    return (cx - r, cx + r), (cy - r, cy + r), (min(q[1] for q in poly), max(q[1] for q in poly))


def aabb(teil):
    lo, hi = [1e9] * 3, [-1e9] * 3
    for op, form, _ in teil.ops:
        if op in ('NEU', 'DAZU'):
            for k, (a, c) in enumerate(huelle(form)):
                lo[k], hi[k] = min(lo[k], a), max(hi[k], c)
    return lo, hi


def raster(lo, hi, schritt):
    achsen = []
    for k in range(3):
        n = max(1, int(math.ceil((hi[k] - lo[k]) / schritt)))
        achsen.append([lo[k] + (i + 0.5) * (hi[k] - lo[k]) / n for i in range(n)])
    return itertools.product(*achsen)


def modell(mod, ev):
    b = Aufzeichner(ev)
    mod.alles_bauen(b)
    return b


def ueberschneidungen(b):
    boxen = {n: aabb(t) for n, t in b.teile.items()}
    fehler = 0
    print('\nÜberschneidungen (Raster 0,25–2 mm):')
    for a, c in itertools.combinations(sorted(b.teile), 2):
        lo = [max(boxen[a][0][k], boxen[c][0][k]) for k in range(3)]
        hi = [min(boxen[a][1][k], boxen[c][1][k]) for k in range(3)]
        if not all(hi[k] - lo[k] > 1e-6 for k in range(3)):
            continue
        vol = (hi[0] - lo[0]) * (hi[1] - lo[1]) * (hi[2] - lo[2])
        schritt = 0.25 if vol < 3e3 else 0.5 if vol < 3e4 else 1.0 if vol < 4e5 else 2.0
        treffer = [p for p in raster(lo, hi, schritt) if im_teil(b.teile[a], p) and im_teil(b.teile[c], p)]
        if treffer:
            fehler += 1
            print('  {} <-> {}: {} Punkte, x {:.1f}..{:.1f} y {:.1f}..{:.1f} z {:.1f}..{:.1f}  FEHLER'.format(
                a, c, len(treffer), *[f(p[k] for p in treffer) for k in range(3) for f in (min, max)]))
    if not fehler:
        print('  keine')
    return fehler


def stuetzstellen(lo, hi, n=22, rand=0.02):
    """Koordinaten je Achse: Raster im Bereich, dazu Lagen dicht innen an beiden Grenzen."""
    achsen = []
    for a, c in zip(lo, hi):
        k = max(1, min(n, int(math.ceil((c - a) / 0.25))))
        achsen.append(sorted({a + rand, c - rand} | {a + (i + 0.5) * (c - a) / k for i in range(k)}))
    return achsen


def wirkung_pruefen(b):
    """Jedes Feature gegen den Stand des Körpers davor: Ein Schnitt muss Material
    treffen, ein Anbau den Körper berühren oder durchdringen."""
    fehler = []
    for name, teil in sorted(b.teile.items()):
        stand = Teil(name)
        for op, form, feature in teil.ops:
            if op == 'NEU':
                stand.ops.append((op, form, feature))
                continue
            (x0, x1), (y0, y1), (z0, z1) = huelle(form)
            lo, hi = [x0, y0, z0], [x1, y1, z1]
            if op == 'WEG':
                # auf den Körper beschneiden, sonst liegt das Raster bei langen Schnitten daneben
                slo, shi = aabb(stand)
                lo, hi = [max(a, c) for a, c in zip(lo, slo)], [min(a, c) for a, c in zip(hi, shi)]
                trifft = all(c - a > 1e-6 for a, c in zip(lo, hi)) and any(
                    drin(form, q) and im_teil(stand, q) for q in itertools.product(*stuetzstellen(lo, hi)))
                if not trifft:
                    fehler.append('{}: Schnitt {} trifft kein Material'.format(name, feature))
            else:
                # Berührung: Punkte dicht außerhalb der Form liegen im Körper, oder beide durchdringen sich
                d = 0.05
                achsen = stuetzstellen([a - d for a in lo], [c + d for c in hi], rand=d / 2)
                if not any(im_teil(stand, q) for q in itertools.product(*achsen)):
                    fehler.append('{}: Anbau {} berührt den Körper nicht'.format(name, feature))
            stand.ops.append((op, form, feature))
    print('\nWirkung der Features (Schnitt trifft Material, Anbau berührt):', 'passt' if not fehler else '')
    for f in fehler:
        print('  FEHLER', f)
    return len(fehler)


def einbau_pruefen(b, w, stationen):
    """Lagen, die sich aus den Hüllen ablesen lassen."""
    fehler = []
    boden, grund = w['z_u'], -w['rest']
    for name in ('Fuellstueck_R', 'Spulentraeger_K', 'REF_Antenne_R', 'REF_Spule_K'):
        lo, hi = aabb(b.teile[name])
        if lo[2] < boden - 1e-6 or hi[2] > grund + 1e-6:
            fehler.append('{} liegt nicht zwischen Plattenunterseite und Taschengrund: z {:.2f}..{:.2f}'.format(
                name, lo[2], hi[2]))
    for name, t in b.teile.items():
        lo, _ = aabb(t)
        if lo[2] < boden - 1e-6:
            fehler.append('{} reicht unter den Boden: z {:.2f}'.format(name, lo[2]))
    for s, _, _, _ in stationen:
        plo, phi = aabb(b.teile['Platte_' + s])
        for name in ('Elektronikhalter_' + s, 'Haube_' + s, 'REF_Lesemodul_' + s, 'REF_Batterie_' + s):
            lo, hi = aabb(b.teile[name])
            if not (hi[1] <= plo[1] + 1e-6 or lo[1] >= phi[1] - 1e-6):
                fehler.append('{} ragt über die Platte {}: y {:.1f}..{:.1f}'.format(name, s, lo[1], hi[1]))
            if not (plo[0] - 1e-6 <= lo[0] and hi[0] <= phi[0] + 1e-6):
                fehler.append('{} steht vorn oder hinten über die Platte {} hinaus: x {:.1f}..{:.1f}'.format(
                    name, s, lo[0], hi[0]))
    print('\nEinbau (Hüllen):', 'passt' if not fehler else '')
    for f in fehler:
        print('  FEHLER', f)
    return len(fehler)


def ueberhang_pruefen(b):
    """Spulenträger: Gedruckt wird mit dem flachen Flansch (im Modell oben) auf
    dem Druckbett. Jede Kante des Querschnitts, deren Material beim Drucken
    über Luft liegt, darf höchstens 45° von der Senkrechten abweichen."""
    profil = next(form for op, form, _ in b.teile['Spulentraeger_K'].ops if form[0] == 'dreh')[3]
    flaeche = sum(profil[i][0] * profil[(i + 1) % len(profil)][1] - profil[(i + 1) % len(profil)][0] * profil[i][1]
                  for i in range(len(profil)))
    fehler = 0
    z_bett = max(q[1] for q in profil)
    for i in range(len(profil)):
        (r0, z0), (r1, z1) = profil[i], profil[(i + 1) % len(profil)]
        dr, dz = r1 - r0, z1 - z0
        # Außennormale des Vielecks; Druckrichtung ist -z im Modell (flacher Flansch oben)
        nr, nz = (dz, -dr) if flaeche > 0 else (-dz, dr)
        laenge = math.hypot(dr, dz)
        if nz > 1e-9 and not (abs(z0 - z_bett) < 1e-9 and abs(z1 - z_bett) < 1e-9):
            winkel = math.degrees(math.acos(min(1.0, nz / laenge)))     # 0° = waagerechte Decke
            if winkel < 45 - 1e-6:
                fehler += 1
                print('  FEHLER Überhang: Kante ({:.2f}, {:.2f}) – ({:.2f}, {:.2f}) nur {:.0f}° steil'.format(
                    r0, z0, r1, z1, winkel))
    print('\nSpulenträger, Überhang beim Drucken:', 'höchstens 45°' if not fehler else '')
    return fehler


def main():
    mod = laden()
    ev, werte = auswerter(mod)
    b = modell(mod, ev)
    print('{} Rev. {}: {} Parameter, {} Teile'.format(
        mod.SKRIPT_NAME, mod.REVISION, len(mod.PARAMETER) + len(mod.ABGELEITET), len(b.teile)))
    namen = [e[0] for e in mod.PARAMETER] + [e[0] for e in mod.ABGELEITET]
    doppelt = sorted({n for n in namen if namen.count(n) > 1})
    fehler = len(b.verdreht) + len(doppelt)
    print('Parameter doppelt:', doppelt or 'keine')
    print('Bereiche groß vor klein:', b.verdreht or 'keine')

    print('\nTeile (Hülle in mm):')
    for n in sorted(b.teile):
        lo, hi = aabb(b.teile[n])
        print('  {:28s} {:6.1f} x {:6.1f} x {:5.1f}   x {:6.1f}..{:6.1f}  y {:7.1f}..{:7.1f}  z {:6.1f}..{:5.1f}'.format(
            n, *[hi[k] - lo[k] for k in range(3)], lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]))

    fehler += ueberschneidungen(b)
    fehler += wirkung_pruefen(b)
    fehler += einbau_pruefen(b, werte, mod.STATIONEN)
    fehler += ueberhang_pruefen(b)

    print('\nDruckteile gegen den Bauraum des A1 ({:.0f} mm, erlaubt {:.0f}):'.format(
        mod.BAURAUM_MM, mod.BAURAUM_MM - 6))
    for name, stueck in mod.DRUCKTEILE:
        lo, hi = aabb(b.teile[name])
        d = sorted(hi[k] - lo[k] for k in range(3))
        zu_gross = d[2] > mod.BAURAUM_MM - 6
        fehler += zu_gross
        print('  {} x {:22s} {:6.1f} x {:6.1f} x {:5.1f}{}'.format(
            stueck, name, d[2], d[1], d[0], '  ZU GROSS' if zu_gross else ''))

    unbekannt = sorted({m for _, m in mod.MATERIAL_PRAEFIX} - set(mod.MATERIALIEN))
    fehler += len(unbekannt)
    print('\nMaterialien (MATERIAL_PRAEFIX):', ', '.join('{} {:.2f} g/cm³'.format(m, mod.MATERIALIEN[m][0])
                                                     for m in sorted({m for _, m in mod.MATERIAL_PRAEFIX})
                                                     if m in mod.MATERIALIEN))
    if unbekannt:
        print('  FEHLER nicht in MATERIALIEN:', ', '.join(unbekannt))

    print('\nBericht des Skripts:')
    for zeile in mod.hinweise_sammeln(b):
        echt = zeile.startswith('!') and not zeile.startswith(FESTE_HINWEISE)
        fehler += echt
        print('  {} {}'.format('FEHLER' if echt else '-', zeile))
    print('\n' + ('Alles passt.' if not fehler else '{} Fehler.'.format(fehler)))
    return 1 if fehler else 0


if __name__ == '__main__':
    sys.exit(main())
