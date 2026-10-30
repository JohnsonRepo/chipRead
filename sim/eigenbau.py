"""Antennenvarianten für eine Eigenbau-Falle ohne Stahlgitter.

Holzrahmen, Seiten aus Plexiglas oder Polycarbonat: Ohne Gitter darf die
Spule um den ganzen Fallenkörper laufen. Verglichen werden:
  Ring 16 cm um den Napf    wie bei der Vereinsfalle, nur ohne Gitter
  Rahmenspule               alle Windungen in einem Rahmen, 20 cm vor der Rückwand
  3 Rahmen in Reihe         Windungen gebündelt auf drei Rahmen verteilt
  Zylinderspule 30 cm       Windungen gleichmäßig über den hinteren Teil verteilt
  Zylinderspule lang        von 15 cm hinter der Tür bis 10 cm vor der Rückwand
  Seitenpaar                je eine Spule an beiden Seitenwänden in Reihe, Feld quer

Ausgabe je Variante (Feldreserve wie in vergleich.py):
  Fressen Med / Min  Nacken beim Fressen (Ring: Nacken im Ring)
  Kipp               größte Neigung des Chips gegen die Längsachse, die beim
                     Fressen überall noch gelesen wird (ca.)
  Laufen >=2         Anteil der Laufbahnen, auf denen irgendwo Reserve >= 2 erreicht wird
  Sitzen >=1 / >=2   Nacken irgendwo in der geschlossenen Falle (8–22 cm hoch)
  quer               Chip quer zur Falle: Anteil Sitzpositionen / Laufbahnen mit Reserve >= 1

Kalibrierung wie in feldmodell.py (WL-134-Händlerangabe). Mit --antenne und
--reichweite gilt stattdessen eine Messung aus der Testbox, siehe kalibrierung.py.

Aufruf:  python3 eigenbau.py                              (Falle 82 x 37 x 37 cm)
         python3 eigenbau.py --falle 82x30x30             (Innenmaße in cm)
         python3 eigenbau.py --antenne 97x97 --reichweite 15
         python3 eigenbau.py --induktivitaet 600          (Windungen für andere Induktivität)
"""
import argparse
import numpy as np
from feldmodell import (Antenne, Spulenkette, rechteck, kreis, windungen_rechteck, windungen_kreis,
                        windungen_zylinder, gegeninduktivitaet, B_TH, L_ZIEL)
from vergleich import raster, reserve, E_T, E_H
from kalibrierung import originalantenne, feld

E_X = np.array([1.0, 0, 0])
E_Y = np.array([0, 1.0, 0])
RAND = 0.01      # Spule liegt 1 cm außerhalb der Innenmaße (Wand)


def zonen(lx, ly, lz):
    """Nackenpositionen, relativ zur Rückwand wie in vergleich.py."""
    yc, oben = ly/2, min(0.24, lz - 0.05)
    return dict(fress=raster((lx - 0.22, lx - 0.15), (yc - 0.05, yc + 0.05), (0.09, 0.16)),
                ring=raster((lx - 0.20, lx - 0.12), (yc - 0.04, yc + 0.04), (0.07, 0.14)),
                lauf=raster((0.05, lx - 0.18), (yc - 0.07, yc + 0.07), (0.17, oben), (60, 9, 6)),
                sitz=raster((0.10, lx - 0.10), (yc - 0.08, yc + 0.08), (0.08, min(0.22, oben)), (30, 7, 6)))


def rahmen(x, ly, lz):
    """Rechteckschleife um den Querschnitt an der Stelle x."""
    return rechteck([x, ly/2, lz/2], [0, 1, 0], [0, 0, 1], ly + 2*RAND, lz + 2*RAND)


def rahmen_in_reihe(xs, ly, lz):
    """Gleich viele Windungen je Rahmen, alle in Reihe: L = n² (Σ L1 + Σ M)."""
    a, b = ly + 2*RAND, lz + 2*RAND
    L1 = L_ZIEL/windungen_rechteck(a, b)**2
    M = sum(gegeninduktivitaet(rahmen(xi, ly, lz), rahmen(xj, ly, lz))
            for i, xi in enumerate(xs) for j, xj in enumerate(xs) if i != j)
    n = np.sqrt(L_ZIEL/(len(xs)*L1 + M))
    return Spulenkette([Antenne(rahmen(x, ly, lz), n) for x in xs]), n


def zylinder(x0, x1, ly, lz):
    """Gleichmäßig verteilte Wicklung, für das Feld in Teilschleifen zerlegt."""
    N = windungen_zylinder(ly + 2*RAND, lz + 2*RAND, x1 - x0)
    k = max(8, int((x1 - x0)/0.04))
    return Spulenkette([Antenne(rahmen(x, ly, lz), N/k) for x in np.linspace(x0, x1, k)]), N


def seitenpaar(x0, x1, ly, lz):
    """Spulen an beiden Seitenwänden, in Reihe, Felder addieren sich quer zur Falle."""
    lang, hoch = x1 - x0, lz - 0.05
    li = rechteck([(x0 + x1)/2, -RAND, lz/2], [1, 0, 0], [0, 0, 1], lang, hoch)
    re = rechteck([(x0 + x1)/2, ly + RAND, lz/2], [1, 0, 0], [0, 0, 1], lang, hoch)
    L1 = L_ZIEL/windungen_rechteck(lang, hoch)**2
    n = np.sqrt(L_ZIEL/(2*L1 + 2*gegeninduktivitaet(li, re)))
    return Spulenkette([Antenne(li, n), Antenne(re, n)]), n


def varianten(lx, ly, lz):
    """(Name, Antenne, Feldzone beim Fressen, Wicklungsangabe bei 580 µH)."""
    umfang = 2*(ly + lz + 4*RAND)
    out = []
    d = 0.16
    ring = Antenne(kreis([lx - 0.14, ly/2, 0.10], [0, 1, 0], [0, 0, 1], d), windungen_kreis(d))
    out.append(("Ring 16 cm um den Napf", ring, "ring", (windungen_kreis(d), None, windungen_kreis(d)*np.pi*d)))
    N = windungen_rechteck(ly + 2*RAND, lz + 2*RAND)
    out.append(("Rahmenspule", Antenne(rahmen(lx - 0.20, ly, lz), N), "fress", (N, None, N*umfang)))
    kette, n = rahmen_in_reihe(np.linspace(0.20, lx - 0.12, 3), ly, lz)
    out.append(("3 Rahmen in Reihe", kette, "fress", (n, 3, 3*n*umfang)))
    for name, x0, x1 in (("Zylinderspule 30 cm", lx - 0.42, lx - 0.12),
                         (f"Zylinderspule {(lx - 0.25)*100:.0f} cm", 0.15, lx - 0.10)):
        kette, N = zylinder(x0, x1, ly, lz)
        out.append((name, kette, "fress", (N, x1 - x0, N*umfang)))
    kette, n = seitenpaar(lx - 0.50, lx - 0.10, ly, lz)
    out.append(("Seitenpaar (Feld quer)", kette, "fress", (n, 2, 2*n*2*(0.40 + lz - 0.05))))
    return out


def tabelle(lx, ly, lz, f, skal):
    z = zonen(lx, ly, lz)
    print(f"\n== Eigenbau-Falle {lx*100:.0f} x {ly*100:.0f} x {lz*100:.0f} cm (innen), ohne Gitter ==")
    print(f"{'Variante':26s} {'Fressen Med':>11s} {'Min':>5s} {'Kipp':>5s} | {'Laufen>=2':>9s} | "
          f"{'Sitzen>=1':>9s} {'>=2':>5s} | {'quer: Sitzen':>12s} {'Laufen':>6s}")
    wicklung = []
    for name, ant, fz, (N, art, draht) in varianten(lx, ly, lz):
        P, _ = z[fz]
        rf = f*np.maximum(reserve([ant], P, E_T), reserve([ant], P, E_H))
        Pl, form = z["lauf"]
        rl = f*reserve([ant], Pl, E_X).reshape(form).max(axis=0)
        rly = f*reserve([ant], Pl, E_Y).reshape(form).max(axis=0)
        Ps, _ = z["sitz"]
        rs, rsy = f*reserve([ant], Ps, E_X), f*reserve([ant], Ps, E_Y)
        kipp = f"{np.degrees(np.arccos(1/rf.min())):4.0f}°" if rf.min() > 1 else "    –"
        print(f"{name:26s} {np.median(rf):11.2f} {rf.min():5.2f} {kipp} | {(rl >= 2).mean()*100:8.0f}% | "
              f"{(rs >= 1).mean()*100:8.0f}% {(rs >= 2).mean()*100:4.0f}% | "
              f"{(rsy >= 1).mean()*100:11.0f}% {(rly >= 1).mean()*100:5.0f}%")
        N *= skal
        if art is None:
            wicklung.append(f"{name}: {N:.0f} Windungen, Draht ca. {draht*skal:.0f} m")
        elif art in (2, 3):
            wicklung.append(f"{name}: je {N:.0f} Windungen auf {art} Spulen, Draht ca. {draht*skal:.0f} m")
        else:
            wicklung.append(f"{name}: {N:.0f} Windungen, Abstand ca. {art/N*1000:.0f} mm, "
                            f"Draht ca. {draht*skal:.0f} m")
    print(f"\n-- Wicklung für {L_ZIEL*skal**2*1e6:.0f} µH (mit LCR-Meter abgleichen) --")
    print("\n".join(wicklung))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--falle", default="82x37x37", help="Innenmaße L x B x H in cm")
    p.add_argument("--antenne", default="97x97", help="Originalantenne des Moduls in mm (mit --reichweite)")
    p.add_argument("--reichweite", type=float, help="in der Testbox gemessene Reichweite in cm")
    p.add_argument("--induktivitaet", type=float, help="Induktivität der Originalantenne in µH")
    arg = p.parse_args()
    lx, ly, lz = (float(w)/100 for w in arg.falle.lower().split("x"))
    f = 1.0
    if arg.reichweite:
        a, b = (float(w)/1000 for w in arg.antenne.lower().split("x"))
        f = B_TH/feld(originalantenne(a, b), arg.reichweite/100)[0]
        print(f"Kalibrierung: Antenne {arg.antenne} mm, Reichweite {arg.reichweite:.1f} cm (Faktor {f:.3f})")
    else:
        print("Kalibrierung: WL-134-Händlerangabe (2 x 12-mm-Chip in 18 cm mit 97 x 97 mm)")
    skal = np.sqrt(arg.induktivitaet*1e-6/L_ZIEL) if arg.induktivitaet else 1.0
    tabelle(lx, ly, lz, f, skal)
