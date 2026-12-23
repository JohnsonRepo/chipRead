"""Kastenfalle: Antenne am Futternapf statt am Eingang (Rev. 28, 04.12.2026).

Anlass: Der Test des Entwicklers (04.12.2026) zeigt, dass ein kurzer Durchgang
durch die Eingangsspule nicht immer für eine Lesung reicht. Am Napf frisst die
Katze einige Sekunden, der Leser hat dann viele Versuche. Dieses Skript
vergleicht, wo eine Antenne am Napf sitzen kann, und legt die Napfspule von
CAD Rev. 28 fest (außen um den Kasten, cad/Kastenfalle; seit Rev. 29 im
Wickelrahmen, seit Rev. 30 unten in einer Nut oben im Boden und oben in
Nuten in den Oberholmen).

Koordinaten wie im CAD-Modell der Kastenfalle, in mm:
  x = Länge, 0 = Innenseite Stirnbrett (Tür vorn), 750 = Innenseite Heckbrett
  y = Breite, 0 = Mitte, + = links (von der Tür aus gesehen)
  z = Höhe, 0 = Oberseite Boden

Annahmen:
- Alle Spulen haben dieselbe Induktivität wie die gemessene Eingangsspule
  (570 uH), dann bleibt der Schwingkreis der Steuerplatine (2,2 nF + 220 pF)
  gleich, es fließt etwa derselbe Strom, das Feld skaliert mit N.
- Lesegrenze: das Feld der gekauften Rahmenantenne (358 x 363 mm Drahtmitte)
  auf ihrer Achse in --reichweite cm (Standard 15). Der Entwickler hat mit ihr
  am Eingang gelesen, die Reichweite ist aber noch nicht gemessen.
- Nacken der fressenden Katze: 60 bis 160 mm vor der Napfmitte, 60 bis 140 mm
  hoch, Chip 0 bis 40 mm links der Mitte (links im Nacken), längs mit 20°
  Neigung (Kopf im Napf). Napfmitte 70 mm vor dem Heckbrett.
- Nacken beim Durchlaufen (nur Vergleich): 100 bis 200 mm hoch, 0 bis 40 mm
  links, Chip längs, waagerecht oder 30/45° gekippt (Kopf gesenkt).
- FDX-B: 128 Bit mit 134,2 kHz / 32 = 4194 Bit/s, ein Telegramm 30,5 ms. Wie
  viele Telegramme ein Leser braucht (Einschwingen, Prüfung auf zwei gleiche),
  ist nicht gemessen. Die Zeilen zur Verweildauer zeigen nur die Größenordnung.

Nicht modelliert: Metall (nur die Schrauben, siehe CAD-Bericht), Verstimmung
durch die lange Zuleitung, Störungen. Das Skript vergleicht Varianten, die
Reichweite kommt aus der Messung (docs/06, Schritt 23).

Aufruf:  python3 napfspule.py [--reichweite 15]
"""
import argparse

import numpy as np

import feldmodell as fm
from feldmodell import Antenne, rechteck

fm.L_ZIEL = 570e-6           # gemessene Eingangsspule (02.12.2026), Schwingkreis der Steuerplatine

MM = 1e-3
EY, EZ = [0, 1, 0], [0, 0, 1]

INNEN_L = 750                # Kastenfalle innen (mm)
NAPF_ABST = 70               # Napfmitte vor dem Heckbrett (mm)
NAPF_X = INNEN_L - NAPF_ABST

# Gekaufte Rahmenantenne (Drahtmitte), wie bis Rev. 27 im Stirnbrett
G_B, G_H, G_Z0 = 358, 363, -9.5

# Napfspule Rev. 30: Wickelrahmen um den Kasten, unten in der Nut oben im Boden, oben in
# den Nuten der Oberholme, Seiten in der Vertiefung. Drahtmitte (CAD: nw_yi/nw_oi/nw_ui
# + ns_w/2; Rev. 28 im Ring: 407 x 295, Mitte 125; Rev. 29: 406 x 294, Mitte 131;
# Rev. 30 bis 32: 346 x 253,5, seit Rev. 33 ist der Wickelraum 3 statt 2 mm tief; Rev. 33
# bis 40: 347 x 254,5, Rev. 41 23 mm breiter, Vorgabe des Entwicklers 17.12.2026: 370 x 254,5;
# seit Rev. 42 der gefrästen Seitenwandnut nach: 375 x 254,5)
NS_X = 575                   # Ebene zwischen den Lüftungsspalten bei 550 und 600 mm
NS_B, NS_H, NS_ZM = 375, 254.5, 115.25
NS_B_ALT = 347               # bis Rev. 40, zum Vergleich
# Zweiter Wickelrahmen zum Testen (15.12.2026): innen 30 statt 25 cm hoch, so breit wie
# der Rahmen der Falle (wickelrahmen_3mf.py --innen-h 300, seit Rev. 42 mit 18-mm-Holz
# 51 mm höher als der Rahmen der Falle). Passt nicht in die Falle (innen 25 cm hoch)
TEST_H = NS_H + 51
TEST_B = NS_B

TELEGRAMM_MS = 128 / (134.2e3 / 32) * 1e3


def rahmen(x, b, h, zm):
    """Rechteckspule senkrecht quer zur Falle, auf 570 uH gewickelt."""
    return Antenne(rechteck([x * MM, 0, zm * MM], EY, EZ, b * MM, h * MM),
                   fm.windungen_rechteck(b * MM, h * MM))


def gekauft(x):
    return rahmen(x, G_B, G_H, G_Z0 + G_H / 2)


def napfspule(x=NS_X):
    return rahmen(x, NS_B, NS_H, NS_ZM)


def schwelle(reichweite_cm):
    """Lesegrenze: Feld der gekauften Antenne auf ihrer Achse in reichweite_cm."""
    a = gekauft(0)
    return abs(a.feld(np.array([[reichweite_cm * 10 * MM, 0, (G_Z0 + G_H / 2) * MM]]))[0][0])


def nacken_fressen(napf_x=NAPF_X):
    return np.array([[(napf_x - d) * MM, y * MM, z * MM]
                     for d in range(60, 161, 20) for z in (60, 80, 100, 120, 140) for y in (0, 20, 40)])


def feld_laengs(ant, P, kipp=20):
    """Betrag des Felds längs des Chips (längs, um kipp Grad nach vorn unten geneigt)."""
    k = np.radians(kipp)
    return np.abs(ant.feld(P) @ np.array([np.cos(k), 0, -np.sin(k)]))


def anteil(ant, P, s, kipp=20):
    b = feld_laengs(ant, P, kipp)
    return 100 * np.mean(b >= s), b.min() / s, np.median(b) / s


def varianten():
    return [
        ('A  gekaufte Spule im Heckbrett, Napf 70 mm davor', gekauft(INNEN_L + 7), nacken_fressen()),
        ('A2 wie A, Napf 62 mm (dicht an der Wand)', gekauft(INNEN_L + 7), nacken_fressen(INNEN_L - 62)),
        ('B  Nische: Napf hinter dem Heckbrett, Kopf durch die Öffnung', gekauft(INNEN_L + 7),
         nacken_fressen(INNEN_L + 19 + 70)),
        ('C  Innenrahmen 300 x 230 vor dem Napf (neu gewickelt)', rahmen(570, 300, 230, 123), nacken_fressen()),
        ('M  Mittelbrett mit gekaufter Spule, 150 mm vor dem Heckbrett', gekauft(600), nacken_fressen()),
        ('D  Napfspule Rev. 42: Wickelrahmen um den Kasten bei x = {}'.format(NS_X), napfspule(), nacken_fressen()),
        ('D29 zum Vergleich Rev. 29 (406 x 294, Mitte 131)', rahmen(NS_X, 406, 294, 131), nacken_fressen()),
    ]


def durchlauf(reichweiten=(5, 7, 10, 15), kipps=(0, 30, 45), v_liste=(0.5, 1.0)):
    """Eingangsspule (bis Rev. 27): Weg längs x, auf dem das Feld längs des
    Chips über der Lesegrenze liegt (kürzester über die Nackenlagen), und
    Telegramme beim Durchlaufen. Gekippt = Kopf beim Hereinschnuppern gesenkt."""
    a = gekauft(0)
    xs = np.arange(-300, 301, 5)
    zeilen = ['Durchlaufen der Eingangsspule (bis Rev. 27): lesbarer Weg (kürzester über die Nackenlagen) '
              'und Telegramme bei {} m/s'.format(' / '.join('{:.1f}'.format(v) for v in v_liste))]
    for r in reichweiten:
        s = schwelle(r)
        teile = []
        for kipp in kipps:
            weg = min((feld_laengs(a, np.array([[x * MM, y * MM, z * MM] for x in xs]), kipp) >= s).sum() * 5
                      for z in (100, 150, 200) for y in (0, 20, 40))
            teile.append('Chip {:2d}°: {:3.0f} mm = {}'.format(
                kipp, weg, ' / '.join('{:4.1f}'.format(weg / v / TELEGRAMM_MS) for v in v_liste)))
        zeilen.append('  Reichweite {:2d} cm   '.format(r) + '   '.join(teile))
    zeilen.append('  Am Napf bei 3 s Fressen: {:.0f} Telegramme. Der kleine Chip (1,4 x 8 mm) hat deutlich '
                  'weniger Reichweite als der große.'.format(3000 / TELEGRAMM_MS))
    return zeilen


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--reichweite', type=float, default=15,
                    help='Reichweite der gekauften Rahmenantenne auf der Achse in cm (Standard 15, ungemessen)')
    arg = ap.parse_args()

    g = gekauft(0)
    zm = (G_Z0 + G_H / 2) * MM
    b0 = abs(g.feld(np.array([[0, 0, zm]]))[0][0])
    print('Gekaufte Rahmenantenne {} x {} mm, N = {:.1f} für 570 µH'.format(G_B, G_H, g.N))
    print('Feld auf der Achse relativ zur Mitte: ' + ', '.join(
        '{:.0f} cm {:.0f} %'.format(d, 100 * abs(g.feld(np.array([[d * 10 * MM, 0, zm]]))[0][0]) / b0)
        for d in (10, 15, 20)))
    print('Napfspule Rev. 42: {} x {} mm Drahtmitte, Mitte {} mm hoch, N = {:.1f} für 570 µH '
          '(mit dem LCR-Meter abgleichen)'.format(NS_B, NS_H, NS_ZM, napfspule().N))
    t, n = rahmen(0, TEST_B, TEST_H, 0), rahmen(0, NS_B, NS_H, 0)
    alt = rahmen(0, NS_B_ALT, NS_H, 0)
    achse = lambda a, d: abs(a.feld(np.array([[d * 10 * MM, 0.0, 0.0]]))[0][0])
    print('Bis Rev. 40 {} x {} mm, N = {:.1f}; Feld der Napfspule auf der Achse bei gleichem Strom relativ dazu: '
          .format(NS_B_ALT, NS_H, alt.N) + ', '.join(
              '{} {:.0f} %'.format('Mitte' if d == 0 else '{} cm'.format(d), 100 * achse(n, d) / achse(alt, d))
              for d in (0, 5, 10, 15, 20)))
    print('Testrahmen 30 cm (nicht in der Falle): {} x {} mm Drahtmitte, N = {:.1f} für 570 µH; '
          'Feld auf der Achse bei gleichem Strom relativ zur Napfspule: '.format(TEST_B, TEST_H, t.N) + ', '.join(
              '{} {:.0f} %'.format('Mitte' if d == 0 else '{} cm'.format(d), 100 * achse(t, d) / achse(n, d))
              for d in (0, 5, 10, 15, 20)))
    print()

    for r in sorted({10, 15, 20, arg.reichweite}):
        s = schwelle(r)
        print('Reichweite der gekauften Antenne {:g} cm: Anteil der Nackenlagen beim Fressen, die gelesen werden'
              .format(r))
        for name, ant, P in varianten():
            p, lo, med = anteil(ant, P, s)
            print('  {:<64} {:4.0f} %  (min {:.2f}, Median {:.2f} x Grenze, N = {:.0f})'.format(name, p, lo, med, ant.N))
        print()

    s = schwelle(arg.reichweite)
    print('Napfspule: Lage der Ebene (Napfmitte bei x = {}), Reichweite {:g} cm'.format(NAPF_X, arg.reichweite))
    for x in (525, 550, 575, 600, 625):
        p, lo, med = anteil(napfspule(x), nacken_fressen(), s)
        print('  x = {}: {:4.0f} %, min {:.2f}, Median {:.2f} x Grenze'.format(x, p, lo, med))
    print()

    print('Spule im Heckbrett (A): ab welcher Reichweite 90 % der Nackenlagen?')
    for name, ant, P in varianten()[:2]:
        for r in range(150, 401, 10):
            if anteil(ant, P, schwelle(r / 10))[0] >= 90:
                print('  {}: ab {:.0f} cm'.format(name, r / 10))
                break
        else:
            print('  {}: über 40 cm'.format(name))
    print('Nische (B): Napfmitte hinter der Spulenebene, Reichweite {:g} cm'.format(arg.reichweite))
    for hinter in (30, 50, 70, 90):
        p, lo, med = anteil(gekauft(INNEN_L + 7), nacken_fressen(INNEN_L + 7 + hinter), s)
        print('  {} mm: {:4.0f} %, Median {:.2f} x Grenze'.format(hinter, p, med))
    print()

    for z in durchlauf():
        print(z)
    print('(Telegramm FDX-B {:.1f} ms; wie viele der Leser braucht, ist nicht gemessen.)'.format(TELEGRAMM_MS))


if __name__ == '__main__':
    main()
