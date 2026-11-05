"""Feldmodell mit der in der Testbox gemessenen Reichweite kalibrieren.

feldmodell.py setzt die Lesegrenze B_TH aus der Händlerangabe des WL-134
(Antenne 97 x 97 mm, 2 x 12-mm-Chip in 18 cm). Für ein anderes Modul folgt
die Lesegrenze aus der Messung in der Testbox (docs/09-testbox.md):
Originalantenne, Chip längs zur Antennenachse, auf der Achse, größter
Abstand mit mindestens 9 von 10 Lesungen. Das Ergebnis gilt für die
Chipgröße, mit der gemessen wurde.

Annahme wie in feldmodell.py: Der Ring wird auf dieselbe Induktivität
gewickelt wie die Originalantenne und führt denselben Strom. Das Ergebnis
hängt dann nicht vom Wert der Induktivität ab.

Testbox-Koordinaten: Antenne in der Ebene x = 0, Mitte im Ursprung, lange
Kante waagerecht (y), Chip im Abstand x vor der Antenne.

Aufruf:  python3 kalibrierung.py                         (Übersicht, Antenne 74x54)
         python3 kalibrierung.py --reichweite 4.5        (Messwert in cm)
         python3 kalibrierung.py --antenne 97x97 --reichweite 18   (WL-134-Referenz)
         python3 kalibrierung.py --induktivitaet 350     (gemessen in µH: Windungen Ring)
"""
import argparse
import numpy as np
from feldmodell import (Antenne, rechteck, windungen_quadrat, windungen_rechteck,
                        windungen_kreis, B_TH, L_ZIEL)
from vergleich import ring_napf, ring_vor

ZIEL = 2.0                                   # angestrebte Feldreserve, siehe docs/05
VERSATZ = (0.0, 0.015, 0.030, 0.045)         # Seitenversatz in der Testbox [m]
GITTER = (0.01, 0.02, 0.03, 0.05, 0.08)      # Gitterstück hinter der Antenne [m]
XS = np.linspace(0.002, 0.40, 1991)          # Suchraster für Abstände [m]


def originalantenne(a, b, gitter=None, k=0.0):
    """Antenne a x b [m] in der Testbox, optional mit Gitter im Abstand gitter dahinter."""
    N = windungen_quadrat(a) if a == b else windungen_rechteck(a, b)
    spiegel = None if gitter is None else (0, -gitter)
    return Antenne(rechteck([0, 0, 0], [0, 1, 0], [0, 0, 1], a, b), N, spiegel, k)


def feld(ant, x, y=0.0, e=(1, 0, 0)):
    """Betrag der Feldkomponente in Chiprichtung e an den Punkten (x, y, 0)."""
    x = np.atleast_1d(np.asarray(x, float))
    P = np.stack([x, np.full_like(x, y), np.zeros_like(x)], -1)
    return np.abs(ant.feld(P) @ np.asarray(e, float))


def max_abstand(ant, schwelle, y=0.0, e=(1, 0, 0)):
    """Größter Abstand vor der Antenne, in dem die Lesegrenze erreicht wird (0 = nirgends)."""
    ok = feld(ant, XS, y, e) >= schwelle
    return XS[ok].max() if ok.any() else 0.0


def abstand_fuer(ant, schwelle):
    """Abstand auf der Achse, in dem das Feld der Antenne auf schwelle fällt."""
    return max_abstand(ant, schwelle)


def selbsttest():
    # WL-134-Referenz: 97 x 97 mm mit 18 cm muss genau die Lesegrenze B_TH ergeben
    ref = originalantenne(0.097, 0.097)
    assert abs(feld(ref, 0.18)[0] / B_TH - 1) < 1e-9
    # Ideal leitendes Gitter: Normalkomponente an der Gitterebene = 0
    g = originalantenne(0.074, 0.054, gitter=0.03, k=1.0)
    assert np.allclose(feld(g, [-0.03], 0.02), 0, atol=1e-12)
    return True


def uebersicht(a, b):
    ant = originalantenne(a, b)
    r = ring_napf(1.0)
    v16, v20 = ring_vor(0.16, 0.05), ring_vor(0.20, 0.05)
    print(f"\n== Antenne {a*1000:.0f}x{b*1000:.0f} mm: gemessene Reichweite -> Feldreserve im Ring (k=1) ==")
    print("Reichweite: Chip längs, auf der Achse, >= 9 von 10 Lesungen")
    print(f"{'Reichweite':>10s} | {'Ring 16 beim Fressen Median':>27s} {'Min':>5s} | "
          f"{'Chip 5 cm vor Ring 16':>21s} {'Ring 20':>7s}")
    for d in (0.02, 0.03, 0.04, 0.05, 0.06, 0.08, 0.10, 0.12):
        f = B_TH / feld(ant, d)[0]
        print(f"{d*100:7.0f} cm | {r['fress_median']*f:27.1f} {r['fress_min']*f:5.2f} | "
              f"{v16*f:21.2f} {v20*f:7.2f}")
    print(f"Ziel >= {ZIEL:.0f} beim Fressen: Median ab ca. "
          f"{abstand_fuer(ant, B_TH * r['fress_median'] / ZIEL)*100:.1f} cm Reichweite, "
          f"alle Positionen ab ca. {abstand_fuer(ant, B_TH * r['fress_min'] / ZIEL)*100:.1f} cm.")
    print(f"Die WL-134-Händlerangabe (18 cm mit 97 x 97 mm) entspricht "
          f"{abstand_fuer(ant, B_TH)*100:.1f} cm mit dieser Antenne.")


def auswertung(a, b, d):
    ant = originalantenne(a, b)
    schwelle = feld(ant, d)[0]
    f = B_TH / schwelle
    print(f"\n== Antenne {a*1000:.0f}x{b*1000:.0f} mm, gemessene Reichweite {d*100:.1f} cm ==")
    print(f"Feldreserven aus docs/05 (WL-134-Kalibrierung) mal {f:.3f}")
    for k in (1.0, 0.5):
        r = ring_napf(k)
        vor = " | ".join(f"{v*100:.0f} cm: {ring_vor(0.16, v, k)*f:.2f}/{ring_vor(0.20, v, k)*f:.2f}"
                         for v in (0.0, 0.05, 0.10, 0.15))
        print(f"k={k}: Ring 16 beim Fressen Median {r['fress_median']*f:.2f}, Min {r['fress_min']*f:.2f}"
              f" | Chip vor der Ringebene, Minimum Ring 16/20: {vor}")
    r = ring_napf(1.0)
    for name, wert in (("Median", r["fress_median"] * f), ("alle Positionen", r["fress_min"] * f)):
        print(f"Ziel >= {ZIEL:.0f} beim Fressen, {name} (k=1): {'erreicht' if wert >= ZIEL else 'NICHT erreicht'}")

    print("\n-- Vergleichswerte für die Testbox (Vorhersage des Modells, Reichweite in cm) --")
    print(f"{'Seitenversatz waagerecht':30s}" + "".join(f"{y*1000:6.0f} mm" for y in VERSATZ))
    for name, e in (("Chip längs (zeigt zur Antenne)", (1, 0, 0)), ("Chip quer, waagerecht", (0, 1, 0))):
        print(f"{name:30s}" + "".join(f"{max_abstand(ant, schwelle, y, e)*100:9.1f}" for y in VERSATZ))
    print(f"{'Gitter hinter der Antenne':30s}" + "".join(f"{s*100:6.0f} cm" for s in GITTER))
    for k in (0.5, 1.0):
        print(f"{'Chip längs, k=' + str(k):30s}" + "".join(
            f"{max_abstand(originalantenne(a, b, s, k), schwelle)*100:9.1f}" for s in GITTER))


def windungen(L, a, b):
    print(f"\n== Gemessene Induktivität {L*1e6:.0f} µH ==")
    N = (windungen_quadrat(a) if a == b else windungen_rechteck(a, b)) * np.sqrt(L / L_ZIEL)
    print(f"Originalantenne {a*1000:.0f}x{b*1000:.0f} mm: ca. {N:.0f} Windungen (Schätzung)")
    for d in (0.16, 0.18, 0.20, 0.24):
        print(f"Ring d={d*100:.0f} cm: ca. {windungen_kreis(d) * np.sqrt(L / L_ZIEL):.0f} Windungen")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--antenne", default="74x54", help="Originalantenne in mm, z. B. 74x54")
    p.add_argument("--reichweite", type=float, help="gemessene Reichweite in cm")
    p.add_argument("--induktivitaet", type=float, help="gemessene Induktivität in µH")
    arg = p.parse_args()
    a, b = (float(w) / 1000 for w in arg.antenne.lower().split("x"))
    selbsttest()
    if arg.induktivitaet:
        windungen(arg.induktivitaet * 1e-6, a, b)
    if arg.reichweite:
        auswertung(a, b, arg.reichweite / 100)
    if not (arg.induktivitaet or arg.reichweite):
        uebersicht(a, b)
