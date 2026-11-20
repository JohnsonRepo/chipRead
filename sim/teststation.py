"""Teststation am Napf: 97er-Antenne flach, gekippt vor dem Napf oder 45° unter dem Napf.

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

Teil 2 (gebaute Station, Aufbau vom 20.11.2026, Maße direkt aus
cad/Teststation/laser.py und Teststation.py): Platte 155 x 135 x 25 mm, die Spule
steht 45° geneigt im Schrägschlitz der Abdeckung, ihre untere Kante 20 mm tief
in einer gelaserten Grube. Die Abdeckung trägt Matte und Napf (Ø 13 cm, Mitte über
der Plattenmitte). Grube 1: hohe Kante vorn (zur Katze), Grube 2: hohe Kante hinten.
Der Napf steht dadurch ca. 8 cm hoch, die Nackenzone ist deshalb zusätzlich tiefer
angenommen (4-11 cm über dem Napfboden).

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

# Gebaute Station: Maße aus cad/Teststation (eine Quelle für Laser, Druck und Modell)
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "cad", "Teststation"))
import laser as LASER          # noqa: E402
import Teststation as DRUCK    # noqa: E402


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


def station(richtung_spule):
    """Spule in der gebauten Station, Koordinaten relativ zu Napfmitte und Napfboden."""
    l = LASER.lage(richtung_spule)
    napf_u, napf_z = LASER.PLATTE_L / 2, DRUCK.masse()["napf_unten"]
    mitte = np.array([(l["mitte_u"] - napf_u) / 1000, 0, (l["mitte_z"] - napf_z) / 1000])
    return Antenne(rechteck(mitte, [l["s"][0], 0, l["s"][1]], [0, 1, 0], A, A), N), mitte


def kennzahl(ant, P, skal):
    B = ant.feld(P)
    r = np.maximum(np.abs(B @ richtung(0)), np.abs(B @ richtung(30))) / B_TH * skal
    return np.median(r), (r >= 1).mean()


ZONEN_ERHOEHT = (("Nacken 9-16 cm", nacken()),
                 ("erhöht 4-11 cm", nacken(dx=0.02, dz=-0.05)),
                 ("erhöht, links", nacken(dx=0.02, dz=-0.05, y=(0.03, 0.06))))


def zeile(name, ant, skal, zonen=ZONEN):
    teile = [f"{m:4.2f} / {q*100:3.0f} %" for m, q in (kennzahl(ant, P, skal) for _, P in zonen)]
    print(f"{name:34s}" + "".join(f"{t:>17s}" for t in teile))


def kopf(titel, zonen=ZONEN):
    print(f"\n== {titel} ==")
    print(f"{'':34s}" + "".join(f"{n:>17s}" for n, _ in zonen))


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

    print("\nTEIL 2: gebaute Station, Spule 45° im Schrägschlitz unter dem Napf (cad/Teststation)")
    m = DRUCK.masse()
    kopf(f"Napfboden {m['napf_unten']:.0f} mm über der Platte, z relativ zum Napfboden", ZONEN_ERHOEHT)
    for name, r in (("Grube 1, hohe Kante vorn", "vorn"), ("Grube 2, hohe Kante hinten", "hinten")):
        ant, mitte = station(r)
        zeile(f"{name}", ant, skal, ZONEN_ERHOEHT)
    # Vergleich, so nicht gebaut: Spule flach direkt unter der Decke, gleiche Mitte
    z = (m["innen_h"] - 1 - m["napf_unten"]) / 1000
    zeile("Vergleich: flach unter der Decke", Antenne(rechteck([mitte[0], 0, z], [1, 0, 0], [0, 1, 0], A, A), N),
          skal, ZONEN_ERHOEHT)
    print("\nNacken 9-16 cm: wie bei einem Napf am Boden. Erhöht 4-11 cm: Annahme für den Napf auf der Abdeckung.")


if __name__ == "__main__":
    main()
