"""Wie weit muss die Elektronikbox von der Rechteckspule der Spulenhalterung weg?

Grobe Abschätzung (03.12.2026, Frage des Entwicklers), nur zum Vergleichen von
Abständen. Spule 360 x 362 mm senkrecht, Mitte 217 mm über dem Boden (wie in
der Spulenhalterung Rev. 5), auf 580 uH abgestimmt.

Zwei Wirkungen der Box:
1. Verstimmung: Akkuzellen (Stahlbecher), Akkuplatte und Platinen ziehen die
   Induktivität etwas herunter. Modell: alles in der Box als ideal leitende
   Kugel mit Radius r (Standard 3 cm, ungünstig groß), Mitte 6 cm über dem
   Boden. Delta L / L = mu0 * 2 pi r^3 * H^2 / L (H bei 1 A, 1 Windung),
   Resonanz verschiebt sich um Delta f / f = Delta L / (2 L).
2. Einkopplung von Störungen (Schaltregler, ESP32): Sie wirkt umgekehrt wie
   das Feld der Spule am Ort der Box (Reziprozität). Angegeben als Feld dort
   in Prozent der Spulenmitte.

Nicht modelliert: was die Elektronik tatsächlich abstrahlt, Ferromagnetismus
der Zellen, die Zuleitung (deren Kapazität verstimmt mehr als die Box).
Entscheidend ist die Messung (docs/06, Leitwände).

Aufruf:  python3 boxabstand.py [--radius 3]
"""
import sys

import numpy as np

from feldmodell import MU0, R_BUENDEL, rechteck, schleifen_feld

A, B = 0.360, 0.362          # Spule außen (m)
Z_MITTE = 0.217              # Spulenmitte über dem Boden (m)
Z_BOX = 0.06                 # Mitte des Box-Inhalts über dem Boden (m)


def spule():
    return rechteck([0, 0, Z_MITTE], [1, 0, 0], [0, 0, 1], A, B)


def l_eine_windung():
    r, d = R_BUENDEL, np.hypot(A, B)
    return MU0 / np.pi * (A * np.log(2 * A / r) + B * np.log(2 * B / r) - A * np.log((A + d) / B)
                          - B * np.log((B + d) / A) + 2 * d - 1.75 * (A + B))


def tabelle(radius):
    P = spule()
    L1 = l_eine_windung()
    b0 = np.linalg.norm(schleifen_feld(np.array([[0, 0, Z_MITTE]]), P)[0])
    zeilen = []
    for name, ort in (('neben dem Rahmen (in der Spulenebene)', lambda d: [A / 2 + d, 0, Z_BOX]),
                      ('vor oder hinter der Spule (auf dem Boden, mittig)', lambda d: [0, d, Z_BOX])):
        zeilen.append('Box {}, Abstand = Spulendraht bis Mitte des Inhalts:'.format(name))
        for d in (0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.40, 0.50):
            Bv = schleifen_feld(np.array([ort(d)]), P)[0]
            H = Bv / MU0
            dl = MU0 * 2 * np.pi * radius ** 3 * np.dot(H, H) / L1
            zeilen.append('  {:3.0f} cm: Verstimmung {:6.3f} %  ({:4.0f} Hz bei 134,2 kHz), Feld {:5.1f} % der Spulenmitte'
                          .format(d * 100, dl * 50, dl / 2 * 134200, np.linalg.norm(Bv) / b0 * 100))
    return zeilen


if __name__ == '__main__':
    r = 0.03
    if '--radius' in sys.argv:
        r = float(sys.argv[sys.argv.index('--radius') + 1]) / 100
    print('Box-Inhalt als leitende Kugel r = {:.0f} cm'.format(r * 100))
    print('\n'.join(tabelle(r)))
