"""Abdeckungen der Lichtschranken T, A und B (6 Stück) als 3MF für Bambu Studio, ohne Fusion.

Jede Abdeckung sitzt außen vor einer Bohrung Ø 9 der Seitenwand (docs/07, „Abdeckungen
der Lichtschranken“) und ist zugleich das Röhrchen: Lichtkanal Ø 5 von der Wandseite,
dahinter die Fassung für die 5-mm-IR-LED bzw. den Fototransistor, dahinter der Raum für
Beinchen und Lötstellen. Seit Rev. 43 ist dieser Raum durch die Rückwand nach außen offen
(Öffnung 8 × 13 mm): Dort wird das Bauteil eingesetzt, danach wird er mit schwarzem,
neutral vernetzendem Silikon gefüllt. Bis Rev. 42 war er ganz geschlossen, das Bauteil kam nicht hinein.

Baut das Modell wie pruefen.py mit dem Aufzeichner nach (Kastenfalle.py ist die einzige
Quelle der Maße), macht aus jeder Abdeckung ein Netz (manifold3d, Funktionen aus
wickelrahmen_3mf.py und testbox_3mf.py), legt sie mit der Wandseite auf das Bett (dann
steht der Lichtkanal senkrecht und wird rund, die Öffnung zeigt nach oben) und setzt alle
sechs auf eine Platte des Bambu Lab A1. Links und rechts sind Spiegelbilder, nur gedreht,
nie gespiegelt. Ergebnis:

  druck/Lichtschranken_Abdeckungen.3mf   Bambu-Studio-Projekt, eine Platte, 6 Teile

Prüfungen: Netze geschlossen, an Stichproben gleich dem Aufzeichner, Maße gleich der Hülle
aus pruefen.py; in Drucklage nichts flacher als 45° außer den Kabelnuten auf der Wandseite
(AUSNAHMEN, 4 mm breit überbrückt); Schicht für Schicht keine Fläche ohne Halt außer dort;
das Bauteil (REF_LS_*) lässt sich von oben (außen) in die Fassung stecken; kein Teil über den
Plattenrand, keine zwei Teile näher als LUFT; danach die geschriebene Datei wieder lesen.

Aufruf:  python3 lichtschranken_3mf.py      (braucht: pip install manifold3d numpy)
Nach Änderungen an den Abdeckungen neu erzeugen. Öffnen in Bambu Studio mit Datei > Projekt
öffnen. Schwarzes PETG, keine Stützen. Die Datei enthält keine Drucker- oder
Filamenteinstellungen.
"""
import os
import sys

import numpy as np

import pruefen
import testbox_3mf as tb
import wickelrahmen_3mf as w3

HIER = os.path.dirname(os.path.abspath(__file__))
AUSGABE = os.path.join(HIER, 'druck')
DATEI = 'Lichtschranken_Abdeckungen.3mf'

# Drucklage: Wandseite (|y| klein) aufs Bett, Länge (z im Modell) längs der Platte.
# Zeilen = neue Achsen (x, y, z) aus den Modellachsen, Determinante +1.
DREHUNG = {
    'links': ((1, 0, 0), (0, 0, -1), (0, 1, 0)),      # neu z = +y
    'rechts': ((1, 0, 0), (0, 0, 1), (0, -1, 0)),     # neu z = -y
}
# Stellen, die in Drucklage überbrücken dürfen (Teil des Schrittnamens -> Grund)
AUSNAHMEN = {
    '_Kabel_hoch': 'Kabelnut der Strebe auf der Wandseite, 4 mm breit überbrückt',
    '_Kabel_quer': 'Kabelnut zum Steg (nur B) auf der Wandseite, 4 mm breit überbrückt',
}


def drucklage(teil, k, seite):
    r = np.array(DREHUNG[seite], dtype=float)
    assert abs(np.linalg.det(r) - 1) < 1e-9
    k = k.transform(np.hstack([r, np.zeros((3, 1))]))
    x0, y0, z0, x1, y1, z1 = k.bounding_box()
    t = np.array([-(x0 + x1) / 2, -(y0 + y1) / 2, -z0])
    return k.translate(list(t)), lambda p: np.asarray(p, dtype=float) @ r.T + t


def schichten(k, quader):
    """Wie schichten() in testbox_3mf.py, aber eine Fläche ohne Halt zählt nur dann als
    erlaubt, wenn sie ganz in den Quadern der Ausnahmen liegt (bei B bilden die beiden
    Kabelnuten ein L, dessen Mitte außerhalb beider Quader liegt)."""
    mf = w3.mf
    x0, y0, z0, x1, y1, z1 = k.bounding_box()
    fehler, laengen = [], {}
    vorher = None
    for j in range(int(round((z1 - z0) / tb.SCHICHT))):
        z = z0 + (j + 0.5) * tb.SCHICHT
        s = k.slice(z)
        if vorher is not None:
            treffer = [(lo, hi, a) for lo, hi, a in quader
                       if lo[2] - tb.SCHICHT <= z <= hi[2] + tb.SCHICHT]
            erlaubt = mf.CrossSection()
            for lo, hi, _ in treffer:
                erlaubt += mf.CrossSection.square([hi[0] - lo[0], hi[1] - lo[1]]).translate([lo[0], lo[1]])
            frei = s - vorher.offset(tb.SCHICHT + 0.02, mf.JoinType.Round)
            for teil in frei.decompose():
                if teil.area() < 0.05:
                    continue
                if treffer and (teil - erlaubt).area() < 0.05:
                    for lo, hi, a in treffer:
                        stueck = teil ^ mf.CrossSection.square([hi[0] - lo[0], hi[1] - lo[1]]).translate([lo[0], lo[1]])
                        if stueck.area() > 0.05:
                            laengen[a] = max(laengen.get(a, 0), tb.abstand(stueck, vorher))
                else:
                    bx0, by0, bx1, by1 = teil.bounds()
                    fehler.append((round(z, 2), round(teil.area(), 1),
                                   tuple(round(v, 1) for v in (bx0, by0, bx1, by1))))
        vorher = s
    return fehler, laengen


def einstecken(b, name, seite, k, abbildung):
    """Bauteil in Drucklage von oben in die Fassung schieben: Punkte des Bauteils dürfen auf
    dem Weg nach oben bis über die Abdeckung nicht im Netz liegen."""
    bt = b.teile['REF_LS_{}_{}'.format(name, seite)]
    lo, hi = pruefen.aabb(bt)
    pts = np.array([[p[m] for m in 'xyz'] for p in pruefen.raster(lo, hi, 0.5) if pruefen.im_teil(bt, p)])
    p = abbildung(pts)
    hoehe = k.bounding_box()[5]
    treffer = 0
    for dz in np.arange(0, hoehe - p[:, 2].min() + 1, 0.5):
        q = p + np.array([0, 0, dz])
        treffer += int(np.count_nonzero(np.asarray(k.winding_number(q)) != 0))
    return treffer, p[:, 2].min()


def main():
    kf = pruefen.laden(False)
    ev, werte = pruefen.auswerter(kf)
    b = pruefen.modell(kf, ev)
    titel = 'Abdeckungen Lichtschranken Kastenfalle Rev. {}'.format(kf.REVISION)
    print('{}: Druckteile aus dem Modell'.format(titel))
    tb.AUSNAHMEN = AUSNAHMEN        # für ausnahme_quader() aus testbox_3mf.py
    lagen, laengen = [], {}
    for name, _, _ in kf.LICHTSCHRANKEN:
        for seite in ('links', 'rechts'):
            tn = 'Abdeckung_LS_{}_{}'.format(name, seite)
            teil = b.teile[tn]
            k = w3.teil_netz(teil)
            w3.vergleichen(teil, k)
            lo, hi = pruefen.aabb(teil)
            bb = k.bounding_box()
            if max(max(abs(bb[i] - lo[m]), abs(bb[3 + i] - hi[m])) for i, m in enumerate('xyz')) > w3.SEHNE + 1e-3:
                sys.exit('{}: Maße weichen von der Hülle in pruefen.py ab'.format(tn))
            p, abbildung = drucklage(teil, k, seite)
            quader = tb.ausnahme_quader(teil, abbildung)
            u, erlaubt = w3.ueberhang(p, [(a, c) for a, c, _ in quader])
            if u > 0.01:
                sys.exit('{}: {:.1f} mm² hängen in Drucklage über'.format(tn, u))
            fehler, la = schichten(p, quader)
            if fehler:
                for f in fehler[:10]:
                    print('  ! Schicht {} mm: {} mm² ohne Halt bei {}'.format(*f))
                sys.exit('{}: {} Stellen ohne Halt in der Schicht darunter'.format(tn, len(fehler)))
            for a, l in la.items():
                laengen[a] = max(laengen.get(a, 0), l)
            treffer, unten = einstecken(b, name, seite, p, abbildung)
            if treffer:
                sys.exit('{}: Bauteil lässt sich nicht von oben einstecken ({} Treffer)'.format(tn, treffer))
            x0, y0, z0, x1, y1, z1 = p.bounding_box()
            print('  {:24s} {:5.1f} × {:5.1f} × {:4.1f} mm, {:5.1f} cm³, Bauteil von oben einsteckbar '
                  '(Spitze {:.1f} mm über dem Bett){}'.format(
                      tn, x1 - x0, y1 - y0, z1 - z0, p.volume() / 1000, unten,
                      ', {:.0f} mm² Brücken'.format(erlaubt) if erlaubt > 0.01 else ''))
            lagen.append(w3.Lage(tn, p, 0))
    print('Brücken (halbe Spannweite):')
    for a, grund in AUSNAHMEN.items():
        if a in laengen:
            print('  {:14s} {:4.1f} mm  {}'.format(a, laengen[a], grund))
    platte = tb.Platte('Abdeckungen Lichtschranken')
    breite = sum(l.b for l in lagen) + w3.LUFT * (len(lagen) - 1)
    x = (w3.BETT - breite) / 2
    for l in lagen:
        platte.teile.append((l, x + l.b / 2, w3.BETT / 2))
        x += l.b + w3.LUFT
    platten = [platte]
    w3.anordnung_pruefen(platten)
    os.makedirs(AUSGABE, exist_ok=True)
    pfad = os.path.join(AUSGABE, DATEI)
    objekte = w3.schreiben_3mf(pfad, platten, titel,
                               'Sechs Abdeckungen der Lichtschranken T, A und B (links und rechts), '
                               'Wandseite auf dem Bett, schwarzes PETG, erzeugt mit '
                               'cad/Kastenfalle/lichtschranken_3mf.py aus Kastenfalle.py')
    w3.lesen_pruefen(pfad, objekte, platten)
    vol = sum(l.k.volume() for l in lagen) / 1000
    print('geschrieben: {} ({:.0f} kB), 6 Teile auf einer Platte, {:.0f} cm³ massiv gerechnet, '
          'ohne Stützmaterial'.format(os.path.relpath(pfad, HIER), os.path.getsize(pfad) / 1024, vol))


if __name__ == '__main__':
    main()
