"""STL der Abdeckstreifen für die Seitenschenkel des Wickelrahmens (Rev. 34), ohne Fusion.

Baut das Modell wie pruefen.py mit dem Aufzeichner nach (Kastenfalle.py bleibt die
einzige Quelle der Maße) und schreibt je Streifen eine binäre STL in mm, schon in
Drucklage: Außenseite auf dem Bett (z = 0), Rippe oben, Länge entlang x, Ecke im
Nullpunkt. Ergebnis in stl/:

  Wickelrahmen_Abdeckung_links.stl    über die ganze Länge des linken Schenkels
  Wickelrahmen_Abdeckung_rechts.stl   kürzer, endet unter den Spulenenden

Aufruf:  python3 abdeckstreifen_stl.py      (nur Python 3, keine Pakete)
Nach jeder Änderung an sr_abd_*, sr_x*, sr_kx* oder den Höhen neu erzeugen.

Die Streifen bestehen im Modell nur aus Quadern. Das Netz entsteht auf dem Raster
aller Quaderkanten: Jede Rasterzelle ist voll oder leer, zwischen voll und leer liegt
eine Fläche. So ist das Netz dicht (jede Kante gehört zu genau zwei Dreiecken,
gegenläufig), das prüft das Skript vor dem Schreiben, dazu Volumen und Maße.
"""
import os
import struct
import sys

import pruefen

HIER = os.path.dirname(os.path.abspath(__file__))
AUSGABE = os.path.join(HIER, 'stl')
PRAEFIX = 'Wickelrahmen_Abdeckung_'


def quader_des_teils(teil):
    """Alle Quader des Teils als ((x0, x1), (y0, y1), (z0, z1)). Nur NEU/DAZU erlaubt."""
    boxen = []
    for op, form, name in teil.ops:
        if form[0] != 'box' or op not in ('NEU', 'DAZU'):
            sys.exit('{}: {} ({} {}) lässt sich hier nicht exportieren, nur Quader ohne Schnitte'
                     .format(teil.name, name, op, form[0]))
        boxen.append(tuple(tuple(form[i]) for i in (1, 2, 3)))
    return boxen


def drucklage(boxen):
    """Dreht die Quader in Drucklage (echte Drehung, keine Spiegelung): Länge (Modell z)
    entlang x, Außenseite des Streifens (von der Spulenmitte weg) auf z = 0."""
    lo_y = min(b[1][0] for b in boxen)
    links = lo_y > 0                    # linker Schenkel liegt bei +y, außen = großes y
    # Zeilen: neue Achse aus (x, y, z) des Modells; Determinante +1
    R = ((0, 0, 1), (-1, 0, 0), (0, -1, 0)) if links else ((0, 0, 1), (1, 0, 0), (0, 1, 0))
    neu = []
    for b in boxen:
        ecken = [(x, y, z) for x in b[0] for y in b[1] for z in b[2]]
        gedreht = [tuple(sum(R[i][j] * p[j] for j in range(3)) for i in range(3)) for p in ecken]
        neu.append(tuple((min(p[i] for p in gedreht), max(p[i] for p in gedreht)) for i in range(3)))
    nullpunkt = [min(b[i][0] for b in neu) for i in range(3)]
    return [tuple((b[i][0] - nullpunkt[i], b[i][1] - nullpunkt[i]) for i in range(3)) for b in neu]


def netz(boxen):
    """Dreiecke (je drei Punkte, gegen den Uhrzeigersinn von außen) der Vereinigung der Quader."""
    gitter = [sorted({round(v, 6) for b in boxen for v in b[i]}) for i in range(3)]
    n = [len(g) - 1 for g in gitter]

    def voll(i, j, k):
        if not (0 <= i < n[0] and 0 <= j < n[1] and 0 <= k < n[2]):
            return False
        m = [(gitter[0][i] + gitter[0][i + 1]) / 2, (gitter[1][j] + gitter[1][j + 1]) / 2,
             (gitter[2][k] + gitter[2][k + 1]) / 2]
        return any(all(b[a][0] < m[a] < b[a][1] for a in range(3)) for b in boxen)

    dreiecke = []
    for i in range(n[0]):
        for j in range(n[1]):
            for k in range(n[2]):
                if not voll(i, j, k):
                    continue
                idx = (i, j, k)
                for achse in range(3):
                    for richtung in (-1, 1):
                        nb = list(idx)
                        nb[achse] += richtung
                        if voll(*nb):
                            continue
                        # Fläche senkrecht zu achse: (u, v, achse) rechtshändig gibt die
                        # Normale +achse, getauscht -achse (nach außen zur leeren Zelle)
                        u, v = (achse + 1) % 3, (achse + 2) % 3
                        if richtung < 0:
                            u, v = v, u
                        lage = gitter[achse][idx[achse] + (1 if richtung > 0 else 0)]

                        def punkt(du, dv):
                            p = [0.0, 0.0, 0.0]
                            p[achse] = lage
                            p[u] = gitter[u][idx[u] + du]
                            p[v] = gitter[v][idx[v] + dv]
                            return tuple(p)
                        a, b, c, d = punkt(0, 0), punkt(1, 0), punkt(1, 1), punkt(0, 1)
                        dreiecke += [(a, b, c), (a, c, d)]
    return dreiecke


def normale(t):
    a, b, c = t
    u = [b[i] - a[i] for i in range(3)]
    v = [c[i] - a[i] for i in range(3)]
    n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
    laenge = sum(x * x for x in n) ** 0.5
    return tuple(x / laenge for x in n)


def pruefen_netz(name, dreiecke, boxen):
    """Dicht, nach außen gerichtet, Volumen gleich der Summe der Quader (sie überlappen nicht)."""
    kanten = {}
    for t in dreiecke:
        for i in range(3):
            k = (t[i], t[(i + 1) % 3])
            kanten[k] = kanten.get(k, 0) + 1
    offen = [k for k, z in kanten.items() if z != 1 or kanten.get((k[1], k[0])) != 1]
    vol = sum((a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0])
               + a[2] * (b[0] * c[1] - b[1] * c[0])) for a, b, c in dreiecke) / 6
    soll = sum((b[0][1] - b[0][0]) * (b[1][1] - b[1][0]) * (b[2][1] - b[2][0]) for b in boxen)
    if offen or abs(vol - soll) > 1e-6 * soll:
        sys.exit('{}: Netz fehlerhaft ({} offene Kanten, Volumen {:.3f} statt {:.3f} mm³)'
                 .format(name, len(offen), vol, soll))
    return vol


def schreiben(pfad, name, dreiecke, revision):
    kopf = 'Kastenfalle Rev. {} {} (mm)'.format(revision, name).encode('ascii')[:80].ljust(80, b' ')
    with open(pfad, 'wb') as f:
        f.write(kopf)
        f.write(struct.pack('<I', len(dreiecke)))
        for t in dreiecke:
            f.write(struct.pack('<3f', *normale(t)))
            for p in t:
                f.write(struct.pack('<3f', *p))
            f.write(b'\0\0')


def main():
    kf = pruefen.laden()
    ev, werte = pruefen.auswerter(kf)
    b = pruefen.modell(kf, ev)
    soll_masse = {e[0]: e[1:] for e in kf.napfspule_masse(b)}
    teile = sorted(n for n in b.teile if n.startswith(PRAEFIX))
    if len(teile) != 2:
        sys.exit('erwartet 2 Abdeckstreifen, gefunden: {}'.format(teile))
    os.makedirs(AUSGABE, exist_ok=True)
    print('Kastenfalle Rev. {}: Abdeckstreifen als STL (Drucklage: Außenseite auf dem Bett, Rippe oben)'
          .format(kf.REVISION))
    for name in teile:
        boxen = drucklage(quader_des_teils(b.teile[name]))
        dreiecke = netz(boxen)
        vol = pruefen_netz(name, dreiecke, boxen)
        mass = tuple(max(bx[i][1] for bx in boxen) for i in range(3))
        soll = soll_masse.get(name)
        if soll is None or any(abs(a - s) > 1e-6 for a, s in zip(sorted(mass, reverse=True), soll)):
            sys.exit('{}: Maße {} passen nicht zu napfspule_masse {}'.format(name, mass, soll))
        if mass[0] > kf.BAURAUM_MM - 6:
            sys.exit('{}: {:.1f} mm zu lang für den Bauraum'.format(name, mass[0]))
        pfad = os.path.join(AUSGABE, name + '.stl')
        schreiben(pfad, name, dreiecke, kf.REVISION)
        print('  {:34s} {:6.1f} x {:.1f} x {:.1f} mm, {:4d} Dreiecke, {:6.0f} mm³ (PETG ca. {:.1f} g)  -> {}'
              .format(name, mass[0], mass[1], mass[2], len(dreiecke), vol, vol * 1.27e-3,
                      os.path.relpath(pfad, HIER)))
    print('Netze dicht, Volumen und Maße wie im Modell.')


if __name__ == '__main__':
    main()
