"""Vergleich der Antennenpositionen in der Falle (82 x 37 x 37 cm).

Ausgabe je Variante:
  Fress Med / Min  Feldreserve (Median / Minimum) in der Nackenzone beim Fressen
  >=1 / >=2        Anteil der Nackenpositionen mit Reserve >= 1 bzw. >= 2
  Lauf >=1 / >=2   Anteil der Laufbahnen (Katze läuft längs durch), auf denen
                   irgendwo Reserve >= 1 bzw. >= 2 erreicht wird

Feldreserve 1 = Lesegrenze des großen 2x12-mm-Chips laut Händlerangabe.
Ziel ist >= 2, weil kleine Chips (1,4 x 8 mm) weniger weit reichen und die
Händlerangabe optimistisch ist.

Aufruf:  python3 vergleich.py            (Standardtabellen)
         python3 vergleich.py --decke    (Decke: Abstand zum Gitter variieren)
         python3 vergleich.py --ring     (Ring: Größe und Kopfposition variieren)
"""
import sys
import numpy as np
from feldmodell import (Antenne, rechteck, kreis, windungen_quadrat,
                        windungen_rechteck, windungen_kreis, B_TH)

LX, LY, LZ = 0.82, 0.37, 0.37   # Falle innen [m]
YC = LY / 2

E_H = np.array([1.0, 0, 0])                                            # Chip waagerecht längs
E_T = np.array([np.cos(np.radians(30)), 0, -np.sin(np.radians(30))])  # Kopf 30° gesenkt


def raster(xr, yr, zr, n=(9, 7, 7)):
    xs, ys, zs = (np.linspace(*r, k) for r, k in zip((xr, yr, zr), n))
    X, Y, Z = np.meshgrid(xs, ys, zs, indexing="ij")
    return np.stack([X, Y, Z], -1).reshape(-1, 3), (len(xs), len(ys), len(zs))


def reserve(antennen, P, e):
    B = sum(a.feld(P) for a in antennen)
    return np.abs(B @ e) / B_TH


# Annahmen adulte Katze, Napf hinten (Mitte ca. 7 cm vor der Rückwand)
FRESS = raster((0.60, 0.67), (YC - 0.05, YC + 0.05), (0.09, 0.16))               # Nacken beim Fressen
LAUF = raster((0.05, 0.64), (YC - 0.07, YC + 0.07), (0.17, 0.24), (60, 9, 6))   # Nacken beim Laufen


def kennzahlen(name, rf, rg):
    lauf = rg.max(axis=0)   # bestes Feld entlang der Laufrichtung
    return dict(name=name, fress_median=np.median(rf), fress_min=rf.min(),
                fress_q1=(rf >= 1).mean(), fress_q2=(rf >= 2).mean(),
                lauf_q1=(lauf >= 1).mean(), lauf_q2=(lauf >= 2).mean())


def bewerten(name, antennen, fresszone=None):
    """Mehrere Antennen werden abwechselnd betrieben -> pro Punkt die beste."""
    P, _ = fresszone if fresszone is not None else FRESS
    rf = np.max([np.maximum(reserve([a], P, E_T), reserve([a], P, E_H)) for a in antennen], axis=0)
    Pl, form = LAUF
    rg = np.max([reserve([a], Pl, E_H) for a in antennen], axis=0).reshape(form)
    return kennzahlen(name, rf, rg)


def varianten(s=0.05, k=1.0):
    """s = Abstand Antenne-Gitter [m], k = Gitterwirkung (1 = ungünstigster Fall)."""
    N97 = windungen_quadrat(0.097)
    out = []
    for xc in (0.63, 0.70):
        a = Antenne(rechteck([xc, YC, LZ - s], [1, 0, 0], [0, 1, 0], 0.097, 0.097), N97, (2, LZ), k)
        out.append(bewerten(f"Decke 97x97, Mitte x={xc*100:.0f} cm", [a]))
    a = Antenne(rechteck([0.62, YC, LZ - s], [1, 0, 0], [0, 1, 0], 0.30, 0.30),
                windungen_rechteck(0.30, 0.30), (2, LZ), k)
    out.append(bewerten("Decke 30x30 selbst gewickelt", [a]))
    for zc in (0.10, 0.14):
        a = Antenne(rechteck([LX - s, YC, zc], [0, 1, 0], [0, 0, 1], 0.097, 0.097), N97, (0, LX), k)
        out.append(bewerten(f"Rückwand 97x97, Mitte z={zc*100:.0f} cm", [a]))
    a = Antenne(rechteck([LX - s, YC, 0.14], [0, 1, 0], [0, 0, 1], 0.30, 0.25),
                windungen_rechteck(0.30, 0.25), (0, LX), k)
    out.append(bewerten("Rückwand 30x25 selbst gewickelt", [a]))
    out.append(ring_napf(k))
    links = Antenne(rechteck([0.63, s, 0.15], [1, 0, 0], [0, 0, 1], 0.097, 0.097), N97, (1, 0.0), k)
    rechts = Antenne(rechteck([0.63, LY - s, 0.15], [1, 0, 0], [0, 0, 1], 0.097, 0.097), N97, (1, LY), k)
    out.append(bewerten("Seitenwand einseitig 97x97", [links]))
    out.append(bewerten("Seitenwand beidseitig 97x97", [links, rechts]))
    return out


def tabelle(zeilen, titel):
    print(f"\n== {titel} ==")
    print(f"{'Variante':38s} {'Fress Med':>9s} {'Min':>6s} {'>=1':>5s} {'>=2':>5s} | {'Lauf >=1':>8s} {'>=2':>5s}")
    for r in zeilen:
        print(f"{r['name']:38s} {r['fress_median']:9.2f} {r['fress_min']:6.2f} "
              f"{r['fress_q1']*100:4.0f}% {r['fress_q2']*100:4.0f}% | "
              f"{r['lauf_q1']*100:7.0f}% {r['lauf_q2']*100:4.0f}%")


def decke_abstand():
    print("\n== Decke: Feldreserve beim Fressen (Median) / Laufbahnen mit Reserve >= 1 ==")
    for s in (0.03, 0.05, 0.08, 0.10):
        teile = []
        for k in (0.0, 0.5, 1.0):
            for name, a, b, N in (("97x97", 0.097, 0.097, windungen_quadrat(0.097)),
                                  ("30x30", 0.30, 0.30, windungen_rechteck(0.30, 0.30))):
                ant = Antenne(rechteck([0.62, YC, LZ - s], [1, 0, 0], [0, 1, 0], a, b), N, (2, LZ), k)
                r = bewerten("", [ant])
                teile.append(f"{name} k={k}: {r['fress_median']:.2f}/{r['lauf_q1']*100:3.0f}%")
        print(f"Abstand {s*100:4.0f} cm | " + " | ".join(teile))


def ring_napf(k=1.0):
    """Ring d=16 cm um den Napf, Nacken beim Fressen in der Ringzone."""
    ring = Antenne(kreis([0.68, YC, 0.10], [0, 1, 0], [0, 0, 1], 0.16),
                   windungen_kreis(0.16), (0, LX), k)
    ringzone = raster((0.62, 0.70), (YC - 0.04, YC + 0.04), (0.07, 0.14))
    return bewerten("Ring d=16 cm um Napf", [ring], ringzone)


def ring_vor(d, vor, k=1.0):
    """Minimale Feldreserve, wenn der Chip vor [m] vor der Ringebene liegt (Ring-Ø d)."""
    ring = Antenne(kreis([0.68, YC, d/2 + 0.02], [0, 1, 0], [0, 0, 1], d), windungen_kreis(d), (0, LX), k)
    P, _ = raster((0.68 - vor - 0.02, 0.68 - vor + 0.02),
                  (YC - d/2*0.6, YC + d/2*0.6), (0.02 + d*0.2, 0.02 + d*0.8), (3, 5, 5))
    return np.maximum(reserve([ring], P, E_T), reserve([ring], P, E_H)).min()


def ring_varianten(k=1.0):
    print("\n== Ring: minimale Feldreserve, wenn der Chip x cm vor der Ringebene liegt ==")
    for d in (0.16, 0.20, 0.24):
        teile = [f"{vor*100:.0f} cm: {ring_vor(d, vor, k):.1f}" for vor in (0.0, 0.05, 0.10, 0.15)]
        print(f"Ring d={d*100:.0f} cm, N={windungen_kreis(d):.0f}: " + " | ".join(teile))


if __name__ == "__main__":
    if "--decke" in sys.argv:
        decke_abstand()
    elif "--ring" in sys.argv:
        ring_varianten()
    else:
        for s in (0.03, 0.05):
            for k in (1.0, 0.5):
                tabelle(varianten(s, k), f"Abstand zum Gitter {s*100:.0f} cm, Gitterwirkung k={k}")
