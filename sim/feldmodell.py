"""Magnetfeldmodell für 134,2-kHz-Leserantennen in der Katzenfalle.

Grobes, quasistatisches Modell (Biot-Savart) zum *Vergleichen* von
Antennenpositionen. Es ersetzt keine Messung mit Test-Transpondern.

Koordinaten in Metern, Falle 82 x 37 x 37 cm:
  x = Länge 0..0.82  (Falltür bei x = 0, Köder/Napf hinten bei x = 0.82)
  y = Breite 0..0.37
  z = Höhe 0..0.37   (Boden bei z = 0)

Annahmen:
- Jede Antenne ist auf dieselbe Induktivität abgestimmt wie die
  Originalantenne des WL-134 (580 uH). Dann fließt ungefähr derselbe
  Spulenstrom, und das Feld skaliert mit der Windungszahl N.
- Kalibrierung: Originalantenne 97 x 97 mm liest einen 2 x 12-mm-Glaschip
  laut Händler auf der Achse in 18 cm. Die dort berechnete Feldstärke ist
  die Lesegrenze B_TH ("Feldreserve 1").
- Stahlgitter hinter einer Antenne = Spiegelstrom mit Faktor k
  (k = 1: ideal leitende Platte, ungünstigster Fall; k = 0: kein Gitter).
- Verstimmung der Antenne durch Metall ist NICHT modelliert; sie wird in
  der Praxis über die Resonanzkondensatoren des Moduls ausgeglichen.
"""
import numpy as np

MU0 = 4e-7 * np.pi
L_ZIEL = 580e-6       # Sollinduktivität WL-134-Antenne [H]
R_BUENDEL = 0.002     # Radius des Wickelbündels [m] für die Induktivitätsformeln


def seg_feld(P, A, B):
    """B-Feld eines geraden Leiterstücks A->B bei 1 A an den Punkten P (n, 3)."""
    r1 = P - A
    r2 = P - B
    n1 = np.linalg.norm(r1, axis=-1)
    n2 = np.linalg.norm(r2, axis=-1)
    kreuz = np.cross(r1, r2)
    skalar = np.sum(r1 * r2, axis=-1)
    nenner = n1 * n2 * (n1 * n2 + skalar)
    nenner = np.where(np.abs(nenner) < 1e-18, np.inf, nenner)
    f = MU0 / (4 * np.pi) * (n1 + n2) / nenner
    return kreuz * f[..., None]


def schleifen_feld(P, punkte):
    """B-Feld einer geschlossenen Polygonschleife (1 Windung, 1 A)."""
    B = np.zeros_like(P)
    for i in range(len(punkte)):
        B += seg_feld(P, punkte[i], punkte[(i + 1) % len(punkte)])
    return B


def rechteck(mitte, u, v, a, b):
    """Rechteckschleife: Mittelpunkt, Achsen u (Kante a) und v (Kante b)."""
    c, u, v = (np.asarray(x, float) for x in (mitte, u, v))
    return np.array([c - u*a/2 - v*b/2, c + u*a/2 - v*b/2,
                     c + u*a/2 + v*b/2, c - u*a/2 + v*b/2])


def kreis(mitte, u, v, d, n=72):
    """Kreisschleife mit Durchmesser d in der Ebene (u, v)."""
    c, u, v = (np.asarray(x, float) for x in (mitte, u, v))
    t = np.linspace(0, 2*np.pi, n, endpoint=False)
    return np.array([c + d/2*(np.cos(w)*u + np.sin(w)*v) for w in t])


def windungen_quadrat(a):
    L1 = 2*MU0*a/np.pi*(np.log(a/R_BUENDEL) - 0.774)
    return np.sqrt(L_ZIEL/L1)


def windungen_rechteck(a, b):
    """Grover-Näherung für eine Rechteckspule."""
    r = R_BUENDEL
    d = np.hypot(a, b)
    L1 = MU0/np.pi*(a*np.log(2*a/r) + b*np.log(2*b/r) - a*np.log((a+d)/b)
                    - b*np.log((b+d)/a) + 2*d - 1.75*(a+b))
    return np.sqrt(L_ZIEL/L1)


def windungen_kreis(d):
    R = d/2
    L1 = MU0*R*(np.log(8*R/R_BUENDEL) - 2)
    return np.sqrt(L_ZIEL/L1)


class Antenne:
    def __init__(self, punkte, N, spiegel=None, k=0.0):
        """spiegel = (Achse 0/1/2, Koordinate der Gitterebene), k = Gitterwirkung."""
        self.punkte, self.N, self.spiegel, self.k = punkte, N, spiegel, k

    def feld(self, P):
        B = schleifen_feld(P, self.punkte)
        if self.spiegel is not None and self.k > 0:
            achse, c = self.spiegel
            bild = self.punkte.copy()
            bild[:, achse] = 2*c - bild[:, achse]
            # Gespiegelte Punkte behalten den Umlaufsinn -> umkehren = Gegenstrom
            B += self.k * schleifen_feld(P, bild[::-1])
        return B * self.N


# Lesegrenze aus der Händlerangabe (97 x 97 mm, 18 cm auf der Achse)
N_97 = windungen_quadrat(0.097)
_ref = Antenne(rechteck([0, 0, 0], [1, 0, 0], [0, 1, 0], 0.097, 0.097), N_97)
B_TH = np.linalg.norm(_ref.feld(np.array([[0, 0, 0.18]]))[0])


def selbsttest():
    # 1) Kreisschleife gegen die analytische Formel auf der Achse
    k = kreis([0, 0, 0], [1, 0, 0], [0, 1, 0], 0.2, n=400)
    z = 0.1
    Bn = schleifen_feld(np.array([[0, 0, z]]), k)[0][2]
    Ba = MU0*0.1**2/(2*(0.1**2 + z**2)**1.5)
    assert abs(Bn/Ba - 1) < 1e-3, Bn/Ba
    # 2) Ideal leitendes Gitter: Normalkomponente an der Gitterebene = 0
    a = Antenne(rechteck([0.4, 0.185, 0.34], [1, 0, 0], [0, 1, 0], 0.097, 0.097),
                1, spiegel=(2, 0.37), k=1.0)
    P = np.array([[0.4 + dx, 0.185, 0.37] for dx in (0, 0.03, 0.06, 0.1)])
    assert np.allclose(a.feld(P)[:, 2], 0, atol=1e-12)
    return True


if __name__ == "__main__":
    selbsttest()
    print("Selbsttest ok")
    print(f"Windungen 97x97 mm: {N_97:.0f}")
    for d in (0.10, 0.15, 0.16, 0.18, 0.20, 0.24):
        print(f"Windungen Kreis d={d*100:.0f} cm: {windungen_kreis(d):.0f}")
