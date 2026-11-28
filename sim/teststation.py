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

Teil 3 (gedruckte Napfstation, Vorgabe 23.11.2026, Maße aus
cad/Napfstation/Napfstation.py): Antenne flach in der Nut unter dem gedruckten
Sockel, Napf in einer flachen Mulde (Napf des Entwicklers: unten Ø 7,5, oben Ø 10,5 cm,
4,5 cm hoch). Die Nackenzone liegt 0,5-7,5 cm vor dem oberen Napfrand (beim Napf mit
Ø 15 cm wie in Teil 1 8-15 cm vor der Mitte), dazu eine Zone 3 cm tiefer. Außerdem frisst
die Katze schräg oder von der Seite (Nackenzone und Chip um die Napfmitte gedreht),
von hinten geht nicht, dort steht die Elektronikbox.

Teil 4 (geneigter Sockel der Napfstation, Rev. 15, Maße aus schraeg() in
cad/Napfstation/Napfstation.py): dieselbe Antenne um NEIGUNG geneigt, hohe Kante
vorn zur Katze, untere Kante hinten auf dem Boden, Mitte wie flach 4 cm vor der
Napfmitte. Der Napf steht dafür 2 cm höher. Ob der Nacken der Katze mit dem Napf
steigt oder auf gleicher Höhe über dem Boden bleibt, ist offen: beide Annahmen.

Teil 5 (runde Antenne Ø 130 des zweiten Lesemoduls, Rev. 16, Maße aus rund() in
cad/Napfstation/Napfstation.py): Ring flach unter dem Sockel, Mitte 4 cm vor der
Napfmitte wie die 97er. Wie überall ist sie auf dieselbe Induktivität abgestimmt
angenommen und das Modul treibt denselben Strom. Das neue Modul kann stärker oder
schwächer sein, absolute Werte erst nach der Messung seiner Freifeld-Reichweite.

Teil 6 (Ring um den Napf, Rev. 20, Maße und Lage aus ring() in
cad/Napfstation/Napfstation.py): dieselbe runde Antenne schräg um den Napf, vorn tief,
an der Box hoch (Wunsch des Entwicklers 27.11.2026), der Napf steht flach in der
Ringöffnung. Für jeden Winkel sucht ring() die Lage des Trägers (so tief wie möglich, Luft
zum Napf, Sensor frei).

Teil 7 (Keil mit Napf im Ring, Rev. 24, Maße aus keil() in cad/Napfstation/Napfstation.py):
dieselbe runde Antenne versteckt in einem Keil von vorn bis an die Box, hohe Kante an der
Box, der Napf steht mitten im Ring auf einer Ablage im Keil. Ohne VL53L0X.

Teil 8 (Tor vor dem Napf, Rev. 25, Maße aus tor() in cad/Napfstation/Napfstation.py): dieselbe runde Antenne
senkrecht direkt vor dem Napf, die Achse in Laufrichtung, die Katze steckt den Kopf durch die Öffnung (Fotos des
Entwicklers 27.11.2026: Der Kater frisst von außen, Nacken und Schulter bleiben vor den Seitenwänden). Die Antenne liegt
unten in der Ringnut auf. Verglichen werden mehrere Höhen der Öffnung (TOR_MITTE_Z).

Teil 9 (97er-Antenne in der linken Seitenwand, Rev. 26, Maße aus seite() in cad/Napfstation/Napfstation.py): die
rechteckige Antenne senkrecht in der linken Wand, Achse quer zur Laufrichtung (Wunsch des Entwicklers 27.11.2026: testen,
ob der Chip von der Seite gelesen wird). Neben ihren senkrechten Kanten läuft das Feld in Laufrichtung, also längs zum
Chip. Verglichen werden Lage und Höhe der Spule, die Reichweite der 97er und eine seitlich verschobene Katze.

Teil 10 (runde Antenne in einer zweiten linken Seitenwand, Rev. 27, Maße aus seite_rund() in
cad/Napfstation/Napfstation.py): dieselbe Idee mit der runden Antenne des FK-134H, zum Tauschen gegen die Wand mit der 97er
(Wunsch des Entwicklers 28.11.2026). Gerechnet mit der Freifeld-Reichweite der runden Antenne selbst (gemessen 11 cm).
Zum Vergleich dieselbe Antenne in der rechten Wand: Der Chip sitzt links, dort liest sie nicht.

Nicht im Modell: ein Napf aus Metall. Aluminium ist bei 134 kHz ein guter
Leiter und schirmt bzw. verstimmt die Antenne, siehe docs/11.

Aufruf:  python3 teststation.py
         python3 teststation.py --reichweite 15  (gemessene Freifeld-Reichweite in cm)
         python3 teststation.py --napf 18        (Napfdurchmesser in cm, nur Teil 1)
"""
import argparse
import numpy as np
from feldmodell import Antenne, rechteck, kreis, windungen_quadrat, windungen_kreis, B_TH
from vergleich import raster

A = 0.097                # Mittelmaß der Wicklung (außen 100, innen 97 mm, Angabe 20.11.2026)
N = windungen_quadrat(A)
OBEN = -0.0009           # flach: Antenne 1,8 mm dick, Oberkante bündig mit der Platte
RUND_HAENDLER_CM = 11.0  # FK-134H mit Ø-130-Antenne, 2 x 12-mm-Glaschip, 9 V (Händlerangabe, ungeprüft)

# Gebaute Station: Maße aus cad/Teststation (eine Quelle für Laser, Druck und Modell)
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "cad", "Teststation"))
import laser as LASER          # noqa: E402
import Teststation as DRUCK    # noqa: E402
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "cad", "Napfstation"))
import Napfstation as NAPF     # noqa: E402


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


def nacken_napf(r, dx=0.0, dz=0.0, y=(-0.05, 0.05)):
    """Nackenzone vor einem Napf mit Radius r (m): 0,5-7,5 cm vor dem Napfrand."""
    return raster((-(r + 0.075) + dx, -(r + 0.005) + dx), y, (0.09 + dz, 0.16 + dz))[0]


def zonen_napf(r):
    return (("wie angenommen", nacken_napf(r)),
            ("3 cm weiter vorn", nacken_napf(r, dx=-0.03)),
            ("3 cm höher", nacken_napf(r, dz=0.03)),
            ("3 cm tiefer", nacken_napf(r, dz=-0.03)),
            ("Chip links", nacken_napf(r, y=(0.03, 0.06))))


def drehen(grad, v):
    """Punkte bzw. Richtungen um die senkrechte Achse durch die Napfmitte drehen."""
    t = np.radians(grad)
    v = np.atleast_2d(v)
    return np.stack([v[:, 0] * np.cos(t) - v[:, 1] * np.sin(t),
                     v[:, 0] * np.sin(t) + v[:, 1] * np.cos(t), v[:, 2]], -1)


def anteil_gedreht(ant, P, skal, grad):
    """Wie kennzahl, die Katze frisst aber aus einer um grad gedrehten Richtung.
    -90 = von der Seite, die Box ist links von ihr (Chip links im Nacken = zur Box hin),
    +90 = von der anderen Seite (Chip zur Vorderkante hin)."""
    B = ant.feld(drehen(grad, P))
    e0, e30 = drehen(grad, richtung(0))[0], drehen(grad, richtung(30))[0]
    r = np.maximum(np.abs(B @ e0), np.abs(B @ e30)) / B_TH * skal
    return (r >= 1).mean()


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

    print("\nTEIL 3: gedruckte Napfstation, Antenne flach unter dem Sockel (cad/Napfstation)")
    sockel, NAPF.SOCKEL = NAPF.SOCKEL, 'flach'    # Grundmaße (Napf direkt vor der Box), unabhängig von SOCKEL
    n = NAPF.masse()
    NAPF.SOCKEL = sockel
    r = max(NAPF.MULDE_D, NAPF.NAPF_OBEN_D) / 2000      # Nacken vor dem oberen Napfrand
    z = (n["antenne_mitte_z"] - n["mulde_boden"]) / 1000
    zonen = zonen_napf(r)
    kopf(f"Napf oben Ø {r*2000:.0f} mm, Antenne {-z*1000:.1f} mm unter dem Napfboden, "
         "Antennenmitte x vor der Napfmitte", zonen)
    gebaut = -NAPF.ANTENNE_VERSATZ / 1000
    for x in sorted({0.0, gebaut + 0.02, gebaut + 0.01, gebaut, gebaut - 0.01, gebaut - 0.02}, reverse=True):
        zusatz = "  (gebaut)" if abs(x - gebaut) < 1e-9 else ""
        zeile(f"x = {x*100:5.1f} cm{zusatz}", Antenne(rechteck([x, 0, z], [1, 0, 0], [0, 1, 0], A, A), N),
              skal, zonen)
    richtungen = (("vorn", 0), ("30° li", -30), ("30° re", 30), ("45° li", -45), ("45° re", 45),
                  ("Seite li", -90), ("Seite re", 90))
    print("\n== Katze frisst von vorn, schräg (30°, 45°) oder von der Seite ==")
    print("li/re: Box links bzw. rechts von der Katze. Mit den Seitenwänden der Napfstation geht die Seite nicht mehr.")
    print("Anteil mit Reserve >= 1: Nacken wie angenommen / Chip links im Nacken")
    print(f"{'':34s}" + "".join(f"{n:>13s}" for n, _ in richtungen))
    for x in sorted({0.0, gebaut + 0.02, gebaut}, reverse=True):
        ant = Antenne(rechteck([x, 0, z], [1, 0, 0], [0, 1, 0], A, A), N)
        zusatz = "  (gebaut)" if abs(x - gebaut) < 1e-9 else ""
        teile = [f"{anteil_gedreht(ant, zonen[0][1], skal, g)*100:3.0f} / {anteil_gedreht(ant, zonen[4][1], skal, g)*100:3.0f} %"
                 for _, g in richtungen]
        print(f"{f'x = {x*100:5.1f} cm{zusatz}':34s}" + "".join(f"{t:>13s}" for t in teile))

    teil4(n, r, skal, z, gebaut, richtungen)
    teil5(n, r, skal, z, gebaut, richtungen)
    teil6(n, r, skal, richtungen)
    teil7(n, r, skal, richtungen)
    teil8(n, r, skal, richtungen)
    teil9(n, r, skal, richtungen)
    teil10(n, r)


def geneigt(n, g):
    """Antenne des geneigten Sockels, relativ zu Napfmitte und Napfboden (auf dem geneigten Sockel)."""
    xm, zm = g["spule_mitte"]
    mitte = [(xm - n["xb"]) / 1000, 0, (zm - g["napf_boden"]) / 1000]
    return Antenne(rechteck(mitte, [g["s"][0], 0, g["s"][1]], [0, 1, 0], A, A), N)


def teil4(n, r, skal, z_flach, gebaut, richtungen):
    print("\nTEIL 4: geneigter Sockel der Napfstation (cad/Napfstation, Rev. 15)")
    g = NAPF.schraeg(n)
    dh = g["napf_hoeher"] / 1000
    zonen = zonen_napf(r)
    # Nacken bleibt über dem Boden: relativ zum höheren Napfboden um dh tiefer
    unten = tuple((name, P - np.array([0, 0, dh])) for name, P in zonen)
    flach = Antenne(rechteck([gebaut, 0, z_flach], [1, 0, 0], [0, 1, 0], A, A), N)
    flach_hoch = Antenne(rechteck([gebaut, 0, z_flach - dh], [1, 0, 0], [0, 1, 0], A, A), N)
    kopf(f"Antenne {g['grad']:.0f}° geneigt, hohe Kante vorn ({g['spule_oben']:.0f} mm hoch), Mitte 4 cm vor der "
         f"Napfmitte, Napf {g['napf_hoeher']:.0f} mm höher", zonen)
    zeile("flach (gebaut)", flach, skal, zonen)
    zeile("geneigt, Nacken steigt mit", geneigt(n, g), skal, zonen)
    zeile("geneigt, Nacken bleibt über Boden", geneigt(n, g), skal, unten)
    zeile(f"flach, Napf +{g['napf_hoeher']:.0f} mm, steigt mit", flach_hoch, skal, zonen)
    print("Die Katze frisst aus dem höheren Napf mit dem Kopf höher. Wie weit der Nacken mitgeht, ist offen.")
    print("Die Teststation (Teil 2) nimmt an, dass er fast auf gleicher Höhe bleibt.")
    print("\nAndere Winkel bei gleicher Lage (gebaut werden kann nur, was unter den Napf passt, siehe Napfstation.py)")
    print(f"{'':34s}{'steigt mit':>17s}{'bleibt':>17s}")
    for grad in (15, 20, 25, 30):
        gg = NAPF.schraeg(n, neigung=grad)
        mit, ohne = kennzahl(geneigt(n, gg), zonen[0][1], skal), kennzahl(geneigt(n, gg), unten[0][1], skal)
        passt = "" if gg["decke_mulde"] >= NAPF.DECKE_MIN else "  (passt nicht unter den Napf)"
        print(f"{f'{grad}°':34s}{mit[1]*100:16.0f}%{ohne[1]*100:16.0f}%{passt}")
    print("\n== Katze frisst von vorn, schräg (30°, 45°) oder von der Seite, geneigter Sockel ==")
    print("Anteil mit Reserve >= 1: Nacken wie angenommen / Chip links im Nacken, Nacken steigt mit dem Napf")
    print(f"{'':34s}" + "".join(f"{nm:>13s}" for nm, _ in richtungen))
    for name, ant, Z in (("flach (gebaut)", flach, zonen), ("geneigt, steigt mit", geneigt(n, g), zonen),
                         ("geneigt, bleibt über Boden", geneigt(n, g), unten)):
        teile = [f"{anteil_gedreht(ant, Z[0][1], skal, w)*100:3.0f} / {anteil_gedreht(ant, Z[4][1], skal, w)*100:3.0f} %"
                 for _, w in richtungen]
        print(f"{name:34s}" + "".join(f"{t:>13s}" for t in teile))



def ring(n, g, versatz=None):
    """Runde Antenne flach unter dem Sockel, relativ zu Napfmitte und Napfboden (des runden Sockels).
    versatz: Mitte so weit vor der Napfmitte (m), None = wie gebaut."""
    d = (NAPF.RUND_AUSSEN + NAPF.RUND_INNEN) / 2000            # Mittelmaß der Wicklung
    x = (g["xc"] - n["xb"]) / 1000 if versatz is None else -versatz
    z = (sum(g["antenne_z"]) / 2 - g["napf_boden"]) / 1000
    return Antenne(kreis([x, 0, z], [1, 0, 0], [0, 1, 0], d), windungen_kreis(d))


def teil5(n, r, skal, z_flach, gebaut, richtungen):
    print(f"\nTEIL 5: runde Antenne Ø {NAPF.RUND_AUSSEN:.0f} flach unter dem Sockel (cad/Napfstation, Rev. {NAPF.REVISION})")
    g = NAPF.rund(n)
    zonen = zonen_napf(r)
    flach = Antenne(rechteck([gebaut, 0, z_flach], [1, 0, 0], [0, 1, 0], A, A), N)
    d = (NAPF.RUND_AUSSEN + NAPF.RUND_INNEN) / 2000
    kopf(f"Napfboden {g['napf_boden']:.1f} mm, Antenne {g['napf_boden'] - sum(g['antenne_z']) / 2:.1f} mm darunter, "
         f"Mitte x vor der Napfmitte (Ø {d * 1000:.0f} Mittelmaß, {windungen_kreis(d):.0f} Windungen)", zonen)
    zeile("97er flach, 4 cm (gebaut)", flach, skal, zonen)
    gebaut_r = (n["xb"] - g["xc"]) / 1000
    for v in sorted({0.0, 0.02, 0.03, gebaut_r, 0.05, 0.06}):
        zusatz = "  (geplant)" if abs(v - gebaut_r) < 1e-9 else ""
        zeile(f"Ø {NAPF.RUND_AUSSEN:.0f}, x = {(-v * 100) or 0.0:5.1f} cm{zusatz}", ring(n, g, v), skal, zonen)
    # Reichweite auf der Achse im Modell (gleicher Strom, gleiche Induktivität)
    zs = np.linspace(0.02, 0.40, 381)
    for name, ant in (("97er", Antenne(rechteck([0, 0, 0], [1, 0, 0], [0, 1, 0], A, A), N)),
                      (f"Ø {NAPF.RUND_AUSSEN:.0f}", Antenne(kreis([0, 0, 0], [1, 0, 0], [0, 1, 0], d), windungen_kreis(d)))):
        B = np.linalg.norm(ant.feld(np.stack([np.zeros_like(zs), np.zeros_like(zs), zs], -1)), axis=-1) * skal
        reich = zs[B >= B_TH].max() if (B >= B_TH).any() else 0.0
        print(f"Freifeld-Reichweite auf der Achse im Modell, {name}: {reich * 100:.1f} cm")
    # Händlerangabe FK-134H mit Ø-130-Antenne: 2 x 12-mm-Glaschip 11 cm (9 V, ungeprüft)
    ref_r = Antenne(kreis([0, 0, 0], [1, 0, 0], [0, 1, 0], d), windungen_kreis(d))
    print("Gleiche Lage, aber mit der Freifeld-Reichweite der runden Antenne statt gleichem Strom:")
    for cm, wer in ((RUND_HAENDLER_CM, "Händlerangabe FK-134H, ungeprüft"), (13.0, ""), (15.0, "wie die 97er gemessen")):
        s_r = B_TH / np.linalg.norm(ref_r.feld(np.array([[0, 0, cm / 100]]))[0])
        zeile(f"Ø {NAPF.RUND_AUSSEN:.0f}, Reichweite {cm:.0f} cm", ring(n, g), s_r, zonen)
        if wer:
            print(f"   ({wer})")
    print("\n== Katze frisst von vorn, schräg (30°, 45°) oder von der Seite, runde Antenne ==")
    print("Anteil mit Reserve >= 1: Nacken wie angenommen / Chip links im Nacken")
    print(f"{'':34s}" + "".join(f"{nm:>13s}" for nm, _ in richtungen))
    for name, ant in (("97er flach (gebaut)", flach), (f"Ø {NAPF.RUND_AUSSEN:.0f} (geplant)", ring(n, g))):
        teile = [f"{anteil_gedreht(ant, zonen[0][1], skal, w)*100:3.0f} / {anteil_gedreht(ant, zonen[4][1], skal, w)*100:3.0f} %"
                 for _, w in richtungen]
        print(f"{name:34s}" + "".join(f"{t:>13s}" for t in teile))



def um_napf(n, g):
    """Runde Antenne schräg um den Napf (Ring um den Napf, Rev. 20), relativ zu Napfmitte und Napfboden."""
    d = (NAPF.RUND_AUSSEN + NAPF.RUND_INNEN) / 2000
    x, _, z = g["antenne_mitte"]
    mitte = [(x - n["xb"]) / 1000, 0, (z - g["napf_boden"]) / 1000]
    return Antenne(kreis(mitte, [g["s"][0], 0, g["s"][1]], [0, 1, 0], d), windungen_kreis(d))


def teil6(n, r, skal, richtungen):
    print(f"\nTEIL 6: Ring um den Napf, an der Box hoch (cad/Napfstation, Rev. {NAPF.REVISION}, SOCKEL = 'ring')")
    zonen = zonen_napf(r)
    d = (NAPF.RUND_AUSSEN + NAPF.RUND_INNEN) / 2000
    flach = ring(n, NAPF.rund(n))
    kopf("Runde Antenne Ø 131, gleicher Strom wie die 97er. Lage je Winkel aus ring(), Napf flach", zonen)
    zeile("flach unter dem Sockel (Rev. 18)", flach, skal, zonen)
    lagen = []
    for grad in (20, 25, 30, 35, 40, 45):
        g = NAPF.ring(n, grad)
        if g["T"] is None:
            print(f"{grad}°: keine Lage")
            continue
        lagen.append((grad, g))
        x, _, z = g["antenne_mitte"]
        name = f"{grad}°, Mitte {n['xb'] - x:.0f} vor, {z:.0f} hoch" + (" *" if grad == NAPF.RING_NEIGUNG else "")
        zeile(name, um_napf(n, g), skal, zonen)
    print(f"* = RING_NEIGUNG im Skript. Mitte: Mitte des Rings vor der Napfmitte und über dem Boden (mm).")
    ref_r = Antenne(kreis([0, 0, 0], [1, 0, 0], [0, 1, 0], d), windungen_kreis(d))
    print("\nMit der Freifeld-Reichweite der runden Antenne statt gleichem Strom, Anteil mit Reserve >= 1 (wie angenommen):")
    stufen = (4.0, 8.0, RUND_HAENDLER_CM, 15.0)
    print(f"{'':34s}" + "".join(f"{f'{cm:.0f} cm':>10s}" for cm in stufen))
    for name, ant in [("flach (Rev. 18)", flach)] + [(f"{gr}°", um_napf(n, g)) for gr, g in lagen]:
        werte = []
        for cm in stufen:
            s_r = B_TH / np.linalg.norm(ref_r.feld(np.array([[0, 0, cm / 100]]))[0])
            werte.append(kennzahl(ant, zonen[0][1], s_r)[1])
        print(f"{name:34s}" + "".join(f"{w * 100:9.0f}%" for w in werte))
    print("11 cm: gemessen (27.11.2026, wie die Händlerangabe). 4 cm: erster Test (26.11.2026).")
    g = NAPF.ring(n)
    if g["T"] is not None:
        print(f"\n== Katze frisst von vorn, schräg oder von der Seite, Ring um den Napf {g['grad']:.0f}° ==")
        print("Anteil mit Reserve >= 1: Nacken wie angenommen / Chip links im Nacken")
        print(f"{'':34s}" + "".join(f"{nm:>13s}" for nm, _ in richtungen))
        for name, ant in (("flach (Rev. 18)", flach), (f"um den Napf {g['grad']:.0f}°", um_napf(n, g))):
            teile = [f"{anteil_gedreht(ant, zonen[0][1], skal, w)*100:3.0f} / {anteil_gedreht(ant, zonen[4][1], skal, w)*100:3.0f} %"
                     for _, w in richtungen]
            print(f"{name:34s}" + "".join(f"{t:>13s}" for t in teile))



def im_keil(n, g):
    """Runde Antenne im Keil (Rev. 24), relativ zu Napfmitte und Napfboden: Der Napf steht mitten im Ring."""
    d = (NAPF.RUND_AUSSEN + NAPF.RUND_INNEN) / 2000
    x, _, z = g["antenne_mitte"]
    mitte = [(x - g["napf_x"]) / 1000, 0, (z - g["napf_boden"]) / 1000]
    return Antenne(kreis(mitte, [g["s"][0], 0, g["s"][1]], [0, 1, 0], d), windungen_kreis(d))


def teil7(n, r, skal, richtungen):
    print(f"\nTEIL 7: Keil mit Napf im Ring, runde Antenne versteckt, hohe Kante an der Box (cad/Napfstation, "
          f"Rev. {NAPF.REVISION}, SOCKEL = 'keil')")
    zonen = zonen_napf(r)
    d = (NAPF.RUND_AUSSEN + NAPF.RUND_INNEN) / 2000
    flach = ring(n, NAPF.rund(n))
    kopf("Runde Antenne Ø 131 im Keil, Napf mitten im Ring, gleicher Strom wie die 97er", zonen)
    zeile("flach unter dem Sockel (Rev. 18)", flach, skal, zonen)
    keile = []
    for grad in (25, 30, 35, 40, 45):
        g = NAPF.keil(n, grad)
        if g["ablage"] is None:
            print(f"{grad}°: keine Ablage")
            continue
        keile.append((f"Keil {grad}°, Napf {g['versatz']:.0f} vor", g))
        zeile(f"{grad}°, Napf {g['versatz']:.0f} vor, Boden {g['napf_boden']:.0f}" +
              (" *" if grad == NAPF.KEIL_NEIGUNG else ""), im_keil(n, g), skal, zonen)
    print("* = KEIL_NEIGUNG. Napf x vor: Napfmitte so weit vor der Ringmitte (automatisch: tiefste Ablage). "
          "Boden: Napfboden über dem Boden (mm).")
    for v in (0, 20):
        g = NAPF.keil(n, NAPF.KEIL_NEIGUNG, v)
        if g["ablage"] is not None:
            keile.append((f"Keil {g['grad']:.0f}°, Napf {v} vor", g))
            zeile(f"{g['grad']:.0f}°, Napf {v} vor, Boden {g['napf_boden']:.0f}", im_keil(n, g), skal, zonen)
    ref_r = Antenne(kreis([0, 0, 0], [1, 0, 0], [0, 1, 0], d), windungen_kreis(d))
    print("\nMit der Freifeld-Reichweite der runden Antenne statt gleichem Strom, Anteil mit Reserve >= 1 (wie angenommen):")
    stufen = (8.0, RUND_HAENDLER_CM, 15.0)
    print(f"{'':34s}" + "".join(f"{f'{cm:.0f} cm':>10s}" for cm in stufen))
    vergleich = [("flach (Rev. 18)", flach)] + [(name, im_keil(n, g)) for name, g in keile]
    gr_ring = NAPF.ring(n, 30)
    if gr_ring["T"] is not None:
        vergleich.append(("Ring um den Napf 30° (Rev. 20)", um_napf(n, gr_ring)))
    for name, ant in vergleich:
        werte = []
        for cm in stufen:
            s_r = B_TH / np.linalg.norm(ref_r.feld(np.array([[0, 0, cm / 100]]))[0])
            werte.append(kennzahl(ant, zonen[0][1], s_r)[1])
        print(f"{name:34s}" + "".join(f"{w * 100:9.0f}%" for w in werte))
    print("11 cm: gemessen (27.11.2026). Zum Vergleich der Keil vor dem Napf (Rev. 23, 30°): 33 % bei 11 cm, 66 % bei 15 cm.")
    g = NAPF.keil(n)
    if g["ablage"] is not None:
        print(f"\n== Katze frisst von vorn, schräg oder von der Seite, Keil {g['grad']:.0f}°, Napf im Ring ==")
        print("Anteil mit Reserve >= 1: Nacken wie angenommen / Chip links im Nacken")
        print(f"{'':34s}" + "".join(f"{nm:>13s}" for nm, _ in richtungen))
        for name, ant in (("flach (Rev. 18)", flach), (f"Keil {g['grad']:.0f}°", im_keil(n, g))):
            teile = [f"{anteil_gedreht(ant, zonen[0][1], skal, w)*100:3.0f} / {anteil_gedreht(ant, zonen[4][1], skal, w)*100:3.0f} %"
                     for _, w in richtungen]
            print(f"{name:34s}" + "".join(f"{t:>13s}" for t in teile))


def vor_tor(n, g):
    """Runde Antenne senkrecht im Tor (Rev. 25), relativ zu Napfmitte und Napfboden: Achse in x (Laufrichtung)."""
    d = (NAPF.RUND_AUSSEN + NAPF.RUND_INNEN) / 2000
    x, _, z = g["antenne_mitte"]
    mitte = [(x - n["xb"]) / 1000, 0, (z - g["napf_boden"]) / 1000]
    return Antenne(kreis(mitte, [0, 1, 0], [0, 0, 1], d), windungen_kreis(d))


def teil8(n, r, skal, richtungen):
    print(f"\nTEIL 8: Tor vor dem Napf, runde Antenne senkrecht, Achse in Laufrichtung (cad/Napfstation, "
          f"Rev. {NAPF.REVISION}, SOCKEL = 'tor')")
    zonen = zonen_napf(r)
    d = (NAPF.RUND_AUSSEN + NAPF.RUND_INNEN) / 2000
    flach = ring(n, NAPF.rund(n))
    g0 = NAPF.tor(n)
    kopf(f"Runde Antenne Ø 131 im Tor, Ringebene {n['xb'] - g0['antenne_mitte'][0]:.0f} mm vor der Napfmitte, "
         "gleicher Strom wie die 97er", zonen)
    zeile("flach unter dem Sockel (Rev. 18)", flach, skal, zonen)
    hoehen = (85.0, 95.0, 105.0)
    tore = []
    for zc in sorted(set(hoehen) | {NAPF.TOR_MITTE_Z}):
        g = NAPF.tor(n, zc)
        tore.append((zc, g))
        zeile(f"Öffnung {g['oeffnung'][0]:.0f}-{g['oeffnung'][1]:.0f}, Antenne {g['antenne_zc']:.0f}" +
              (" *" if zc == NAPF.TOR_MITTE_Z else ""), vor_tor(n, g), skal, zonen)
    print("* = TOR_MITTE_Z. Öffnung von bis über dem Boden, Antenne: Mitte der Antenne über dem Boden (mm), sie liegt "
          "unten in der Nut auf.")
    ref_r = Antenne(kreis([0, 0, 0], [1, 0, 0], [0, 1, 0], d), windungen_kreis(d))
    print("\nMit der Freifeld-Reichweite der runden Antenne statt gleichem Strom, Anteil mit Reserve >= 1 (wie angenommen):")
    stufen = (8.0, RUND_HAENDLER_CM, 15.0)
    print(f"{'':34s}" + "".join(f"{f'{cm:.0f} cm':>10s}" for cm in stufen))
    vergleich = [("flach (Rev. 18)", flach)]
    gk = NAPF.keil(n, 30)
    if gk["ablage"] is not None:
        vergleich.append(("Keil 30° (Rev. 24)", im_keil(n, gk)))
    gr = NAPF.ring(n, 30)
    if gr["T"] is not None:
        vergleich.append(("Ring um den Napf 30° (Rev. 20)", um_napf(n, gr)))
    vergleich += [(f"Tor, Öffnung Mitte {zc:.0f}" + (" *" if zc == NAPF.TOR_MITTE_Z else ""), vor_tor(n, g))
                  for zc, g in tore]
    for name, ant in vergleich:
        werte = []
        for cm in stufen:
            s_r = B_TH / np.linalg.norm(ref_r.feld(np.array([[0, 0, cm / 100]]))[0])
            werte.append(kennzahl(ant, zonen[0][1], s_r)[1])
        print(f"{name:34s}" + "".join(f"{w * 100:9.0f}%" for w in werte))
    print("11 cm: gemessen (27.11.2026). Der Nacken liegt im Modell bis 16 cm über dem Napfboden, die Öffnung reicht nicht "
          "so hoch: Dort müsste die Katze den Kopf etwas senken.")
    print(f"\n== Katze frisst von vorn, schräg oder von der Seite, Tor (Öffnung Mitte {g0['zc']:.0f}) ==")
    print("Anteil mit Reserve >= 1: Nacken wie angenommen / Chip links im Nacken. Mit den Seitenwänden geht nur von vorn "
          "bis etwa 30°.")
    print(f"{'':34s}" + "".join(f"{nm:>13s}" for nm, _ in richtungen))
    for name, ant in (("flach (Rev. 18)", flach), ("Tor", vor_tor(n, g0))):
        teile = [f"{anteil_gedreht(ant, zonen[0][1], skal, w)*100:3.0f} / {anteil_gedreht(ant, zonen[4][1], skal, w)*100:3.0f} %"
                 for _, w in richtungen]
        print(f"{name:34s}" + "".join(f"{t:>13s}" for t in teile))


def in_wand(n, g):
    """97er senkrecht in der linken Seitenwand (Rev. 26), relativ zu Napfmitte und Napfboden: Ebene xz, Achse y."""
    x, y, z = g["antenne_mitte"]
    return Antenne(rechteck([(x - n["xb"]) / 1000, y / 1000, (z - n["napf_boden"]) / 1000], [1, 0, 0], [0, 0, 1], A, A), N)


def teil9(n, r, skal, richtungen):
    print(f"\nTEIL 9: 97er senkrecht in der linken Seitenwand (cad/Napfstation, Rev. {NAPF.REVISION}, SEITE_ANTENNE = '97')")
    zonen = zonen_napf(r)
    g0 = NAPF.seite(n)
    z_flach = (n["antenne_mitte_z"] - n["mulde_boden"]) / 1000
    flach = Antenne(rechteck([-NAPF.ANTENNE_VERSATZ / 1000, 0, z_flach], [1, 0, 0], [0, 1, 0], A, A), N)
    kopf(f"Spule {g0['antenne_mitte'][1]:.1f} mm neben der Mitte des Gangs, Mitte x vor der Napfmitte, Höhe über dem Boden",
         zonen)
    zeile("97er flach unter dem Napf (gebaut)", flach, skal, zonen)
    lagen = []
    for v in (0.0, 20.0, NAPF.SEITE_VERSATZ, 50.0):
        for zc in sorted({70.0, NAPF.SEITE_MITTE_Z}):
            g = NAPF.seite(n, v, zc)
            lagen.append((v, zc, g))
            stern = " *" if (v == NAPF.SEITE_VERSATZ and zc == NAPF.SEITE_MITTE_Z) else ""
            zeile(f"Wand, {v:.0f} vor, {g['antenne_zc']:.0f} hoch{stern}", in_wand(n, g), skal, zonen)
    print(f"* = SEITE_VERSATZ, SEITE_MITTE_Z. 0 vor: Spule in der alten Wandlänge neben dem Napf. Höhe: Mitte der Spule, sie "
          "liegt unten in der Nut auf.")
    print("\nMit der Freifeld-Reichweite der 97er, Anteil mit Reserve >= 1: Nacken wie angenommen / Chip links im Nacken")
    stufen = (11.0, 15.0, 18.0)
    print(f"{'':34s}" + "".join(f"{f'{cm:.0f} cm':>13s}" for cm in stufen))
    ref = Antenne(rechteck([0, 0, 0], [1, 0, 0], [0, 1, 0], A, A), N)
    skalen = [B_TH / np.linalg.norm(ref.feld(np.array([[0, 0, cm / 100]]))[0]) for cm in stufen]
    vergleich = [("97er flach (gebaut)", flach)] + [
        (f"Wand, {v:.0f} vor" + (" *" if v == NAPF.SEITE_VERSATZ else ""), in_wand(n, g))
        for v, zc, g in lagen if zc == NAPF.SEITE_MITTE_Z]
    for name, ant in vergleich:
        werte = [f"{kennzahl(ant, zonen[0][1], s)[1]*100:3.0f} / {kennzahl(ant, zonen[4][1], s)[1]*100:3.0f} %" for s in skalen]
        print(f"{name:34s}" + "".join(f"{w:>13s}" for w in werte))
    print("15 cm: bisher gemessene Reichweite der 97er (Angabe 20.11.2026, Messart nicht notiert). 18 cm: Händlerangabe WL-134.")
    wand = in_wand(n, g0)
    print("\n== Katze steht nicht mittig im Gang: Nackenmitte seitlich verschoben, Chip 3-6 cm links davon ==")
    print("Anteil mit Reserve >= 1 bei 11 / 15 cm. + = näher an der Wand mit der Antenne")
    print(f"{'':34s}" + "".join(f"{f'{dy:+.0f} cm':>11s}" for dy in (-4, -2, 0, 2, 4)))
    for name, ant in (("97er flach (gebaut)", flach), ("Wand *", wand)):
        werte = []
        for dy in (-0.04, -0.02, 0.0, 0.02, 0.04):
            P = nacken_napf(r, y=(0.03 + dy, 0.06 + dy))
            werte.append(f"{kennzahl(ant, P, skalen[0])[1]*100:.0f} / {kennzahl(ant, P, skalen[1])[1]*100:.0f}")
        print(f"{name:34s}" + "".join(f"{w:>11s}" for w in werte))
    print("\n== Katze frisst von vorn oder schräg, Antenne in der Wand (Reserve 1 wie oben) ==")
    print("Anteil mit Reserve >= 1: Nacken wie angenommen / Chip links im Nacken. li: Nacken dreht zur Wand mit der Antenne, "
          "re: von ihr weg. Mit den Seitenwänden geht nur von vorn bis etwa 30°.")
    print(f"{'':34s}" + "".join(f"{nm:>13s}" for nm, _ in richtungen[:5]))
    for name, ant in (("97er flach (gebaut)", flach), ("Wand *", wand)):
        teile = [f"{anteil_gedreht(ant, zonen[0][1], skal, w)*100:3.0f} / {anteil_gedreht(ant, zonen[4][1], skal, w)*100:3.0f} %"
                 for _, w in richtungen[:5]]
        print(f"{name:34s}" + "".join(f"{t:>13s}" for t in teile))



def in_wand_rund(n, g, rechts=False):
    """Runde Antenne senkrecht in der linken Seitenwand (Rev. 27), relativ zu Napfmitte und Napfboden: Ebene xz, Achse y.
    rechts: gespiegelt in die rechte Wand (nur zum Vergleich, so nicht gebaut)."""
    d = (NAPF.RUND_AUSSEN + NAPF.RUND_INNEN) / 2000
    x, y, z = g["antenne_mitte"]
    y = -y if rechts else y
    return Antenne(kreis([(x - n["xb"]) / 1000, y / 1000, (z - n["napf_boden"]) / 1000], [1, 0, 0], [0, 0, 1], d),
                   windungen_kreis(d))


def teil10(n, r):
    print(f"\nTEIL 10: runde Antenne Ø {NAPF.RUND_AUSSEN:.0f} in einer zweiten linken Seitenwand (cad/Napfstation, Rev. "
          f"{NAPF.REVISION}, SEITE_ANTENNE = 'rund')")
    zonen = zonen_napf(r)
    d = (NAPF.RUND_AUSSEN + NAPF.RUND_INNEN) / 2000
    ref_r = Antenne(kreis([0, 0, 0], [1, 0, 0], [0, 1, 0], d), windungen_kreis(d))
    ref_97 = Antenne(rechteck([0, 0, 0], [1, 0, 0], [0, 1, 0], A, A), N)
    s_r = lambda cm: B_TH / np.linalg.norm(ref_r.feld(np.array([[0, 0, cm / 100]]))[0])
    s_97 = lambda cm: B_TH / np.linalg.norm(ref_97.feld(np.array([[0, 0, cm / 100]]))[0])
    g0 = NAPF.seite_rund(n)
    spiel = g0["zc"] - g0["antenne_zc"]
    kopf(f"Reichweite der runden Antenne {RUND_HAENDLER_CM:.0f} cm (gemessen), Mitte x vor der Napfmitte, Höhe der "
         "Antennenmitte über dem Boden", zonen)
    for v in (20.0, 25.0, NAPF.SEITE_RUND_VERSATZ, 50.0):
        for za in (80.0, 88.0, 95.0):
            g = NAPF.seite_rund(n, v, za + spiel)
            stern = " *" if (v == NAPF.SEITE_RUND_VERSATZ and abs(g["zc"] - NAPF.SEITE_RUND_MITTE_Z) < 0.01) else ""
            zeile(f"{v:.0f} vor, {za:.0f} hoch, Wand {g['wand_h']:.0f}{stern}", in_wand_rund(n, g), s_r(RUND_HAENDLER_CM),
                  zonen)
    print("* = SEITE_RUND_VERSATZ, SEITE_RUND_MITTE_Z. Wand: Höhe der Wand (mm), die Antenne liegt unten in der Ringnut auf.")
    print("\nMit der eigenen Freifeld-Reichweite der jeweiligen Antenne, Anteil mit Reserve >= 1: Nacken wie angenommen / "
          "Chip links im Nacken")
    stufen = (8.0, RUND_HAENDLER_CM, 15.0)
    print(f"{'':34s}" + "".join(f"{f'{cm:.0f} cm':>13s}" for cm in stufen))
    zeilen = [("rund flach (Sockel_rund)", ring(n, NAPF.rund(n)), s_r),
              ("rund als Tor (Rev. 25)", vor_tor(n, NAPF.tor(n)), s_r),
              ("rund, linke Wand *", in_wand_rund(n, g0), s_r),
              ("rund, rechte Wand (nur Vergleich)", in_wand_rund(n, g0, rechts=True), s_r),
              ("97er, linke Wand (Rev. 26)", in_wand(n, NAPF.seite(n)), s_97)]
    for name, ant, s in zeilen:
        werte = [f"{kennzahl(ant, zonen[0][1], s(cm))[1]*100:3.0f} / {kennzahl(ant, zonen[4][1], s(cm))[1]*100:3.0f} %"
                 for cm in stufen]
        print(f"{name:34s}" + "".join(f"{w:>13s}" for w in werte))
    print(f"Runde Antenne: {RUND_HAENDLER_CM:.0f} cm gemessen (27.11.2026). 97er: 15 cm bisher gemessen (Messart nicht notiert).")
    print("\n== Katze steht nicht mittig im Gang: Nackenmitte seitlich verschoben, Chip 3-6 cm links davon ==")
    print("Anteil mit Reserve >= 1. + = näher an der linken Wand")
    print(f"{'':34s}" + "".join(f"{f'{dy:+.0f} cm':>8s}" for dy in (-4, -2, 0, 2, 4)))
    for name, ant, s in (("rund, linke Wand, 11 cm", in_wand_rund(n, g0), s_r(RUND_HAENDLER_CM)),
                         ("97er, linke Wand, 11 cm", in_wand(n, NAPF.seite(n)), s_97(11.0)),
                         ("97er, linke Wand, 15 cm", in_wand(n, NAPF.seite(n)), s_97(15.0))):
        werte = [kennzahl(ant, nacken_napf(r, y=(0.03 + dy, 0.06 + dy)), s)[1] * 100 for dy in (-0.04, -0.02, 0.0, 0.02, 0.04)]
        print(f"{name:34s}" + "".join(f"{w:7.0f}%" for w in werte))


if __name__ == "__main__":
    main()
