"""Druckteile der Testbox (Rev. 40) in einer 3MF für Bambu Studio, ohne Fusion.

Die Testbox ist die Elektronikbox für den Vortest mit dem jetzigen Aufbau (Akkuplatte
NP-F, Steckbrett mit ESP32-S3-DEV-KIT, A7670E-HAT, Lesemodul ZC-134 an der Napfspule,
Kamera OV7670), bis die Steuerplatine da ist. Sie steht vorn auf dem Dach der
Kastenfalle, wo später das Elektronikgehäuse sitzt (Kastenfalle.py, TESTBOX).

Baut das Modell wie pruefen.py mit dem Aufzeichner nach (Kastenfalle.py mit TESTBOX =
True ist die einzige Quelle der Maße), macht aus jedem Druckteil ein Netz (manifold3d,
Funktionen aus wickelrahmen_3mf.py), dreht es in Drucklage und setzt es auf Platten des
Bambu Lab A1 (256 × 256 mm). Ergebnis:

  druck/Testbox_Druckteile.3mf   Bambu-Studio-Projekt mit 4 Platten (PLATTEN):
                                 1 Gehäuse, 2 Deckel und Kamerahaube, 3 Klappe des
                                 Akkufachs, 4 beide Füße
  druck/Testbox_Platten.svg      Draufsicht der Platten zum Nachsehen

Drucklage (DREHUNG), keine Stützen:
  Gehaeuse_Elektronik     Boden auf dem Bett, oben offen, 109 mm hoch
  Deckel_Elektronik       flach
  Kamerahaube             Kopfplatte (die Seite am Gehäuse) auf dem Bett
  Klappe_Akkufach         Oberseite auf dem Bett, Schürze und Gelenkauge oben
  Fuss_Gehaeuse_*         Oberseite (Arm unter dem Gehäuse) auf dem Bett

Nur echte Drehungen, nie gespiegelt. Prüfungen: Netze geschlossen, an Stichproben
gleich dem Aufzeichner, Maße gleich der Hülle aus pruefen.py; in Drucklage nichts
flacher als 45° außer an den Stellen in AUSNAHMEN (waagerechte Löcher, Decken der
Sacklöcher, das Gelenkauge der Klappe am Bett); Schicht für Schicht (SCHICHT) keine
Fläche ohne Halt in der Schicht darunter außer dort (Brücken, Länge im Bericht); kein
Teil über den Plattenrand, keine zwei Teile näher als LUFT; danach die geschriebene
Datei wieder lesen.

Aufruf:  python3 testbox_3mf.py          (braucht: pip install manifold3d numpy)
Nach jeder Änderung an Gehäuse, Deckel, Klappe, Füßen oder Kamerahaube neu erzeugen.
Öffnen in Bambu Studio mit Datei > Projekt öffnen, dann bleiben die Platten erhalten.
Die Datei enthält keine Drucker- oder Filamenteinstellungen (PETG, besser ASA).
"""
import math
import os
import sys
from xml.sax.saxutils import escape

import numpy as np

import pruefen
import wickelrahmen_3mf as w3

mf = w3.mf

HIER = os.path.dirname(os.path.abspath(__file__))
AUSGABE = os.path.join(HIER, 'druck')
DATEI = 'Testbox_Druckteile.3mf'
VORSCHAU = 'Testbox_Platten.svg'

BETT = w3.BETT
RAND = 3.0              # das Gehäuse ist 250 mm lang: je Seite 3 mm bis zum Plattenrand
LUFT = w3.LUFT
SCHICHT = 0.2           # Schichthöhe für die Prüfung der Schichten (mm)

GERADE = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
GEDREHT = ((1, 0, 0), (0, -1, 0), (0, 0, -1))       # 180° um x: Oberseite aufs Bett

# Teil: (Drehung in Drucklage, Platte, Drehung auf der Platte um z in Grad, Kürzel)
DREHUNG = {
    'Gehaeuse_Elektronik': (GERADE, 0, 0, 'Gehäuse'),
    'Deckel_Elektronik': (GERADE, 1, 0, 'Deckel'),
    'Kamerahaube': (GEDREHT, 1, 0, 'Kamerahaube'),
    'Klappe_Akkufach': (GEDREHT, 2, 0, 'Klappe'),
    'Fuss_Gehaeuse_links': (GEDREHT, 3, 90, 'Fuß links'),
    'Fuss_Gehaeuse_rechts': (GEDREHT, 3, 90, 'Fuß rechts'),
}
# Platten: Name und Reihen von unten nach oben (Teile von links nach rechts)
PLATTEN = [
    ('Gehäuse', [['Gehaeuse_Elektronik']]),
    ('Deckel und Kamerahaube', [['Deckel_Elektronik'], ['Kamerahaube']]),
    ('Klappe', [['Klappe_Akkufach']]),
    ('Füße', [['Fuss_Gehaeuse_links', 'Fuss_Gehaeuse_rechts']]),
]
# Stellen, die in Drucklage überhängen oder überbrücken dürfen: Teil eines Namens der
# Schritte im Skript -> Grund (für den Bericht)
AUSNAHMEN = {
    'Scharnier_Bohrung': 'Loch Ø 3,2 für den Scharnierstift, waagerecht',
    'Scharnier_Klappe': 'Gelenkauge der Klappe liegt auf dem Bett, nur die untersten 1,2 mm',
    'Verschraubung_': 'Löcher der Kabelverschraubungen M12, waagerecht',
    'Loch_M6': 'Loch M6 für die Akkuplatte, waagerecht',
    'Schraube_Stirnbrett_': 'Löcher der Schrauben ins Stirnbrett, waagerecht',
    '_Senkung': 'Decke der Senkung im Fuß (Brücke um das Schraubenloch)',
    '_Schraube': 'Schraubenloch über der Senkung im Fuß',
    '_Einsatz_': 'Decke der Sacklöcher für die Gewindeeinsätze',
    'Kamerahaube_Halter_': 'erste Linie der geneigten Halteplatten, zwischen den Fachwänden',
}


def art(name):
    return name.split('_')[0]


def drucklage(name, k):
    """Gedreht, Unterseite auf z = 0, Mitte der Grundfläche im Nullpunkt; dazu die
    Abbildung von Modellpunkten (n × 3) in die Drucklage."""
    r = np.array(DREHUNG[name][0], dtype=float)
    assert abs(np.linalg.det(r) - 1) < 1e-9, name
    k = k.transform(np.hstack([r, np.zeros((3, 1))]))
    (x0, y0, z0, x1, y1, z1) = k.bounding_box()
    t = np.array([-(x0 + x1) / 2, -(y0 + y1) / 2, -z0])
    return k.translate(list(t)), lambda p: np.asarray(p, dtype=float) @ r.T + t


def ausnahme_quader(teil, abbildung):
    """Quader (lo, hi, Schlüssel) in Drucklage um die Schritte des Teils aus AUSNAHMEN."""
    out = []
    for op, form, name in teil.ops:
        schluessel = next((a for a in AUSNAHMEN if a in name), None)
        if schluessel is None:
            continue
        h = pruefen.huelle(form)
        ecken = abbildung([[x, y, z] for x in h['x'] for y in h['y'] for z in h['z']])
        out.append((ecken.min(axis=0) - 0.05, ecken.max(axis=0) + 0.05, schluessel))
    return out


def abstand(frei, halt):
    """Größter Abstand (mm) eines Punkts der Fläche frei zur Fläche halt: bei einer
    Brücke die halbe Spannweite, bei einem Überhang seine Breite."""
    lo, hi = 0.0, 200.0
    for _ in range(14):
        mitte = (lo + hi) / 2
        if (frei - halt.offset(mitte, mf.JoinType.Round)).area() < 1e-4:
            hi = mitte
        else:
            lo = mitte
    return hi


def schichten(k, quader):
    """Schicht für Schicht: Flächen ohne Halt in der Schicht darunter (mehr als 45°
    hinaus). Gibt (Fehler, {Ausnahme: größter Abstand zum Halt in mm}) zurück; Fehler
    sind Flächen außerhalb der Quader."""
    x0, y0, z0, x1, y1, z1 = k.bounding_box()
    fehler, laengen = [], {}
    vorher = None
    for j in range(int(round((z1 - z0) / SCHICHT))):
        z = z0 + (j + 0.5) * SCHICHT
        s = k.slice(z)
        if vorher is not None:
            frei = s - vorher.offset(SCHICHT + 0.02, mf.JoinType.Round)
            for teil in frei.decompose():
                if teil.area() < 0.05:
                    continue
                bx0, by0, bx1, by1 = teil.bounds()
                p = np.array([(bx0 + bx1) / 2, (by0 + by1) / 2, z])
                # die Schicht, die ein Loch schließt, liegt bis eine Schicht über seiner Hülle
                treffer = [a for lo, hi, a in quader if np.all(p >= lo - SCHICHT) and np.all(p <= hi + SCHICHT)]
                if treffer:
                    laenge = abstand(teil, vorher)
                    laengen[treffer[0]] = max(laengen.get(treffer[0], 0), laenge)
                else:
                    fehler.append((round(z, 2), round(teil.area(), 1),
                                   tuple(round(v, 1) for v in (bx0, by0, bx1, by1))))
        vorher = s
    return fehler, laengen


class Platte:
    def __init__(self, name):
        self.name, self.teile = name, []


def anordnen(netze):
    """Reihen je Platte, jede Reihe mittig, alle Reihen zusammen mittig auf der Platte."""
    platten = []
    for name, reihen in PLATTEN:
        p = Platte(name)
        lagen = [[w3.Lage(n, netze[n], DREHUNG[n][2]) for n in reihe] for reihe in reihen]
        hoehen = [max(l.t for l in reihe) for reihe in lagen]
        y = (BETT - sum(hoehen) - LUFT * (len(hoehen) - 1)) / 2
        for reihe, h in zip(lagen, hoehen):
            breite = sum(l.b for l in reihe) + LUFT * (len(reihe) - 1)
            x = (BETT - breite) / 2
            for l in reihe:
                p.teile.append((l, x + l.b / 2, y + h / 2))
                x += l.b + LUFT
            y += h + LUFT
        platten.append(p)
    return platten


def vorschau(platten, pfad, titel):
    """Draufsicht aller Platten als SVG (mm, y nach oben = nach hinten auf dem Bett)."""
    s = 1.6
    sp = 2
    zeilen = int(math.ceil(len(platten) / sp))
    feld = BETT * s + 60
    teile = ['<svg xmlns="http://www.w3.org/2000/svg" width="{:.0f}" height="{:.0f}" '
             'font-family="sans-serif" font-size="11">'.format(sp * feld + 20, zeilen * (feld + 30) + 40),
             '<rect width="100%" height="100%" fill="#fff"/>',
             '<text x="20" y="24" font-size="15">{} – Druckplatten Bambu Lab A1 '
             '(256 × 256 mm, Draufsicht, vorn = unten)</text>'.format(escape(titel))]
    farben = {'Gehaeuse': '#7fb3d5', 'Deckel': '#82e0aa', 'Kamerahaube': '#f7dc6f',
              'Klappe': '#c39bd3', 'Fuss': '#f0b27a'}
    for nr, p in enumerate(platten):
        ox = 20 + (nr % sp) * feld
        oy = 50 + (nr // sp) * (feld + 30)
        teile.append('<text x="{}" y="{}" font-size="13" font-weight="bold">Platte {}: {}</text>'
                     .format(ox, oy + 12, nr + 1, escape(p.name)))
        oy += 22
        teile.append('<rect x="{}" y="{}" width="{}" height="{}" fill="#f4f4f4" stroke="#444"/>'
                     .format(ox, oy, BETT * s, BETT * s))
        teile.append('<rect x="{}" y="{}" width="{}" height="{}" fill="none" stroke="#bbb" '
                     'stroke-dasharray="4 3"/>'.format(ox + RAND * s, oy + RAND * s,
                                                      (BETT - 2 * RAND) * s, (BETT - 2 * RAND) * s))
        for lage, cx, cy in p.teile:
            u = lage.umriss.translate([cx, cy])
            d = ''
            for poly in u.to_polygons():
                d += 'M' + ' L'.join('{:.1f},{:.1f}'.format(ox + x * s, oy + (BETT - y) * s)
                                     for x, y in poly) + ' Z '
            teile.append('<path d="{}" fill="{}" fill-rule="evenodd" stroke="#333" '
                         'stroke-width="0.6"/>'.format(d, farben[art(lage.name)]))
            kurz = '{} ({:.0f} mm hoch)'.format(DREHUNG[lage.name][3], lage.h)
            tx, ty, grad = w3.text_stelle(u, len(kurz))
            px, py = ox + tx * s, oy + (BETT - ty) * s
            teile.append('<text x="{0:.1f}" y="{1:.1f}" text-anchor="middle" '
                         'dominant-baseline="central" transform="rotate({2} {0:.1f} {1:.1f})">'
                         '{3}</text>'.format(px, py, grad, escape(kurz)))
        vol = sum(lage.k.volume() for lage, _, _ in p.teile) / 1000
        teile.append('<text x="{}" y="{}">{}</text>'.format(
            ox, oy + BETT * s + 16, escape('Volumen {:.0f} cm³ (massiv gerechnet)'.format(vol))))
    teile.append('</svg>')
    with open(pfad, 'w', encoding='utf-8') as f:
        f.write('\n'.join(teile))


def main():
    kf = pruefen.laden(True)
    ev, werte = pruefen.auswerter(kf)
    b = pruefen.modell(kf, ev)
    titel = 'Testbox Kastenfalle Rev. {}'.format(kf.REVISION)
    print('{}: Druckteile aus dem Modell (TESTBOX = True)'.format(titel))
    netze, brueckenlaengen = {}, {}
    for name in DREHUNG:
        teil = b.teile[name]
        k = w3.teil_netz(teil)
        w3.vergleichen(teil, k)
        lo, hi = pruefen.aabb(teil)
        bb = k.bounding_box()
        # Kreise sind Vielecke: Abweichung bis SEHNE, wenn ein Gelenkauge die Hülle bildet
        if max(max(abs(bb[i] - lo[m]), abs(bb[3 + i] - hi[m])) for i, m in enumerate('xyz')) > w3.SEHNE + 1e-3:
            sys.exit('{}: Maße weichen von der Hülle in pruefen.py ab'.format(name))
        p, abbildung = drucklage(name, k)
        quader = ausnahme_quader(teil, abbildung)
        u, erlaubt = w3.ueberhang(p, [(lo_, hi_) for lo_, hi_, _ in quader])
        if u > 0.01:
            sys.exit('{}: {:.1f} mm² hängen in Drucklage über'.format(name, u))
        fehler, laengen = schichten(p, quader)
        if fehler:
            for f in fehler[:10]:
                print('  ! Schicht {} mm: {} mm² ohne Halt bei {}'.format(*f))
            sys.exit('{}: {} Stellen ohne Halt in der Schicht darunter'.format(name, len(fehler)))
        for a, l in laengen.items():
            brueckenlaengen[a] = max(brueckenlaengen.get(a, 0), l)
        netze[name] = p
        x0, y0, z0, x1, y1, z1 = p.bounding_box()
        print('  {:22s} {:6.1f} × {:5.1f} × {:5.1f} mm, {:6.1f} cm³, {} Dreiecke{}'
              .format(name, x1 - x0, y1 - y0, z1 - z0, p.volume() / 1000, p.num_tri(),
                      ', {:.0f} mm² Ausnahmen'.format(erlaubt) if erlaubt > 0.01 else ''))
    print('Ausnahmen beim Überhang (weitester Punkt einer Schicht vom Halt in der Schicht darunter; '
          'bei einer Brücke die halbe Spannweite):')
    for a, grund in AUSNAHMEN.items():
        if a in brueckenlaengen:
            print('  {:24s} {:5.1f} mm  {}'.format(a, brueckenlaengen[a], grund))
    w3.RAND = RAND          # Prüfungen in wickelrahmen_3mf.py mit diesem Rand
    platten = anordnen(netze)
    w3.anordnung_pruefen(platten)
    os.makedirs(AUSGABE, exist_ok=True)
    pfad = os.path.join(AUSGABE, DATEI)
    objekte = w3.schreiben_3mf(pfad, platten, titel, 'Druckteile der Testbox für den Vortest, erzeugt mit '
                                                     'cad/Kastenfalle/testbox_3mf.py aus Kastenfalle.py')
    w3.lesen_pruefen(pfad, objekte, platten)
    vorschau(platten, os.path.join(AUSGABE, VORSCHAU), titel)
    print('Platten (Bambu Lab A1, {:.0f} × {:.0f} mm, {:.0f} mm Rand, {:.0f} mm Abstand):'
          .format(BETT, BETT, RAND, LUFT))
    gesamt = 0
    for nr, p in enumerate(platten):
        vol = sum(lage.k.volume() for lage, _, _ in p.teile) / 1000
        gesamt += vol
        hoch = max(lage.h for lage, _, _ in p.teile)
        print('  Platte {}: {} – {} Teile, {:.0f} cm³ Volumen, bis {:.1f} mm hoch'
              .format(nr + 1, p.name, len(p.teile), vol, hoch))
    print('  zusammen {:.0f} cm³ (massiv gerechnet; Filament und Zeit zeigt Bambu Studio nach dem '
          'Slicen)'.format(gesamt))
    print('geschrieben: {} ({:.0f} kB) und {}'.format(
        os.path.relpath(pfad, HIER), os.path.getsize(pfad) / 1024, os.path.join('druck', VORSCHAU)))


if __name__ == '__main__':
    main()
