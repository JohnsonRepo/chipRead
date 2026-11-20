"""Teststation am Napf: 97 x 97-mm-Antenne flach in der Platte oder gekippt vor dem Napf.

Grobes Modell wie in vergleich.py (Biot-Savart, Feldreserve 1 = Händlerangabe
WL-134, 2 x 12-mm-Chip auf 18 cm). Es vergleicht Lage und Kippwinkel, absolute
Werte gelten erst nach der Kalibrierung mit einer gemessenen Reichweite.

Koordinaten: Napfmitte bei x = 0 auf der Plattenoberseite (z = 0), die Katze
kommt aus -x. Nacken beim Fressen 8-15 cm vor der Napfmitte, 9-16 cm über der
Platte, +-5 cm seitlich, Chip längs, Kopf 0° oder 30° gesenkt (wie die
Fress-Zone in vergleich.py). Weil die Nackenhöhe am unsichersten ist, rechnet
das Skript zusätzlich mit dem Nacken 3 cm weiter vorn und 3 cm höher.

Gekippt: Die Antenne steht auf einem Keil direkt vor dem Napf, ihre napfseitige
Kante 1 cm vor dem Napfrand (Napf Ø 15 cm). Positiver Winkel: napfseitige
Kante oben, die Fläche schaut zur Katze. Negativer Winkel: katzenseitige
Kante oben.

Aufruf:  python3 teststation.py
         python3 teststation.py --napf 18       (Napfdurchmesser in cm)
         python3 teststation.py --reichweite 12 (gemessene Freifeld-Reichweite in cm)
"""
import argparse
import numpy as np
from feldmodell import Antenne, rechteck, windungen_quadrat, B_TH
from vergleich import raster

A = 0.097
N = windungen_quadrat(A)
OBEN = -0.0009    # flach: Antenne 1,8 mm dick (Angabe 20.11.2026), Oberkante bündig mit der Platte


def richtung(grad):
    """Chipachse längs, um grad gesenkt (Kopf im Napf)."""
    return np.array([np.cos(np.radians(grad)), 0, -np.sin(np.radians(grad))])


def nacken(dx=0.0, dz=0.0):
    return raster((-0.15 + dx, -0.08 + dx), (-0.05, 0.05), (0.09 + dz, 0.16 + dz))[0]


ZONEN = (("Nacken wie angenommen", nacken()),
         ("3 cm weiter vorn", nacken(dx=-0.03)),
         ("3 cm höher", nacken(dz=0.03)))


def flach(x):
    return Antenne(rechteck([x, 0, OBEN], [1, 0, 0], [0, 1, 0], A, A), N)


def gekippt(grad, rand):
    """Keil vor dem Napf. rand = x der napfseitigen Antennenkante."""
    t = np.radians(abs(grad))
    mitte = [rand - A * np.cos(t) / 2, 0, A * np.sin(t) / 2]
    u = [np.cos(t), 0, np.sin(t) if grad > 0 else -np.sin(t)]
    return Antenne(rechteck(mitte, u, [0, 1, 0], A, A), N), mitte


def kennzahl(ant, P, skal):
    B = ant.feld(P)
    r = np.maximum(np.abs(B @ richtung(0)), np.abs(B @ richtung(30))) / B_TH * skal
    return np.median(r), (r >= 1).mean()


def zeile(name, ant, skal):
    teile = [f"{m:5.2f} / {q*100:3.0f} %" for m, q in (kennzahl(ant, P, skal) for _, P in ZONEN)]
    print(f"{name:34s}" + "".join(f"{t:>20s}" for t in teile))


def kopf(titel):
    print(f"\n== {titel} ==")
    print(f"{'':34s}" + "".join(f"{n:>20s}" for n, _ in ZONEN))


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--napf", type=float, default=15.0, help="Napfdurchmesser in cm")
    p.add_argument("--reichweite", type=float,
                   help="gemessene Freifeld-Reichweite der 97er-Antenne (2 x 12 mm, auf der Achse) in cm")
    a = p.parse_args()

    skal = 1.0
    if a.reichweite:
        # Feld auf der Achse bei der gemessenen Reichweite = neue Lesegrenze
        ref = Antenne(rechteck([0, 0, 0], [1, 0, 0], [0, 1, 0], A, A), N)
        skal = B_TH / np.linalg.norm(ref.feld(np.array([[0, 0, a.reichweite / 100]]))[0])
    print("Feldreserve Median / Anteil der Nackenpositionen mit Reserve >= 1 (Chip längs, Kopf 0° oder 30° gesenkt)")
    print("Reserve 1 = " + (f"gemessene Reichweite {a.reichweite:.1f} cm" if a.reichweite
                            else "Händlerangabe WL-134 (18 cm), ungeprüft"))

    kopf("Antenne flach in der Platte, Mitte x vor der Napfmitte")
    for x in (0.0, -0.04, -0.06, -0.08, -0.10, -0.13):
        zeile(f"x = {x*100:5.1f} cm", flach(x), skal)

    rand = -(a.napf / 200 + 0.01)
    kopf(f"Antenne auf einem Keil vor dem Napf (Ø {a.napf:.0f} cm), Kante bei x = {rand*100:.1f} cm")
    for grad in (-45, -30, -15, 15, 30, 45, 60):
        ant, mitte = gekippt(grad, rand)
        oben = A * np.sin(np.radians(abs(grad))) * 100
        zeile(f"{grad:+3d}°, Oberkante {oben:3.1f} cm hoch", ant, skal)
    print("\n+ = napfseitige Kante oben (Fläche schaut zur Katze), - = katzenseitige Kante oben")


if __name__ == "__main__":
    main()
