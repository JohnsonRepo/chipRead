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
         python3 vergleich.py --kasten   (Kastenfalle: Antennen außen)
         python3 vergleich.py --boden    (Kastenfalle: Antenne im Boden am Napf)
         python3 vergleich.py --ring-seite   (Ring plus Rechteckantenne links daneben)
"""
import sys
import numpy as np
from feldmodell import (Antenne, rechteck, kreis, windungen_quadrat,
                        windungen_rechteck, windungen_kreis, schleifen_feld, B_TH, L_ZIEL)

LX, LY, LZ = 0.82, 0.37, 0.37   # Falle innen [m]
YC = LY / 2

E_H = np.array([1.0, 0, 0])                                            # Chip waagerecht längs
E_T = np.array([np.cos(np.radians(30)), 0, -np.sin(np.radians(30))])  # Kopf 30° gesenkt
E_Q = np.array([0, 1.0, 0])                                            # Chip quer (gewandert oder gedreht)
E_S = np.array([0, 0, 1.0])                                            # Chip senkrecht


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


# Eigene Kastenfalle (docs/07): innen 75 x 25 x 25 cm, Spanplatte und Polycarbonat, kein Metall (k = 0)
KX, KY, KZ = 0.75, 0.25, 0.25
KYC = KY / 2
K_FRESS = raster((0.53, 0.60), (KYC - 0.05, KYC + 0.05), (0.09, 0.16))       # Napfmitte 7 cm vor der Rückwand
K_LAUF_X = (0.05, 0.60)
K_LAUF = raster(K_LAUF_X, (KYC - 0.05, KYC + 0.05), (0.15, 0.21), (56, 7, 5))  # Katze duckt sich unter dem Dach
K_TIEF = raster(K_LAUF_X, (KYC - 0.05, KYC + 0.05), (0.10, 0.15), (56, 7, 5))  # Katze schleicht tief
# Chip 3-6 cm links der Körpermitte (linke Nackenseite, Richtung linke Schulter)
K_LAUF_L = raster(K_LAUF_X, (KYC + 0.03, KYC + 0.06), (0.15, 0.21), (56, 4, 5))
K_FRESS_L = raster((0.53, 0.60), (KYC + 0.03, KYC + 0.06), (0.09, 0.16), (9, 4, 7))

# Antennen außen: Polycarbonat 4 mm, Spanplatte 19 mm, 3 mm bis zur Spulenmitte
K_A, K_N = 0.10, windungen_quadrat(0.10)
K_Z_DACH = KZ + 0.004 + 0.003
K_Y_LINKS = KY + 0.004 + 0.003     # Katze läuft in +x, ihre linke Seite ist +y


def k_dach(xc):
    return Antenne(rechteck([xc, KYC, K_Z_DACH], [1, 0, 0], [0, 1, 0], K_A, K_A), K_N)


def k_seite(xc, y=K_Y_LINKS):
    return Antenne(rechteck([xc, y, 0.12], [1, 0, 0], [0, 0, 1], K_A, K_A), K_N)


def kasten_varianten():
    """Antennen außen an der Kastenfalle (docs/08)."""
    a, N, z_dach = K_A, K_N, K_Z_DACH
    dach, seite, y_links = k_dach, k_seite, K_Y_LINKS
    rb, rh = KY + 0.014, z_dach + 0.022   # Rahmenspule außen um Seitenwände, Dach und Boden
    rahmen = Antenne(rechteck([0.55, KYC, (z_dach - 0.022) / 2], [0, 1, 0], [0, 0, 1], rb, rh),
                     windungen_rechteck(rb, rh))
    varianten = [
        ("Dach, 1 Antenne x=50", [dach(0.50)]),
        ("Dach, 2 hintereinander x=38/52", [dach(0.38), dach(0.52)]),
        ("Dach x=50 + Seite links x=50", [dach(0.50), seite(0.50, y_links)]),
        ("Seiten beidseitig x=50", [seite(0.50, y_links), seite(0.50, -0.007)]),
        ("Rückwand", [Antenne(rechteck([KX + 0.022, KYC, 0.12], [0, 1, 0], [0, 0, 1], a, a), N)]),
        ("Boden, unter der Platte x=55", [Antenne(rechteck([0.55, KYC, -0.022], [1, 0, 0], [0, 1, 0], a, a), N)]),
        (f"Rahmenspule um Kasten x=55, N={windungen_rechteck(rb, rh):.0f}", [rahmen]),
        ("Ring innen d=20 cm (zum Vergleich)",
         [Antenne(kreis([0.605, KYC, 0.112], [0, 1, 0], [0, 0, 1], 0.20), windungen_kreis(0.20))]),
    ]
    dx = (K_LAUF_X[1] - K_LAUF_X[0]) / (K_LAUF[1][0] - 1)
    print("\n== Kastenfalle 75 x 25 x 25 cm, Antennen außen, kein Metall (k = 0) ==")
    print("Lauf: Nacken 15-21 cm hoch, Strecke = Weg mit Reserve >= 1 (Median, cm); "
          "tief: Nacken 10-15 cm hoch")
    print(f"{'Variante':38s} {'Fress Med':>9s} {'>=1':>5s} {'>=2':>5s} | {'Lauf >=1':>8s} {'>=2':>5s} "
          f"{'Strecke':>7s} | {'tief >=1':>8s}")
    for name, antennen in varianten:
        rf = np.max([np.maximum(reserve([x], K_FRESS[0], E_T), reserve([x], K_FRESS[0], E_H))
                     for x in antennen], axis=0)
        rl = np.max([reserve([x], K_LAUF[0], E_H) for x in antennen], axis=0).reshape(K_LAUF[1])
        rt = np.max([reserve([x], K_TIEF[0], E_H) for x in antennen], axis=0).reshape(K_TIEF[1])
        strecke = (rl >= 1).sum(axis=0) * dx * 100
        print(f"{name:38s} {np.median(rf):9.2f} {(rf >= 1).mean()*100:4.0f}% {(rf >= 2).mean()*100:4.0f}% | "
              f"{(rl.max(axis=0) >= 1).mean()*100:7.0f}% {(rl.max(axis=0) >= 2).mean()*100:4.0f}% "
              f"{np.median(strecke):6.0f}  | {(rt.max(axis=0) >= 1).mean()*100:7.0f}%")


def kasten_links():
    """Chip links an Nacken und Schulter, in drei Lagen: längs (Normalfall), quer
    und senkrecht (gewandert oder gedreht). Anteil der Laufbahnen bzw.
    Fresspositionen mit Reserve >= 1."""
    varianten = [("nur Dach x=50", [k_dach(0.50)]),
                 ("nur Seite links x=50", [k_seite(0.50)]),
                 ("Dach + Seite links (Plan)", [k_dach(0.50), k_seite(0.50)]),
                 ("2x Seite links x=38/52", [k_seite(0.38), k_seite(0.52)]),
                 ("2x Dach x=38/52", [k_dach(0.38), k_dach(0.52)])]
    lagen = (("längs", E_H), ("quer", E_Q), ("senkrecht", E_S))
    print("\n== Kastenfalle: Chip 3-6 cm links der Körpermitte, Anteil mit Reserve >= 1 ==")
    print("Fressen längs: Kopf gesenkt oder waagerecht, wie in der Haupttabelle")
    print(f"{'Variante':28s} " + " ".join(f"{'Lauf ' + n:>14s}" for n, _ in lagen) + " | "
          + " ".join(f"{'Fress ' + n:>15s}" for n, _ in lagen))
    for name, antennen in varianten:
        lauf, fress = [], []
        for n, e in lagen:
            rl = np.max([reserve([x], K_LAUF_L[0], e) for x in antennen], axis=0).reshape(K_LAUF_L[1])
            lauf.append((rl.max(axis=0) >= 1).mean() * 100)
            ef = [E_T, E_H] if n == "längs" else [e]
            rf = np.max([reserve([x], K_FRESS_L[0], r) for x in antennen for r in ef], axis=0)
            fress.append((rf >= 1).mean() * 100)
        print(f"{name:28s} " + " ".join(f"{v:13.0f}%" for v in lauf) + " | "
              + " ".join(f"{v:14.0f}%" for v in fress))


# Antenne im Boden am Napf (docs/08, Frage vom 12.11.2026). Spulenmitte unter der Bodenoberseite:
# von oben eingefräst unter einem dünnen Deckel 4 mm, von unten eingefräst (6 mm Restdicke) 10 mm
K_NAPF_X = KX - 0.07
K_Z_OBEN, K_Z_UNTEN = -0.004, -0.010


def k_boden(xc, z=K_Z_UNTEN):
    """Gekaufte Antenne 100 x 100 mm flach im Boden."""
    return Antenne(rechteck([xc, KYC, z], [1, 0, 0], [0, 1, 0], K_A, K_A), K_N)


def k_boden_ring(xc, d, z=K_Z_UNTEN, blech=None):
    """Selbst gewickelte Ringspule in einer Kreisnut im Boden. blech = Höhe einer
    Metallfläche unter der Falle (Spiegelstrom, k = 1), None = kein Metall."""
    spiegel, k = ((2, blech), 1.0) if blech is not None else (None, 0.0)
    return Antenne(kreis([xc, KYC, z], [1, 0, 0], [0, 1, 0], d), windungen_kreis(d), spiegel, k)


def kasten_boden():
    """Antenne im Boden am Napf, verglichen mit Dach und Dach + Seite."""
    napf = K_NAPF_X
    ring = lambda z=K_Z_UNTEN: k_boden_ring(napf - 0.04, 0.20, z)
    varianten = [
        ("Dach x=50 (zum Vergleich)", [k_dach(0.50)]),
        ("Dach + Seite links (Plan)", [k_dach(0.50), k_seite(0.50)]),
        ("100x100 unter Napfmitte, von oben", [k_boden(napf, K_Z_OBEN)]),
        ("100x100 unter Napfmitte, von unten", [k_boden(napf)]),
        ("100x100 5 cm vor Napfmitte, von oben", [k_boden(napf - 0.05, K_Z_OBEN)]),
        ("100x100 5 cm vor Napfmitte, von unten", [k_boden(napf - 0.05)]),
        (f"Ring d=16, N={windungen_kreis(0.16):.0f}, 4 cm vor Napfmitte", [k_boden_ring(napf - 0.04, 0.16)]),
        (f"Ring d=20, N={windungen_kreis(0.20):.0f}, von oben", [ring(K_Z_OBEN)]),
        (f"Ring d=20, N={windungen_kreis(0.20):.0f}, von unten", [ring()]),
        ("Dach + 100x100 im Boden (5 cm vor)", [k_dach(0.50), k_boden(napf - 0.05)]),
        ("Dach + Ring d=20 im Boden", [k_dach(0.50), ring()]),
        ("Dach + Ring d=16 im Boden (CAD ab Rev. 20)", [k_dach(0.50), k_boden_ring(napf - 0.04, 0.16)]),
    ]
    print(f"\n== Kastenfalle: Antenne im Boden am Napf (Napfmitte x = {napf*100:.0f} cm) ==")
    print("links = Chip 3-6 cm links der Mitte, längs, Anteil der Fresspositionen mit Reserve >= 1")
    kopf = (f"{'Variante':38s} {'Fress Med':>9s} {'Min':>5s} {'>=1':>5s} {'>=2':>5s} | "
            f"{'Lauf >=1':>8s} {'tief >=1':>8s} | {'links':>5s}")
    print(kopf)

    def zeile(name, antennen):
        fress = lambda P: np.max([reserve([x], P, e) for x in antennen for e in (E_T, E_H)], axis=0)
        lauf = lambda zone: np.max([reserve([x], zone[0], E_H) for x in antennen], axis=0).reshape(zone[1])
        rf, rl, rt, rfl = fress(K_FRESS[0]), lauf(K_LAUF), lauf(K_TIEF), fress(K_FRESS_L[0])
        print(f"{name:38s} {np.median(rf):9.2f} {rf.min():5.2f} {(rf >= 1).mean()*100:4.0f}% "
              f"{(rf >= 2).mean()*100:4.0f}% | {(rl.max(axis=0) >= 1).mean()*100:7.0f}% "
              f"{(rt.max(axis=0) >= 1).mean()*100:7.0f}% | {(rfl >= 1).mean()*100:4.0f}%")

    for name, antennen in varianten:
        zeile(name, antennen)

    print("\n== Ring d=20 im Boden (von unten): Metallfläche unter der Falle, ungünstigster Fall k = 1 ==")
    print(kopf)
    unterseite = -0.019
    for name, tiefer in (("kein Metall", None), ("Blech direkt unter dem Boden", 0.0),
                         ("Blech 2 cm unter dem Boden", 0.02), ("Blech 5 cm unter dem Boden", 0.05),
                         ("Blech 10 cm unter dem Boden", 0.10)):
        blech = None if tiefer is None else unterseite - tiefer
        zeile(name, [k_boden_ring(napf - 0.04, 0.20, blech=blech)])

    print("\n== Neigung des Chips beim Fressen (Kopf gesenkt): Median / Anteil mit Reserve >= 1 ==")
    for name, antennen in (("Dach x=50", [k_dach(0.50)]), ("100x100 5 cm vor Napfmitte", [k_boden(napf - 0.05)]),
                           ("Ring d=20 im Boden", [ring()])):
        teile = []
        for grad in (0, 30, 60):
            e = np.array([np.cos(np.radians(grad)), 0, -np.sin(np.radians(grad))])
            r = np.max([reserve([x], K_FRESS[0], e) for x in antennen], axis=0)
            teile.append(f"{grad:2d}°: {np.median(r):4.2f} / {(r >= 1).mean()*100:3.0f}%")
        print(f"{name:28s} " + " | ".join(teile))


def koppelfaktor(sender, empfaenger, n=41):
    """Koppelfaktor k = M / L zweier auf 580 µH abgestimmter Antennen, ohne Gitter.
    Fluss der Senderschleife durch die Fläche der (rechteckigen) Empfängerschleife."""
    p0, p1, _, p3 = empfaenger.punkte
    u, v = p1 - p0, p3 - p0
    s = (np.arange(n) + 0.5) / n
    S, T = np.meshgrid(s, s, indexing="ij")
    P = (p0 + S[..., None] * u + T[..., None] * v).reshape(-1, 3)
    fluss = (schleifen_feld(P, sender.punkte) @ np.cross(u, v)).mean()   # u x v trägt die Fläche
    return abs(fluss) * sender.N * empfaenger.N / L_ZIEL


def ring_seite():
    """Ring um den Napf, dazu eine 97x97-Antenne links neben dem Napf, abwechselnd betrieben.
    Ausgabe: Anteil der Nackenpositionen mit Reserve >= 1 (in Klammern >= 2).
    Spalten: Ring allein, Seitenantenne allein, beide (Seitenantenne mittig auf der
    Ringebene), beide (Seitenantenne 8 cm vor der Ringebene)."""
    d, a = 0.20, 0.097
    N, N97 = windungen_kreis(d), windungen_quadrat(a)

    def verein(k):
        ring = Antenne(kreis([0.68, YC, d/2 + 0.02], [0, 1, 0], [0, 0, 1], d), N, (0, LX), k)
        return ring, lambda dx: Antenne(rechteck([0.68 + dx, LY - 0.05, 0.12], [1, 0, 0], [0, 0, 1], a, a),
                                        N97, (1, LY), k)

    kasten = (Antenne(kreis([0.605, KYC, 0.112], [0, 1, 0], [0, 0, 1], d), N),
              lambda dx: k_seite(0.605 + dx))
    # Titel, x der Ringebene, Fallenmitte y, y der Seitenantenne, Breite innen, (Ring, Seite(dx))
    faelle = [("Vereinsfalle, Seitenantenne innen 5 cm vor dem Gitter, k=1.0", 0.68, YC, LY - 0.05, LY, verein(1.0)),
              ("Vereinsfalle, Seitenantenne innen 5 cm vor dem Gitter, k=0.5", 0.68, YC, LY - 0.05, LY, verein(0.5)),
              ("Kastenfalle, Seitenantenne außen links (Ring innen nur zum Vergleich)",
               0.605, KYC, K_Y_LINKS, KY, kasten)]

    def anteil(antennen, P, lagen, schwelle):
        """Je Lage zählt die beste Antenne und die günstigste Richtung, dann Mittel über die Lagen."""
        return np.mean([(np.max([reserve([x], P, e) for x in antennen for e in lage], axis=0) >= schwelle).mean()
                        for lage in lagen]) * 100

    laengs, quer, senkrecht = [[E_H, E_T]], [[E_Q]], [[E_S]]
    for titel, xr, yc, y_ant, breite, (ring, seite) in faelle:
        im_ring, davor = (xr - 0.06, xr + 0.02), (xr - 0.20, xr - 0.10)
        links = (yc + 0.03, yc + 0.06)                      # Chip links der Körpermitte
        y_max = min(yc + breite/2 - 0.04, y_ant - 0.03)     # der Nacken kommt nicht bis an die Antenne
        zonen = [
            ("Kopf im Ring, Chip mittig, längs", raster(im_ring, (yc - 0.04, yc + 0.04), (0.07, 0.14)), laengs),
            ("Kopf im Ring, Chip links, längs", raster(im_ring, links, (0.07, 0.14), (9, 4, 7)), laengs),
            ("Kopf im Ring, Chip links, quer", raster(im_ring, links, (0.07, 0.14), (9, 4, 7)), quer),
            ("Kopf im Ring, Chip links, senkrecht", raster(im_ring, links, (0.07, 0.14), (9, 4, 7)), senkrecht),
            ("10-20 cm vor dem Ring, längs", raster(davor, (yc - 0.05, yc + 0.05), (0.10, 0.20), (11, 7, 7)), laengs),
            ("10-20 cm vor dem Ring, quer", raster(davor, (yc - 0.05, yc + 0.05), (0.10, 0.20), (11, 7, 7)), quer),
            ("30 cm um den Ring, Lage beliebig", raster((xr - 0.22, xr + 0.08), (yc - breite/2 + 0.04, y_max),
                                                        (0.08, 0.20), (16, 9, 7)), [[E_H], [E_Q], [E_S]]),
        ]
        saetze = ([ring], [seite(0.0)], [ring, seite(0.0)], [ring, seite(-0.08)])
        print(f"\n== {titel} ==")
        print(f"{'Nacken, Chiplage':36s} {'nur Ring':>12s} {'nur Seite':>12s} {'Ring+Seite':>12s} {'Seite 8 vor':>12s}")
        for name, (P, _), lagen in zonen:
            print(f"{name:36s} " + " ".join(
                f"{anteil(x, P, lagen, 1):4.0f}% ({anteil(x, P, lagen, 2):3.0f}%)" for x in saetze))

    print("\n== Koppelfaktor Ring - Seitenantenne (ohne Gitter), Seitenantenne x cm vor der Ringebene ==")
    for name, (ring, seite) in (("Vereinsfalle", verein(0.0)), ("Kastenfalle", kasten)):
        print(f"{name:14s} " + " | ".join(f"{abs(dx)*100:.0f} cm: {koppelfaktor(ring, seite(dx))*100:.1f} %"
                                          for dx in (0.0, -0.03, -0.05, -0.08, -0.12)))


if __name__ == "__main__":
    if "--decke" in sys.argv:
        decke_abstand()
    elif "--ring" in sys.argv:
        ring_varianten()
    elif "--kasten" in sys.argv:
        kasten_varianten()
        kasten_links()
    elif "--boden" in sys.argv:
        kasten_boden()
    elif "--ring-seite" in sys.argv:
        ring_seite()
    else:
        for s in (0.03, 0.05):
            for k in (1.0, 0.5):
                tabelle(varianten(s, k), f"Abstand zum Gitter {s*100:.0f} cm, Gitterwirkung k={k}")
