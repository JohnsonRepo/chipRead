"""laser.py – G-Code für die Teststation am Napf (Diodenlaser, GRBL 1.1, CNCjs).

Aufbau (Vorgabe 20.11.2026): Die Spule steht um 45° geneigt mit ihrer unteren Kante
in einem gelaserten Schlitz der Spanplatte. Ein gedruckter Einsatz hält sie, eine
gedruckte Abdeckung klemmt den Einsatz und ist oben glatt, mit Rand für die
Silikonmatte, darauf der Napf. Der Einsatz lässt sich drehen: Schlitz 1 (Mitte)
für „hohe Kante vorn“ (zur Katze), Schlitz 2 (vorn) für „hohe Kante hinten“.

Erzeugt im Ordner gcode/ neben diesem Skript:

  1_materialtest.nc       Reststück derselben Spanplatte: Felder bei verschiedener
                          Leistung, Geschwindigkeit und Zahl der Durchgänge
  2_passprobe.nc          Reststück: zwei kurze Schlitze (Sollmaß und 0,3 mm breiter),
                          die untere Spulenkante probehalber einstellen
  3_platte_markierung.nc  Platte: Mittelstriche, Ziffern 1 und 2 an den Schlitzen
  4_platte_schlitze.nc    Platte: Schlitz 1 und Schlitz 2
  teststation.svg         Vorschau im Maßstab 1:1

Die Geometrie der geneigten Spule (lage()) nutzt auch das Fusion-Skript
Teststation.py, damit Schlitze und Einsatz zusammenpassen.

Nur Standardbibliothek. Aufruf:  python3 cad/Teststation/laser.py

Maschine (Repo engraver): Nullpunkt G54 an der Innenecke des Anschlags vorn rechts,
X+ nach rechts, Y+ nach hinten, das Werkstück liegt bei X <= 0 und Y >= 0. Lasermodus
$32=1, $30=1000, M4 (Leistung folgt der Geschwindigkeit). Z0 = Fokus auf der
Oberfläche, eingestellt per Autofokus. Air Assist und Absaugung laufen von Hand.

Lage der Platte auf der Maschine: Vorderkante (Seite der Katze) rechts am Anschlag
(X = 0), die aus Sicht der Katze linke Kante vorn am Anschlag (Y = 0).
Plattenkoordinaten: u = Abstand von der Vorderkante (zum Napf hin), v = Abstand von
der linken Kante. Auf der Maschine: X = -u, Y = v.

Alle Werte für Leistung, Geschwindigkeit und Tiefe sind Startwerte, nicht gemessen.
Nach dem Materialtest TIEFE_JE_DURCHGANG, KERF, NUT_F und NUT_S eintragen und das
Skript neu laufen lassen.
"""
import math
import os

# --- Platte (Angabe 20.11.2026) -------------------------------------------------
PLATTE_L = 155.0          # entlang der Katze (u)
PLATTE_B = 135.0          # quer (v)
PLATTE_D = 25.0           # Dicke, für den Autofokus einlernen

# --- Spule (Antenne des ZC-134, Angabe 20.11.2026) ------------------------------
SPULE_AUSSEN = 100.0      # Kantenlänge außen
SPULE_INNEN = 97.0
SPULE_DICKE = 1.8         # quer zur Spulenebene
SPULE_BUENDEL = (SPULE_AUSSEN - SPULE_INNEN) / 2   # Breite der Wicklung in der Ebene
KIPPWINKEL = 45.0         # Vorgabe 20.11.2026

# --- Schlitz -------------------------------------------------------------------------
SCHLITZ_TIEFE = 1.5       # die untere Spulenkante sitzt so tief in der Platte
SCHLITZ_SPIEL = 0.25      # je Seite
SCHLITZ_UEBERLAENGE = 1.0 # je Ende über die Spule hinaus

# --- Einsatz (gedruckt, Teststation.py), bestimmt die Lage der Schlitze ----------------
EINSATZ_VORN = 1.0        # Abstand Einsatz - Plattenvorderkante
EINSATZ_VOR_SPULE = 4.0   # Einsatz reicht so weit vor die Spule
EINSATZ_HINTER_SPULE = 6.0  # und so weit hinter die untere Spulenkante

# --- Laser (Startwerte, ungeprüft) ------------------------------------------------
KERF = 0.15               # Breite einer gelaserten Linie
BAHNABSTAND = 0.12        # Abstand der Bahnen beim Ausräumen
TIEFE_JE_DURCHGANG = 0.3  # aus dem Materialtest
Z_NACHFUEHREN = True      # Fokus je Durchgang um TIEFE_JE_DURCHGANG absenken
NUT_F, NUT_S = 600, 1000  # mm/min, S von 1000
MARK_F, MARK_S = 3000, 300
EILGANG = 3000            # nur für die Zeitschätzung (G0)
RAND_FREI = 1.5           # kein Strahl näher an der Plattenkante (Anschlag)

# --- Materialtest ---------------------------------------------------------------------
TEST_F = (300, 600, 1200)          # Zeilen
TEST_S = (600, 800, 1000)          # Spalten
TEST_TIEFE = (2, 4, 6)             # Durchgänge, dritte Spalte bei TEST_TIEFE_FS
TEST_TIEFE_FS = (600, 1000)
TEST_FELD = (15.0, 4.0)            # Länge x Breite eines Feldes

HIER = os.path.dirname(os.path.abspath(__file__))
AUSGABE = os.path.join(HIER, "gcode")


# =============================================================================
# Geneigte Spule: Querschnitt in der u-z-Ebene (z = 0 ist die Plattenoberseite)
# =============================================================================

def _querschnitt(u0, z0, s, n):
    """Wicklung an der unteren Kante als Band entlang der Spulenebene: Viereck aus
    der unteren Außenkante (Mitte u0, z0), halbe Dicke je Seite, 200 mm lang."""
    h = SPULE_DICKE / 2
    a = (u0 - h * n[0], z0 - h * n[1])
    b = (u0 + h * n[0], z0 + h * n[1])
    return [a, b, (b[0] + 200 * s[0], b[1] + 200 * s[1]), (a[0] + 200 * s[0], a[1] + 200 * s[1])]


def _u_bereich_unter_null(poly):
    """u-Bereich des Polygons unterhalb von z = 0 (dort steckt die Spule im Schlitz)."""
    us = []
    for i in range(len(poly)):
        (u1, z1), (u2, z2) = poly[i], poly[(i + 1) % len(poly)]
        if z1 <= 0:
            us.append(u1)
        if (z1 < 0) != (z2 < 0):
            t = -z1 / (z2 - z1)
            us.append(u1 + t * (u2 - u1))
    return min(us), max(us)


def lage(richtung):
    """Lage von Spule, Schlitz und Einsatz für richtung "vorn" (hohe Kante zur Katze)
    oder "hinten" (hohe Kante zum Napfrand hinten). Alle Maße in mm, u ab Vorderkante."""
    w = math.radians(KIPPWINKEL)
    c, sn = math.cos(w), math.sin(w)
    h = SPULE_DICKE / 2
    # Berechnet für "vorn": die Spule steigt zur Katze (-u) an
    s, n = (-c, sn), (sn, c)
    z0 = -SCHLITZ_TIEFE + h * c                       # tiefster Punkt auf dem Schlitzgrund
    vorderste = SPULE_AUSSEN * c + h * sn             # obere Kante vor u0
    u0 = EINSATZ_VORN + EINSATZ_VOR_SPULE + vorderste
    e_vorn, e_hinten = EINSATZ_VORN, u0 + EINSATZ_HINTER_SPULE
    lo, hi = _u_bereich_unter_null(_querschnitt(u0, z0, s, n))
    lo, hi = lo - SCHLITZ_SPIEL, hi + SCHLITZ_SPIEL
    oben_z = z0 + SPULE_AUSSEN * sn + h * c
    oben_u = u0 - SPULE_AUSSEN * c
    spiegel = (lambda u: e_vorn + e_hinten - u) if richtung == "hinten" else (lambda u: u)
    if richtung == "hinten":
        s, n = (c, sn), (-sn, c)
        lo, hi = spiegel(hi), spiegel(lo)
    return dict(
        richtung=richtung, winkel=KIPPWINKEL, s=s, n=n,
        u0=spiegel(u0), z0=z0,                        # Mitte der unteren Außenkante
        schlitz=(lo, hi), schlitz_breite=hi - lo,
        oben_u=spiegel(oben_u), oben_z=oben_z,        # Mitte der oberen Außenkante
        hoechster_punkt=oben_z,
        einsatz=(e_vorn, e_hinten),                   # Fußabdruck des Einsatzes (für beide gleich)
        mitte_u=spiegel(u0 - SPULE_AUSSEN / 2 * c), mitte_z=z0 + SPULE_AUSSEN / 2 * sn,
    )


SCHLITZE = [("1", lage("vorn")), ("2", lage("hinten"))]   # Ziffer auf der Platte, Lage


# =============================================================================
# Bahnen als Listen von Punkten (u, v) in Plattenkoordinaten
# =============================================================================

def linie(u0, v0, u1, v1):
    return [(u0, v0), (u1, v1)]


def bahnen_streifen(u0, v0, u1, v1, breite):
    """Gerade Nut von (u0, v0) nach (u1, v1), Breite quer dazu, Bahnen im Zickzack.
    Die äußersten Bahnen liegen KERF/2 innerhalb der Nutkante."""
    lu, lv = u1 - u0, v1 - v0
    laenge = math.hypot(lu, lv)
    qu, qv = -lv / laenge, lu / laenge
    n = max(1, int(math.ceil((breite - KERF) / BAHNABSTAND)))
    bahnen = []
    for i in range(n + 1):
        d = -breite / 2 + KERF / 2 + (breite - KERF) * i / n
        a = (u0 + qu * d, v0 + qv * d)
        b = (u1 + qu * d, v1 + qv * d)
        bahnen.append([a, b] if i % 2 == 0 else [b, a])
    return bahnen


def schlitz_bahnen(lo, hi, v0, v1):
    """Schlitz zwischen u = lo und u = hi, von v0 bis v1."""
    um = (lo + hi) / 2
    return bahnen_streifen(um, v0, um, v1, hi - lo)


# Siebensegment-Ziffern für die Beschriftung (Höhe h)
SEGMENTE = {"a": ((0, 2), (1, 2)), "b": ((1, 2), (1, 1)), "c": ((1, 1), (1, 0)), "d": ((0, 0), (1, 0)),
            "e": ((0, 0), (0, 1)), "f": ((0, 1), (0, 2)), "g": ((0, 1), (1, 1))}
ZIFFERN = {"0": "abcdef", "1": "bc", "2": "abdeg", "3": "abcdg", "4": "bcfg", "5": "acdfg",
           "6": "acdefg", "7": "abc", "8": "abcdefg", "9": "abcdfg"}


def text(u, v, zeichen, h=4.0):
    """Ziffern, lesbar von vorn an der Maschine: Die Schrift läuft nach rechts (X+, also -u),
    (u, v) ist die linke untere Ecke des ersten Zeichens."""
    s, bahnen = h / 2, []
    for z in zeichen:
        for seg in ZIFFERN[z]:
            (a0, b0), (a1, b1) = SEGMENTE[seg]
            bahnen.append([(u - a0 * s, v + b0 * s), (u - a1 * s, v + b1 * s)])
        u -= s * 1.6
    return bahnen


def textbreite(zeichen, h=4.0):
    return (len(zeichen) - 1) * h / 2 * 1.6 + h / 2


# =============================================================================
# Platte
# =============================================================================

MV = PLATTE_B / 2
SCHLITZ_V = (MV - SPULE_AUSSEN / 2 - SCHLITZ_UEBERLAENGE, MV + SPULE_AUSSEN / 2 + SCHLITZ_UEBERLAENGE)


def platte_schlitze():
    bahnen = []
    for _, l in SCHLITZE:
        bahnen += schlitz_bahnen(l["schlitz"][0], l["schlitz"][1], *SCHLITZ_V)
    return bahnen


def platte_markierung():
    r = RAND_FREI
    vorn_bis = min(r + 5, SCHLITZE[1][1]["schlitz"][0] - 1.5)   # vorn nicht in Schlitz 2
    bahnen = [linie(r, MV, vorn_bis, MV), linie(PLATTE_L - r - 5, MV, PLATTE_L - r, MV)]   # Mittelstriche
    for ziffer, l in SCHLITZE:
        um = sum(l["schlitz"]) / 2
        # Ziffer links neben dem Schlitzende (v klein), mittig zum Schlitz
        bahnen += text(um + textbreite(ziffer) / 2, SCHLITZ_V[0] - 8, ziffer)
    return bahnen


def pruefe_platte():
    """Abstände prüfen, bevor G-Code entsteht."""
    fehler = []
    (_, l1), (_, l2) = SCHLITZE
    if l2["schlitz"][0] < 5:
        fehler.append("Schlitz 2 nur {:.1f} mm von der Vorderkante (mindestens 5 mm)".format(l2["schlitz"][0]))
    if l1["einsatz"][1] > PLATTE_L - 20:
        fehler.append("Einsatz reicht zu weit nach hinten")
    if SCHLITZ_V[0] < 10:
        fehler.append("Schlitz zu dicht an der Seitenkante")
    if l1["schlitz"][0] < l2["schlitz"][1] + 10:
        fehler.append("Schlitze zu dicht beieinander")
    if fehler:
        raise SystemExit("Platte passt nicht:\n  " + "\n  ".join(fehler))


# =============================================================================
# Materialtest und Passprobe (auf einem Reststück, gleiche Lage am Anschlag)
# =============================================================================

def materialtest():
    """Liefert [(Bahnen, F, S, Durchgänge, Beschreibung)]."""
    fl, fb = TEST_FELD
    jobs = []
    u0, v0 = 16.0, 8.0          # vorn 16 mm frei für die Zeilenbeschriftung
    du, dv = fl + 8, fb + 8
    beschriftung = []
    for i, f in enumerate(TEST_F):
        v = v0 + i * dv
        beschriftung += text(4 + textbreite(str(f // 100)), v, str(f // 100))
        for j, s in enumerate(TEST_S):
            u = u0 + j * du
            bahnen = bahnen_streifen(u, v + fb / 2, u + fl, v + fb / 2, fb)
            jobs.append((bahnen, f, s, 1, f"Feld F{f} S{s}, 1 Durchgang"))
    for j, s in enumerate(TEST_S):
        beschriftung += text(u0 + j * du + fl / 2 + textbreite(str(s // 10)) / 2, v0 + len(TEST_F) * dv, str(s // 10))
    u = u0 + len(TEST_S) * du + 4
    f, s = TEST_TIEFE_FS
    for i, n in enumerate(TEST_TIEFE):
        v = v0 + i * dv
        bahnen = bahnen_streifen(u, v + fb / 2, u + fl, v + fb / 2, fb)
        jobs.append((bahnen, f, s, n, f"Feld F{f} S{s}, {n} Durchgänge"))
        beschriftung += text(u + fl + 3 + textbreite(str(n)), v, str(n))
    jobs.insert(0, (beschriftung, MARK_F, MARK_S, 1, "Beschriftung"))
    return jobs


def passprobe():
    """Zwei 30 mm lange Schlitze: Sollbreite und 0,3 mm breiter, beschriftet 1 und 2."""
    b = SCHLITZE[0][1]["schlitz_breite"]
    bahnen, beschriftung = [], []
    for i, breite in enumerate((b, b + 0.3)):
        um = 12 + i * 15
        bahnen += schlitz_bahnen(um - breite / 2, um + breite / 2, 8, 38)
        beschriftung += text(um + textbreite(str(i + 1)) / 2, 42, str(i + 1))
    return [(beschriftung, MARK_F, MARK_S, 1, "Beschriftung"),
            (bahnen, NUT_F, NUT_S, durchgaenge(), "Schlitze in voller Tiefe")]


def durchgaenge():
    return max(1, int(math.ceil(SCHLITZ_TIEFE / TIEFE_JE_DURCHGANG - 1e-9)))


# =============================================================================
# G-Code
# =============================================================================

def gcode(name, jobs, hinweise):
    """jobs: [(Bahnen, F, S, Durchgänge, Beschreibung)]. Gibt (Text, Sekunden) zurück."""
    z = ["; ChipRead Teststation: " + name,
         "; erzeugt von cad/Teststation/laser.py, nicht von Hand ändern",
         "; Vorher: Homing, Werkstück an den Anschlag, Autofokus (Z0 = Oberfläche),",
         ";         Air Assist und Absaugung an, Schutzbrille, Makro Rahmen.",
         "; Nie unbeaufsichtigt lasern."]
    z += ["; " + h for h in hinweise]
    z += ["G21 G90 G54 G17", "M5 S0", "G0 Z0"]
    zeit, pos = 0.0, (0.0, 0.0)
    for bahnen, f, s, n, text_ in jobs:
        z.append(f"; --- {text_}: F{f} S{s}, {n} Durchgang/Durchgänge")
        for k in range(n):
            if n > 1:
                tiefe = k * TIEFE_JE_DURCHGANG if Z_NACHFUEHREN else 0.0
                z.append(f"; Durchgang {k + 1}/{n}" + (f", Fokus {tiefe:.2f} mm tiefer" if tiefe else ""))
                z.append(f"G0 Z{-tiefe:.3f}")
            z.append("M4 S0")
            for b in bahnen:
                (u, v) = b[0]
                z.append(f"G0 X{-u:.3f} Y{v:.3f}")
                zeit += math.hypot(u - pos[0], v - pos[1]) / EILGANG * 60
                z.append(f"G1 F{f} S{s}")
                for (u1, v1) in b[1:]:
                    z.append(f"G1 X{-u1:.3f} Y{v1:.3f}")
                    zeit += math.hypot(u1 - u, v1 - v) / f * 60
                    u, v = u1, v1
                pos = (u, v)
            z.append("M5 S0")
        z.append("G0 Z0")
    z += ["M5 S0", "G0 Z0", "G0 X0 Y0", "M2", ""]
    return "\n".join(z), zeit


def svg(teile):
    """teile: [(Titel, Breite, Höhe, [(Bahnen, Farbe, Strichbreite)])], untereinander 1:1."""
    rand, abstand = 10, 25
    breite = max(t[1] for t in teile) + 2 * rand
    hoehe = sum(t[2] + abstand for t in teile) + rand
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{breite}mm" height="{hoehe}mm" '
           f'viewBox="0 0 {breite} {hoehe}">',
           '<rect width="100%" height="100%" fill="white"/>']
    y0 = abstand
    for titel, b, h, ebenen in teile:
        out.append(f'<text x="{rand}" y="{y0 - 6}" font-family="sans-serif" font-size="5">{titel}</text>')
        out.append(f'<rect x="{rand}" y="{y0}" width="{b}" height="{h}" fill="#f3e6cf" stroke="black" stroke-width="0.3"/>')
        for bahnen, farbe, sw in ebenen:
            for bahn in bahnen:
                # Ansicht von oben wie auf der Maschine: X = -u nach rechts gespiegelt, Y nach hinten oben
                pts = " ".join(f"{rand + b - u:.2f},{y0 + h - v:.2f}" for u, v in bahn)
                out.append(f'<polyline points="{pts}" fill="none" stroke="{farbe}" stroke-width="{sw}"/>')
        y0 += h + abstand
    out.append("</svg>")
    return "\n".join(out)


def main():
    pruefe_platte()
    os.makedirs(AUSGABE, exist_ok=True)
    for alt in ("4_platte_nut.nc",):      # Datei des früheren Aufbaus (flache Ringnut)
        if os.path.exists(os.path.join(AUSGABE, alt)):
            os.remove(os.path.join(AUSGABE, alt))
    n = durchgaenge()
    schlitze = platte_schlitze()
    mark = platte_markierung()
    test = materialtest()
    probe = passprobe()
    (_, l1), (_, l2) = SCHLITZE

    dateien = [
        ("1_materialtest.nc", "Materialtest (Reststück, mind. 110 x 60 mm)", test,
         ["Felder 15 x 4 mm. Zeilen: F in 100 mm/min (3/6/12), Spalten: S in % (60/80/100).",
          f"Rechte Spalte: F{TEST_TIEFE_FS[0]} S{TEST_TIEFE_FS[1]} mit 2/4/6 Durchgängen, "
          f"Fokus je Durchgang {TIEFE_JE_DURCHGANG} mm tiefer.",
          "Messen: Tiefe (Tiefenmaß) und Breite jedes Feldes, Brandspuren notieren."]),
        ("2_passprobe.nc", "Passprobe (Reststück, mind. 45 x 50 mm)", probe,
         [f"Schlitz 1: Sollbreite {l1['schlitz_breite']:.2f} mm, Schlitz 2: 0,3 mm breiter, je {SCHLITZ_TIEFE} mm tief.",
          "Spulenkante unter 45° einstellen: Sie muss ohne Druck bis auf den Grund gehen."]),
        ("3_platte_markierung.nc", "Platte: Markierung", [(mark, MARK_F, MARK_S, 1, "Mittelstriche, Ziffern")],
         [f"Platte {PLATTE_L:.0f} x {PLATTE_B:.0f} x {PLATTE_D:.0f} mm, Vorderkante (Katze) rechts am Anschlag."]),
        ("4_platte_schlitze.nc", "Platte: Schlitze für die untere Spulenkante", [
            (schlitze, NUT_F, NUT_S, n, "Schlitz 1 und 2")],
         [f"Schlitze {l1['schlitz_breite']:.2f} mm breit, {SCHLITZ_TIEFE} mm tief: {n} Durchgänge zu "
          f"{TIEFE_JE_DURCHGANG} mm.",
          "Nach jedem Durchgang Glut prüfen. Zwischendurch pausieren ist erlaubt."]),
    ]
    print("Teststation, Laserdateien in", os.path.relpath(AUSGABE))
    for datei, name, jobs, hinweise in dateien:
        txt, sek = gcode(name, jobs, hinweise)
        with open(os.path.join(AUSGABE, datei), "w") as fh:
            fh.write(txt)
        print(f"  {datei:24s} {sek / 60:5.1f} min (geschätzt, ohne Beschleunigung)")

    teile = [
        ("Platte von oben, Lage wie auf der Maschine (Anschlag rechts unten), 1:1", PLATTE_L, PLATTE_B,
         [(schlitze, "#b04000", 0.12), (mark, "black", 0.3)]),
        ("Materialtest", 110, 60, [(sum((j[0] for j in test), []), "#b04000", 0.12)]),
        ("Passprobe", 45, 50, [(probe[0][0], "black", 0.3), (probe[1][0], "#b04000", 0.12)]),
    ]
    with open(os.path.join(AUSGABE, "teststation.svg"), "w") as fh:
        fh.write(svg(teile))

    print(f"\nSpule {KIPPWINKEL:.0f}° geneigt, Schlitze {l1['schlitz_breite']:.2f} mm breit, {SCHLITZ_TIEFE} mm tief, "
          f"v = {SCHLITZ_V[0]:.1f} bis {SCHLITZ_V[1]:.1f} mm")
    for ziffer, l in SCHLITZE:
        print(f"  Schlitz {ziffer} (hohe Kante {l['richtung']}): u = {l['schlitz'][0]:.2f} bis {l['schlitz'][1]:.2f} mm, "
              f"obere Spulenkante bei u = {l['oben_u']:.1f} mm, {l['oben_z']:.1f} mm über der Platte")
    print(f"  Einsatz: u = {l1['einsatz'][0]:.1f} bis {l1['einsatz'][1]:.1f} mm (beide Richtungen)")
    print(f"Auf der Maschine: X von {-PLATTE_L:.0f} bis 0, Y von 0 bis {PLATTE_B:.0f} mm")


if __name__ == "__main__":
    main()
