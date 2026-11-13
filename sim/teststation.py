"""Teststation: Antenne flach in eine Spanplatte gefräst, die Katze frisst von der Platte.

Zwei Platten ohne Falle (cad/ChipLeser_Fraestest, docs/11):
  R  gekaufte Antenne 100 x 100 mm in einer Tasche (im Modell die Originalantenne
     97 x 97 mm aus feldmodell.py, auf sie ist die Lesegrenze kalibriert)
  K  selbst gewickelte Ringspule, Nutmitte Ø 160 mm, in einer Kreisnut
Beide von unten eingefräst, über der Antenne bleiben 6 mm Spanplatte stehen
wie bei der Bodenspule der Kastenfalle.

Koordinaten in Metern: Antennenmitte im Ursprung, x = Laufrichtung der Katze
(sie kommt aus -x, der Napf steht bei x >= 0), y quer (+y = links der Katze),
z = Höhe über der Plattenoberseite.

Ausgabe:
  Lesekarte    Höhe über der Platte, in der ein Chip beim Absenken von oben
               zuerst gelesen wird, je Chiplage. Das ist der Vergleichswert
               für die Messung mit dem Test-Transponder (docs/11).
  Napf         Feldreserve im Nacken beim Fressen, je Napfposition (Napfmitte
               hinter der Antennenmitte). Zonen wie in vergleich.py.
  Nackenhöhe   Anteil der Nackenpositionen mit Reserve >= 1, je Höhe.
  Untergrund   Metall unter der Platte (Spiegelstrom, ungünstigster Fall).
  Kastenfalle  die Zeilen aus vergleich.py --boden mit derselben Kalibrierung.
  Bedeutung    ohne Messwert: was eine an Platte R gemessene Lesehöhe für das
               Fressen an beiden Platten und in der Kastenfalle heißt.

Kalibrierung wie in feldmodell.py (WL-134-Händlerangabe, ungeprüft). Mit einem
Messwert gilt stattdessen die Messung:
  --reichweite <cm>  Freifeld-Reichweite der Originalantenne (Prüfstand, Testbox)
  --hoehe <cm>       an Platte R gemessen: Chip senkrecht über der Antennenmitte,
                     Höhe der Chipmitte über der Platte bei der ersten Lesung

Aufruf:  python3 teststation.py
         python3 teststation.py --hoehe 9.5          (Messwert von Platte R)
         python3 teststation.py --reichweite 12      (Messwert vom Prüfstand)
         python3 teststation.py --ring 200           (anderer Ring-Ø in mm)
         python3 teststation.py --blech 1            (Metall 1 cm unter der Platte)
"""
import argparse
import numpy as np
from feldmodell import Antenne, kreis, windungen_kreis, B_TH
from kalibrierung import originalantenne, feld
from vergleich import (reserve, E_T, E_H, E_Q, E_S, K_FRESS, K_FRESS_L, K_LAUF, K_NAPF_X,
                       k_dach, k_boden_ring)

SPAN_D = 0.019        # Spanplatte
REST = 0.006          # Restdicke über Tasche und Kreisnut
Z_R = -(REST + 0.0015)    # Mitte der gekauften Antenne (3 mm dick, liegt am Taschengrund)
Z_K = -(REST + 0.0020)    # Mitte des Wickelbündels im Spulenträger (Flansch 0,8 mm + halbes Bündel 1,2 mm)
RING_D = 0.160            # Nutmitte der Kreisnut

NAPF = (0.0, 0.05, 0.10)  # Napfmitte hinter der Antennenmitte: Marken 0, 5, 10 auf der Platte
ZS = np.linspace(0.002, 0.45, 2241)      # Suchraster für die Höhe [m], 0,2 mm

# Chiplagen für die Lesekarte: Name, Richtung. "geneigt" zeigt zum Napf hin nach unten,
# wie der Chip im Nacken einer Katze mit gesenktem Kopf.
E_60 = np.array([np.cos(np.radians(60)), 0, -np.sin(np.radians(60))])
LAGEN = (("senkrecht", E_S), ("längs waagerecht", E_H), ("längs 30° geneigt", E_T),
         ("längs 60° geneigt", E_60), ("quer waagerecht", E_Q))


def antenne_r(a, b, blech=None):
    """Gekaufte Antenne flach in der Tasche. blech = Tiefe einer Metallfläche unter der Platte [m]."""
    ant = originalantenne(a, b)
    spiegel, k = ((2, -SPAN_D - blech), 1.0) if blech is not None else (None, 0.0)
    punkte = ant.punkte[:, [1, 2, 0]] + np.array([0, 0, Z_R])     # aus der Testbox-Lage (Ebene x = 0) flach legen
    return Antenne(punkte, ant.N, spiegel, k)


def antenne_k(d, blech=None):
    """Ringspule in der Kreisnut, auf dieselbe Induktivität gewickelt wie die Originalantenne."""
    spiegel, k = ((2, -SPAN_D - blech), 1.0) if blech is not None else (None, 0.0)
    return Antenne(kreis([0, 0, Z_K], [1, 0, 0], [0, 1, 0], d, n=144), windungen_kreis(d), spiegel, k)


def lesehoehe(ant, x, y, e, f=1.0):
    """Größte Höhe über der Platte mit Reserve >= 1 am Punkt (x, y), 0 = nirgends."""
    P = np.stack([np.full_like(ZS, x), np.full_like(ZS, y), ZS], -1)
    ok = f * reserve([ant], P, e) >= 1
    return ZS[ok].max() if ok.any() else 0.0


def raster(xr, yr, zr, n=(9, 7, 7)):
    xs, ys, zs = (np.linspace(*r, k) for r, k in zip((xr, yr, zr), n))
    X, Y, Z = np.meshgrid(xs, ys, zs, indexing="ij")
    return np.stack([X, Y, Z], -1).reshape(-1, 3)


def fresszone(napf, links=False):
    """Nacken beim Fressen wie in vergleich.py: 8-15 cm vor der Napfmitte, 9-16 cm hoch."""
    if links:      # Chip 3-6 cm links der Körpermitte
        return raster((napf - 0.15, napf - 0.08), (0.03, 0.06), (0.09, 0.16), (9, 4, 7))
    return raster((napf - 0.15, napf - 0.08), (-0.05, 0.05), (0.09, 0.16))


def fressen(ant, P, f=1.0):
    """Reserve im Nacken: Kopf gesenkt oder waagerecht, die günstigere Lage zählt."""
    return f * np.maximum(reserve([ant], P, E_T), reserve([ant], P, E_H))


def selbsttest(a, b):
    r, k = antenne_r(a, b), antenne_k(RING_D)
    # 1) Einfräsen ändert das Feld nicht: Chip senkrecht über der Mitte von R liest so hoch,
    #    wie die Freifeld-Reichweite der Originalantenne reicht, minus die Einbautiefe.
    if (a, b) == (0.097, 0.097):
        assert abs(lesehoehe(r, 0, 0, E_S) - (0.18 + Z_R)) < 3e-4, lesehoehe(r, 0, 0, E_S)
    # 2) Genau über der Mitte steht das Feld senkrecht: Ein waagerechter Chip wird nicht gelesen.
    for ant in (r, k):
        assert lesehoehe(ant, 0, 0, E_H) == 0 and lesehoehe(ant, 0, 0, E_Q) == 0
    # 3) Vor und hinter der Mitte liest der waagerechte Chip gleich hoch (Symmetrie).
    assert abs(lesehoehe(k, -0.08, 0, E_H) - lesehoehe(k, 0.08, 0, E_H)) < 1e-9
    # 4) Ideal leitendes Blech: Normalkomponente an der Blechebene = 0
    g = antenne_k(RING_D, blech=0.02)
    P = np.array([[x, 0.01, -SPAN_D - 0.02] for x in (0.0, 0.05, 0.12)])
    assert np.allclose(g.feld(P)[:, 2], 0, atol=1e-12)
    return True


def messpunkte(halb):
    """Messpunkte P1 bis P5 der Lesekarte auf der Mittellinie, wie im Fräsplan
    (cad/ChipLeser_Fraestest/fraesplan.py). halb = halbe Antennengröße [m]."""
    return (("P1 Mitte", 0.0), ("P2 halb zum Rand", -halb / 2), ("P3 vorderer Rand", -halb),
            ("P4 3 cm davor", -halb - 0.03), ("P5 6 cm davor", -halb - 0.06))


def lesekarte(name, ant, halb, f):
    punkte = messpunkte(halb)
    print(f"\n== Lesekarte {name}: erste Lesung beim Absenken, Höhe der Chipmitte über der Platte in cm ==")
    print(f"{'Messpunkt (x in cm)':30s}" + "".join(f"{n:>19s}" for n, _ in LAGEN))
    for pn, x in punkte:
        print(f"{pn + f' ({x*100:+.1f})':30s}"
              + "".join(f"{lesehoehe(ant, x, 0.0, e, f)*100:19.1f}" for _, e in LAGEN))
    y = 0.04
    print(f"{f'P6 Mitte, {y*100:.0f} cm links':30s}"
          + "".join(f"{lesehoehe(ant, 0.0, y, e, f)*100:19.1f}" for _, e in LAGEN))
    xs = np.linspace(-0.20, 0.0, 201)
    for ln, e in (LAGEN[1], LAGEN[2]):
        h = np.array([lesehoehe(ant, x, 0.0, e, f) for x in xs])
        print(f"  beste Stelle {ln}: {xs[h.argmax()]*100:+.1f} cm, Höhe {h.max()*100:.1f} cm")


def napftabelle(antennen, f):
    print("\n== Napf: Feldreserve im Nacken beim Fressen (8-15 cm vor der Napfmitte, 9-16 cm hoch) ==")
    print("links = Chip 3-6 cm links der Körpermitte, Anteil mit Reserve >= 1")
    print(f"{'Platte':10s} {'Napfmitte':>24s} {'Median':>7s} {'Min':>6s} {'>=1':>5s} {'>=2':>5s} | {'links':>5s}")
    for name, ant in antennen:
        for napf in NAPF:
            r = fressen(ant, fresszone(napf), f)
            rl = fressen(ant, fresszone(napf, links=True), f)
            print(f"{name:10s} {f'{napf*100:.0f} cm hinter der Mitte':>24s} {np.median(r):7.2f} {r.min():6.2f} "
                  f"{(r >= 1).mean()*100:4.0f}% {(r >= 2).mean()*100:4.0f}% | {(rl >= 1).mean()*100:4.0f}%")
        fein = np.linspace(-0.04, 0.16, 41)
        med = [np.median(fressen(ant, fresszone(n), f)) for n in fein]
        print(f"{name:10s} beste Napfposition laut Modell: {fein[int(np.argmax(med))]*100:.1f} cm hinter der Mitte "
              f"(Median {max(med):.2f})")


def nackenhoehe(antennen, f, napf=0.05):
    hoehen = np.linspace(0.05, 0.17, 7)
    print(f"\n== Nackenhöhe: Anteil mit Reserve >= 1, Napfmitte {napf*100:.0f} cm hinter der Antennenmitte ==")
    print(f"{'Platte':10s}" + "".join(f"{h*100:6.0f} cm" for h in hoehen))
    for name, ant in antennen:
        teile = []
        for h in hoehen:
            P = raster((napf - 0.15, napf - 0.08), (-0.05, 0.05), (h, h), (9, 7, 1))
            teile.append(f"{(fressen(ant, P, f) >= 1).mean()*100:8.0f}%")
        print(f"{name:10s}" + "".join(teile))


def untergrund(a, b, d, f):
    print("\n== Untergrund: Metallfläche unter der Platte (Blech, Alufolie unter Laminat), ungünstigster Fall ==")
    print(f"{'Metall unter der Platte':26s} {'R senkrecht Mitte':>18s} {'K senkrecht Mitte':>18s} | "
          f"{'R Napf 5: >=1':>13s} {'K Napf 5: >=1':>13s}")
    for name, tiefe in (("kein Metall", None), ("direkt darunter", 0.0), ("1 cm", 0.01), ("2 cm", 0.02),
                        ("5 cm", 0.05), ("10 cm", 0.10), ("20 cm", 0.20)):
        r, k = antenne_r(a, b, tiefe), antenne_k(d, tiefe)
        print(f"{name:26s} {lesehoehe(r, 0, 0, E_S, f)*100:15.1f} cm {lesehoehe(k, 0, 0, E_S, f)*100:15.1f} cm | "
              f"{(fressen(r, fresszone(0.05), f) >= 1).mean()*100:12.0f}% "
              f"{(fressen(k, fresszone(0.05), f) >= 1).mean()*100:12.0f}%")


def nacken_bis(ant, f, napf=0.05):
    """Höchste Nackenhöhe [m], in der noch mindestens die Hälfte der Positionen gelesen wird."""
    beste = 0.0
    for h in np.arange(0.03, 0.2501, 0.005):
        P = raster((napf - 0.15, napf - 0.08), (-0.05, 0.05), (h, h), (9, 7, 1))
        if (fressen(ant, P, f) >= 1).mean() >= 0.5:
            beste = h
    return beste


def bedeutung(a, b, d):
    """Was ein Messwert an Platte R (Chip senkrecht über der Mitte, P1) für das Fressen heißt."""
    ref, r, k = originalantenne(a, b), antenne_r(a, b), antenne_k(d)
    ring = [k_dach(0.50), k_boden_ring(K_NAPF_X - 0.04, 0.20)]
    print("\n== Was der Messwert bedeutet: Platte R, Chip senkrecht über der Mitte (P1) ==")
    print("Fressen: Anteil der Nackenpositionen mit Reserve >= 1, Napf an Marke 5. Nacken bis: so hoch darf der")
    print("Nacken liegen, damit noch die Hälfte der Positionen gelesen wird. Falle: Dach + Ring d=20 im Boden.")
    print(f"{'R an P1':>8s} {'Freifeld':>9s} {'Faktor':>7s} | {'K an P1':>8s} | {'Fressen R':>9s} {'K':>5s} | "
          f"{'Nacken bis R':>12s} {'K':>8s} | {'Falle':>6s}")
    bis = lambda h: f"{h*100:.1f} cm" if h else "unter 3"
    for h in (0.04, 0.06, 0.08, 0.10, 0.12, 0.14, 0.16, 0.18 + Z_R):
        f = B_TH / feld(ref, h - Z_R)[0]
        falle = f * np.max([reserve([x], K_FRESS[0], e) for x in ring for e in (E_T, E_H)], axis=0)
        print(f"{h*100:5.1f} cm {(h - Z_R)*100:6.1f} cm {f:7.3f} | {lesehoehe(k, 0, 0, E_S, f)*100:5.1f} cm | "
              f"{(fressen(r, fresszone(0.05), f) >= 1).mean()*100:8.0f}% "
              f"{(fressen(k, fresszone(0.05), f) >= 1).mean()*100:4.0f}% | "
              f"{bis(nacken_bis(r, f)):>12s} {bis(nacken_bis(k, f)):>8s} | {(falle >= 1).mean()*100:5.0f}%")


def kastenfalle(f):
    """Zeilen aus vergleich.py --boden mit der Kalibrierung f."""
    ring = lambda d: k_boden_ring(K_NAPF_X - 0.04, d)
    print("\n== Kastenfalle mit dieser Kalibrierung (Zonen und Antennen wie vergleich.py --boden) ==")
    print(f"{'Variante':38s} {'Fress Med':>9s} {'Min':>5s} {'>=1':>5s} {'>=2':>5s} | {'Lauf >=1':>8s} | {'links':>5s}")
    for name, antennen in (("Dach x=50", [k_dach(0.50)]),
                           ("Ring d=16 im Boden", [ring(0.16)]),
                           ("Ring d=20 im Boden", [ring(0.20)]),
                           ("Dach + Ring d=20 im Boden", [k_dach(0.50), ring(0.20)])):
        fr = lambda P: f * np.max([reserve([x], P, e) for x in antennen for e in (E_T, E_H)], axis=0)
        rf, rfl = fr(K_FRESS[0]), fr(K_FRESS_L[0])
        rl = f * np.max([reserve([x], K_LAUF[0], E_H) for x in antennen], axis=0).reshape(K_LAUF[1])
        print(f"{name:38s} {np.median(rf):9.2f} {rf.min():5.2f} {(rf >= 1).mean()*100:4.0f}% "
              f"{(rf >= 2).mean()*100:4.0f}% | {(rl.max(axis=0) >= 1).mean()*100:7.0f}% | {(rfl >= 1).mean()*100:4.0f}%")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--antenne", default="97x97", help="Originalantenne des Moduls in mm (Modell der Platte R)")
    p.add_argument("--ring", type=float, default=RING_D * 1000, help="Ring-Ø der Platte K in mm (Nutmitte)")
    p.add_argument("--reichweite", type=float, help="Freifeld-Reichweite der Originalantenne in cm (Prüfstand)")
    p.add_argument("--hoehe", type=float, help="Platte R: Lesehöhe in cm, Chip senkrecht über der Antennenmitte")
    p.add_argument("--blech", type=float, help="Metallfläche so viele cm unter der Platte (für alle Tabellen)")
    arg = p.parse_args()
    a, b = (float(w) / 1000 for w in arg.antenne.lower().split("x"))
    d = arg.ring / 1000
    selbsttest(a, b)

    if arg.hoehe and arg.reichweite:
        p.error("entweder --hoehe oder --reichweite")
    if arg.hoehe:
        reichweite = arg.hoehe / 100 - Z_R
        quelle = f"Platte R, Chip senkrecht über der Mitte in {arg.hoehe:.1f} cm Höhe"
    elif arg.reichweite:
        reichweite, quelle = arg.reichweite / 100, f"Freifeld-Reichweite {arg.reichweite:.1f} cm"
    else:
        reichweite, quelle = None, "WL-134-Händlerangabe (2 x 12-mm-Chip in 18 cm mit 97 x 97 mm), ungeprüft"
    f = B_TH / feld(originalantenne(a, b), reichweite)[0] if reichweite else 1.0
    print(f"Kalibrierung: {quelle}")
    if reichweite:
        print(f"  entspricht {reichweite*100:.1f} cm Freifeld-Reichweite der Antenne {arg.antenne} mm, "
              f"alle Reserven aus docs/05 und docs/08 mal {f:.3f}")
        print("  gilt für die Chipgröße, mit der gemessen wurde")
    blech = arg.blech / 100 if arg.blech is not None else None
    if blech is not None:
        print(f"Metallfläche {arg.blech:.1f} cm unter der Platte (Spiegelstrom, k = 1)")

    ant_r, ant_k = antenne_r(a, b, blech), antenne_k(d, blech)
    name_r, name_k = f"R ({arg.antenne} mm)", f"K (Ring Ø {arg.ring:.0f} mm)"
    print(f"Windungen: Originalantenne {ant_r.N:.0f} (Modell), Ring Ø {arg.ring:.0f} mm {ant_k.N:.0f} für 580 µH")
    lesekarte(name_r, ant_r, round(a / 2, 2), f)     # 97 mm im Modell, außen 100 mm: Rand bei 5 cm
    lesekarte(name_k, ant_k, d / 2, f)
    hr, hk = lesehoehe(ant_r, 0, 0, E_S, f), lesehoehe(ant_k, 0, 0, E_S, f)
    print(f"\nVergleich K zu R, Chip senkrecht über der Mitte: {hk*100:.1f} cm zu {hr*100:.1f} cm "
          f"(Faktor {hk/hr:.2f}). Misst die Platte K deutlich weniger,")
    print("  führt der Ring weniger Strom als die Originalantenne (Induktivität, Abstimmung, Drahtwiderstand).")
    antennen = ((name_r[:1], ant_r), (name_k[:1], ant_k))
    napftabelle(antennen, f)
    nackenhoehe(antennen, f)
    if blech is None:
        untergrund(a, b, d, f)
    kastenfalle(f)
    if reichweite is None and blech is None:
        bedeutung(a, b, d)
