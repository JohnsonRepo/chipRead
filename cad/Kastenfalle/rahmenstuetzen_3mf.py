"""Zwei Stützen, die den Wickelrahmen der Napfspule hochkant halten, als 3MF für Bambu Studio.

Wofür (19.12.2026, docs/07 „Wicklung mit Epoxid überziehen“): Die Wicklung wird vor
dem Silikon mit 2K-Epoxid überzogen. Das Epoxid des Entwicklers fließt leicht, deshalb
steht der Rahmen samt Wickelbrett hochkant, die Seite, die dran ist, waagerecht oben;
nach jedem Durchgang um 90° drehen, vier Durchgänge. Die Stützen halten ihn dabei
aufrecht.

Form: Grundplatte D × L gegen Kippen, darauf ein Bock mit Schlitz für die Rahmenkante
(Rahmenstärke aus dem Modell plus SPIEL je Seite). Der Rahmen liegt mit den Rändern
seiner Kanalwände (an den Seitenschenkeln mit den Rippen) auf zwei Auflagen; in der
Mitte läuft ein Freistich unter dem Kanal, damit die Stütze das Epoxid der schon
überzogenen Seiten nicht berührt. Die Schlitzwände sind nur WAND hoch, so erreichen sie
das Wickelbrett nicht (es steht 0,6 mm über die Vorderseite des Rahmens). Gedruckt mit
der Grundplatte auf dem Bett, ohne Stützen.

Lage: die beiden Stützen je ABSTAND mm links und rechts der Mitte der unteren Seite.
Dort ist die Kante bei allen vier Seiten gerade (oben der Steg, an den Seiten die
Rippen), und rechts bleiben die Spulenenden frei.

Prüfungen (für den Rahmen der Falle und den 30-cm-Rahmen, --innen-h 300 in
wickelrahmen_3mf.py): Netz geschlossen, kein Überhang; für jede Seite und jede Stütze
liegt der Rahmen auf beiden Auflagen (Kontakt je Seite), dringt nirgends ein, der Kanal
liegt über dem Freistich, das Wickelbrett bleibt mindestens BRETT_LUFT mm von der
Stütze weg (beide Lagen des Bretts: bündig mit der Rück- oder der Vorderseite), die
Spulenenden mindestens 5 mm neben der Stütze. Danach die geschriebene Datei wieder lesen.

Aufruf:  python3 rahmenstuetzen_3mf.py      (braucht: pip install manifold3d numpy)
Ergebnis: druck/Rahmenstuetzen.3mf (eine Platte, zwei Stützen). Nach Änderungen an der
Rahmenstärke oder am Kanal neu erzeugen.
"""
import math
import os
import sys

import numpy as np

import pruefen
import wickelrahmen_3mf as w3

mf = w3.mf

HIER = os.path.dirname(os.path.abspath(__file__))
AUSGABE = os.path.join(HIER, 'druck')
DATEI = 'Rahmenstuetzen.3mf'

ANZAHL = 2
L = 40.0            # Länge längs der Rahmenkante
D = 120.0           # Tiefe quer zur Rahmenebene (gegen Kippen)
BODEN = 4.0         # Grundplatte
AUFLAGE = 10.0      # Auflage über dem Bett
WAND = 12.0         # Schlitzwände über der Auflage
WAND_OBEN = 4.0     # Schlitzwand oben stark, außen 45° bis zur Grundplatte
SPIEL = 0.4         # Schlitz je Seite weiter als der Rahmen
FREI = 1.5          # Freistich je Seite breiter als der Kanal
FREI_T = 2.0        # Freistich tief
FASE = 1.0          # Fase am Einlauf des Schlitzes
ABSTAND = 80.0      # Mitte jeder Stütze von der Mitte der unteren Seite
BRETT_LUFT = 1.0    # mindestens so weit bleibt das Wickelbrett von der Stütze
ENDEN_LUFT = 5.0    # mindestens so weit bleiben die Spulenenden neben der Stütze
KONTAKT_MIN = 3.0   # Auflage je Seite mindestens so breit (mm)


def masse(w):
    dicke = w['sr_x1'] - w['sr_x0']
    kanal = ((w['sr_kx0'] + w['sr_kx1']) / 2 - (w['sr_x0'] + w['sr_x1']) / 2, w['sr_kx1'] - w['sr_kx0'])
    if abs(kanal[0]) > 1e-6:
        sys.exit('Kanal liegt nicht in der Mitte der Rahmenstärke ({:+.2f} mm): Freistich anpassen'
                 .format(kanal[0]))
    return {'dicke': dicke, 'schlitz': dicke + 2 * SPIEL, 'kanal': kanal[1],
            'frei': kanal[1] + 2 * FREI}


def stuetze(m):
    """Netz in Drucklage: x längs der Rahmenkante, y quer zur Rahmenebene, z nach oben
    (zum Rahmen). Ein Profil in (y, z), längs x extrudiert."""
    s, f = m['schlitz'] / 2, m['frei'] / 2
    oben = AUFLAGE + WAND
    aussen = s + WAND_OBEN + (oben - BODEN)        # 45° von der Wand bis zur Grundplatte
    if aussen > D / 2:
        sys.exit('Bock breiter als die Grundplatte')
    rechts = [(D / 2, 0), (D / 2, BODEN), (aussen, BODEN), (s + WAND_OBEN, oben),
              (s + FASE, oben), (s, oben - FASE), (s, AUFLAGE), (f, AUFLAGE), (f, AUFLAGE - FREI_T)]
    links = [(-y, z) for y, z in reversed(rechts)]
    profil = rechts + links
    k = mf.Manifold.extrude(mf.CrossSection([profil]), L).translate([0, 0, -L / 2])
    # (u, v, w) des Profils -> (x, y, z) = (w, u, v)
    k = k.transform([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0]])
    if k.status() != mf.Error.NoError or k.is_empty():
        sys.exit('Stütze: Netz ungültig')
    return k


def rahmen_netz(b):
    teile = [t for n, t in b.teile.items() if n.startswith(('Wickelrahmen_vorn_', 'Wickelrahmen_hinten_'))]
    if len(teile) != 8:
        sys.exit('Wickelrahmen: {} statt 8 Ecken im Modell'.format(len(teile)))
    return mf.Manifold.batch_boolean([w3.teil_netz(t) for t in teile], mf.OpType.Add)


def bretter(kf, b, w):
    """Das Wickelbrett in beiden möglichen Lagen (bündig mit der Rück- oder Vorderseite
    des Rahmens), als Netze im Modell."""
    breit, hoch = kf.wickelbrett(b)
    dick = w['span_d']
    z0 = w['sr_fz0'] + 0.5
    out = []
    for x0 in (w['sr_x1'] - dick, w['sr_x0']):
        out.append(mf.Manifold.cube([dick, breit, hoch]).translate([x0, -breit / 2, z0]))
    return out


# Seiten des Rahmens: (Name, Achse längs, nach außen (Achse, Vorzeichen))
SEITEN = [('unten', 'y', ('z', -1)), ('oben', 'y', ('z', 1)),
          ('links', 'z', ('y', -1)), ('rechts', 'z', ('y', 1))]
ACHSE = {'x': 0, 'y': 1, 'z': 2}


def einheit(a, v=1.0):
    e = np.zeros(3)
    e[ACHSE[a]] = v
    return e


def setzen(k, laengs, aussen, mitte, rand, xm):
    """Stütze aus der Drucklage in das Modell: ihre Auflage (z = AUFLAGE, Mitte) auf den
    Rand des Rahmens bei mitte (längs), Schlitz quer zur Rahmenebene (Modell-x)."""
    e_l, e_q, e_n = einheit(laengs), einheit('x'), -einheit(aussen[0], aussen[1])
    r = np.column_stack([e_l, e_q, e_n])
    if np.linalg.det(r) < 0:        # die Stütze ist längs symmetrisch
        r[:, 0] *= -1
    p = np.zeros(3)
    p[ACHSE[laengs]] = mitte
    p[0] = xm
    p[ACHSE[aussen[0]]] = rand
    t = p - r @ np.array([0, 0, AUFLAGE])
    return k.transform(np.hstack([r, t[:, None]]))


def sitz_pruefen(kf, w, k, titel):
    b = pruefen.modell(kf, pruefen.auswerter(kf)[0])
    rahmen = rahmen_netz(b)
    bb = rahmen.bounding_box()
    lo, hi = np.array(bb[:3]), np.array(bb[3:])
    xm = (w['sr_x0'] + w['sr_x1']) / 2
    brett = bretter(kf, b, w)
    print('{}: Rahmen {:.1f} × {:.1f} × {:.1f} mm, Wickelbrett {:g} × {:g} × {:g} mm'.format(
        titel, *(hi - lo)[[1, 2, 0]], *kf.wickelbrett(b), w['span_d']))
    fehler = 0
    for seite, laengs, aussen in SEITEN:
        i_l, i_a = ACHSE[laengs], ACHSE[aussen[0]]
        mitte_s = (lo[i_l] + hi[i_l]) / 2
        zeile = []
        for c in (mitte_s - ABSTAND, mitte_s + ABSTAND):
            # Rand: äußerster Punkt des Rahmens im Bereich der Stütze
            q_lo, q_hi = lo.copy() - 1, hi.copy() + 1
            q_lo[i_l], q_hi[i_l] = c - L / 2, c + L / 2
            scheibe = rahmen ^ mf.Manifold.cube(list(q_hi - q_lo)).translate(list(q_lo))
            sb = scheibe.bounding_box()
            rand = sb[3 + i_a] if aussen[1] > 0 else sb[i_a]
            s = setzen(k, laengs, aussen, c, rand, xm)
            ein = (s ^ rahmen).volume()
            # Kontakt: die Stütze 0,05 mm in den Rahmen schieben, je Seite der Mitte
            tief = s.translate(list(-0.05 * einheit(aussen[0], aussen[1])))
            beruehrt = []
            for vz in (-1, 1):
                h_lo, h_hi = lo.copy() - 50, hi.copy() + 50
                if vz < 0:
                    h_hi[0] = xm
                else:
                    h_lo[0] = xm
                halb = mf.Manifold.cube(list(h_hi - h_lo)).translate(list(h_lo))
                beruehrt.append((tief ^ rahmen ^ halb).volume() / 0.05 / L)
            naeher = s.translate(list(-BRETT_LUFT * einheit(aussen[0], aussen[1])))
            am_brett = max((naeher ^ br).volume() for br in brett)
            text = '{:+.0f}: Rand {:.1f}, Auflage {:.1f}/{:.1f} mm'.format(c - mitte_s, rand, *beruehrt)
            if ein > 1e-3:
                text += ' ! dringt {:.2f} mm³ in den Rahmen'.format(ein)
                fehler += 1
            if min(beruehrt) < KONTAKT_MIN:
                text += ' ! liegt nicht auf beiden Auflagen'
                fehler += 1
            if am_brett > 1e-6:
                text += ' ! näher als {:g} mm am Wickelbrett'.format(BRETT_LUFT)
                fehler += 1
            if seite == 'rechts' and abs(c - w['sr_ende_z']) < L / 2 + ENDEN_LUFT:
                text += ' ! Spulenenden (z {:.0f}) unter der Stütze'.format(w['sr_ende_z'])
                fehler += 1
            zeile.append(text)
        print('  {:6s} {}'.format(seite, ' | '.join(zeile)))
    # Kanal über dem Freistich (aus den Maßen)
    m = masse(w)
    rest = (m['frei'] - m['kanal']) / 2
    print('  Kanal {:.1f} mm breit über dem Freistich {:.1f} × {:.1f} mm, je Seite {:.1f} mm Luft'
          .format(m['kanal'], m['frei'], FREI_T, rest))
    return fehler


def main():
    kf = pruefen.laden()
    ev, w = pruefen.auswerter(kf)
    m = masse(w)
    k = stuetze(m)
    u, _ = w3.ueberhang(k)
    if u > 0.01:
        sys.exit('Stütze: {:.1f} mm² hängen in Drucklage über'.format(u))
    x0, y0, z0, x1, y1, z1 = k.bounding_box()
    kipp = math.degrees(math.atan(2 * SPIEL / WAND))
    print('Rahmenstütze: {:.0f} × {:.0f} × {:.0f} mm, {:.1f} cm³, Schlitz {:.1f} mm für den Rahmen {:.1f} mm '
          '(neigt sich höchstens {:.1f}°), Wände {:g} mm über der Auflage'
          .format(x1 - x0, y1 - y0, z1 - z0, k.volume() / 1000, m['schlitz'], m['dicke'], kipp, WAND))
    fehler = sitz_pruefen(kf, w, k, 'Rahmen der Falle Rev. {}'.format(kf.REVISION))
    # 30-cm-Rahmen (Teststand): gleiche Stärke, längere Seitenschenkel
    kf30 = pruefen.laden()
    kf30.PARAMETER = [(e[0], '300 mm') + tuple(e[2:]) if e[0] == 'innen_h' else e for e in kf30.PARAMETER]
    _, w30 = pruefen.auswerter(kf30)
    if abs(w30['sr_x1'] - w30['sr_x0'] - m['dicke']) > 1e-6:
        sys.exit('30-cm-Rahmen ist anders stark')
    fehler += sitz_pruefen(kf30, w30, k, '30-cm-Rahmen (Teststand)')
    if fehler:
        sys.exit('{} Fehler beim Sitz des Rahmens in den Stützen'.format(fehler))

    platte = w3.Platte('Rahmenstützen')
    platte.teile = []
    abstand = L + 15
    for i in range(ANZAHL):
        lage = w3.Lage('Rahmenstuetze_{}'.format(i + 1), k, 0)
        platte.teile.append((lage, w3.BETT / 2 + (i - (ANZAHL - 1) / 2) * abstand, w3.BETT / 2))
    platten = [platte]
    w3.anordnung_pruefen(platten)
    os.makedirs(AUSGABE, exist_ok=True)
    pfad = os.path.join(AUSGABE, DATEI)
    titel = 'Rahmenstützen Wickelrahmen Rev. {}'.format(kf.REVISION)
    objekte = w3.schreiben_3mf(pfad, platten, titel,
                               'Zwei Stützen, die den Wickelrahmen beim Überziehen der Wicklung mit '
                               'Epoxid hochkant halten, erzeugt mit cad/Kastenfalle/rahmenstuetzen_3mf.py '
                               'aus Kastenfalle.py')
    w3.lesen_pruefen(pfad, objekte, platten)
    print('geschrieben: {} ({:.0f} kB), {} Stützen auf einer Platte, ohne Stützmaterial'
          .format(os.path.relpath(pfad, HIER), os.path.getsize(pfad) / 1024, ANZAHL))


if __name__ == '__main__':
    main()
