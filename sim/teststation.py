"""Teststation am Napf: 97er-Antenne flach in der Platte oder gekippt auf einem Keil.

Grobes Modell wie in vergleich.py (Biot-Savart, Feldreserve 1 = Händlerangabe
WL-134, 2 x 12-mm-Chip auf 18 cm). Es vergleicht Lage und Kippwinkel, absolute
Werte gelten erst mit einer gemessenen Reichweite (--reichweite).

Koordinaten: Napfmitte bei x = 0 auf der Plattenoberseite (z = 0), die Katze
kommt aus -x, ihre linke Seite ist +y. Nacken beim Fressen 8-15 cm vor der
Napfmitte, 9-16 cm über der Platte, +-5 cm seitlich, Chip längs, Kopf 0° oder
30° gesenkt (wie die Fress-Zone in vergleich.py). Weil die Nackenhöhe am
unsichersten ist, rechnet das Skript zusätzlich mit dem Nacken 3 cm weiter
vorn und 3 cm höher, dazu mit dem Chip links im Nacken (3-6 cm links).

Teil 1 (allgemein): Antenne flach an verschiedenen Stellen, Keil direkt vor
einem Napf beliebiger Größe (--napf).

Teil 2 (gebaute Station, Maße wie cad/Teststation/laser.py und Teststation.py):
Platte 155 x 135 x 25 mm, Napf Ø 13 cm, Antenne flach in der Nut oder auf einem
gedruckten Keil vor der Platte (Schrägfläche 118 mm, Spule mittig darauf).
Positiver Winkel: napfseitige Kante oben, die Fläche schaut zur Katze.
Negativer Winkel: katzenseitige Kante oben.

Nicht im Modell: ein Napf aus Metall. Aluminium ist bei 134 kHz ein guter
Leiter und schirmt bzw. verstimmt die Antenne, siehe docs/11.

Aufruf:  python3 teststation.py
         python3 teststation.py --reichweite 15  (gemessene Freifeld-Reichweite in cm)
         python3 teststation.py --napf 18        (Napfdurchmesser in cm, nur Teil 1)
"""
import argparse
import numpy as np
from feldmodell import Antenne, rechteck, windungen_quadrat, B_TH
from vergleich import raster

A = 0.097                # Mittelmaß der Wicklung (außen 100, innen 97 mm, Angabe 20.11.2026)
N = windungen_quadrat(A)
OBEN = -0.0009           # flach: Antenne 1,8 mm dick, Oberkante bündig mit der Platte

# Gebaute Station, wie cad/Teststation/laser.py (Maße in m, ab der Plattenvorderkante)
PLATTE_L = 0.155
NAPF_D = 0.130
NAPF_U = PLATTE_L - NAPF_D / 2 - 0.002     # Napfmitte, 2 mm vor der Hinterkante
ANT_U = 0.010 + 0.050                      # Antennenmitte: Außenkante 10 mm hinter der Vorderkante
KANTE_X = -NAPF_U                          # Vorderkante der Platte relativ zur Napfmitte
FLACH_X = ANT_U - NAPF_U                   # Antennenmitte relativ zur Napfmitte
# Keil wie cad/Teststation/Teststation.py: Schrägfläche 118 mm, Spule mittig darauf.
# "+": niedrige Kante zur Katze auf Höhe der Plattenoberseite, hohe an der Platte.
# "-": niedrige Kante an der Platte, 3 mm hoch (bündig mit der Lasche).
KEIL_FLAECHE = 0.118
LASCHE_D = 0.003


def richtung(grad):
    """Chipachse längs, um grad gesenkt (Kopf im Napf)."""
    return np.array([np.cos(np.radians(grad)), 0, -np.sin(np.radians(grad))])


def nacken(dx=0.0, dz=0.0, y=(-0.05, 0.05)):
    return raster((-0.15 + dx, -0.08 + dx), y, (0.09 + dz, 0.16 + dz))[0]


ZONEN = (("wie angenommen", nacken()),
         ("3 cm weiter vorn", nacken(dx=-0.03)),
         ("3 cm höher", nacken(dz=0.03)),
         ("Chip links", nacken(y=(0.03, 0.06))))


def flach(x):
    return Antenne(rechteck([x, 0, OBEN], [1, 0, 0], [0, 1, 0], A, A), N)


def gekippt(grad, kante):
    """Keil vor der Kante x = kante. Napfseitige Antennenkante dort auf z = 0."""
    t = np.radians(abs(grad))
    if grad > 0:    # napfseitige Kante oben: niedrige Kante liegt zur Katze hin
        mitte = [kante - A * np.cos(t) / 2, 0, A * np.sin(t) / 2]
        u = [np.cos(t), 0, np.sin(t)]
    else:           # katzenseitige Kante oben: niedrige Kante an der Platte
        mitte = [kante - A * np.cos(t) / 2, 0, A * np.sin(t) / 2]
        u = [np.cos(t), 0, -np.sin(t)]
    return Antenne(rechteck(mitte, u, [0, 1, 0], A, A), N)


def keil(grad, kante=KANTE_X):
    """Antenne auf dem gedruckten Keil (Teststation.py), Mitte der Spule = Mitte der Fläche."""
    t = np.radians(abs(grad))
    c, s = np.cos(t), np.sin(t)
    if grad > 0:
        unten, e = np.array([kante - KEIL_FLAECHE * c, 0, 0]), np.array([c, 0, s])
    else:
        unten, e = np.array([kante, 0, LASCHE_D]), np.array([-c, 0, s])
    mitte = unten + e * KEIL_FLAECHE / 2
    return Antenne(rechteck(mitte, e, [0, 1, 0], A, A), N), mitte


def kennzahl(ant, P, skal):
    B = ant.feld(P)
    r = np.maximum(np.abs(B @ richtung(0)), np.abs(B @ richtung(30))) / B_TH * skal
    return np.median(r), (r >= 1).mean()


def zeile(name, ant, skal):
    teile = [f"{m:4.2f} / {q*100:3.0f} %" for m, q in (kennzahl(ant, P, skal) for _, P in ZONEN)]
    print(f"{name:34s}" + "".join(f"{t:>17s}" for t in teile))


def kopf(titel):
    print(f"\n== {titel} ==")
    print(f"{'':34s}" + "".join(f"{n:>17s}" for n, _ in ZONEN))


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--napf", type=float, default=15.0, help="Napfdurchmesser in cm (Teil 1)")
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

    print("\nTEIL 1: allgemein")
    kopf("Antenne flach in der Platte, Mitte x vor der Napfmitte")
    for x in (0.0, -0.04, -0.06, -0.08, -0.10, -0.13):
        zeile(f"x = {x*100:5.1f} cm", flach(x), skal)
    rand = -(a.napf / 200 + 0.01)
    kopf(f"Keil direkt vor dem Napf (Ø {a.napf:.0f} cm), Kante bei x = {rand*100:.1f} cm")
    for grad in (-45, -30, -15, 15, 30, 45, 60):
        oben = A * np.sin(np.radians(abs(grad))) * 100
        zeile(f"{grad:+3d}°, Oberkante {oben:3.1f} cm hoch", gekippt(grad, rand), skal)

    print("\nTEIL 2: gebaute Station (Platte 155 x 135 mm, Napf Ø 13 cm, Maße wie cad/Teststation/laser.py)")
    kopf(f"Napfmitte {NAPF_U*1000:.0f} mm hinter der Plattenvorderkante")
    zeile(f"flach in der Nut, x = {FLACH_X*100:4.1f} cm", flach(FLACH_X), skal)
    for grad in (-45, -30, 30, 45):
        ant, mitte = keil(grad)
        zeile(f"Keil {grad:+3d}°, Mitte {-mitte[0]*100:4.1f} cm vor, {mitte[2]*100:3.1f} hoch", ant, skal)
    print("\n+ = napfseitige Kante oben (Fläche schaut zur Katze), - = katzenseitige Kante oben")


if __name__ == "__main__":
    main()
