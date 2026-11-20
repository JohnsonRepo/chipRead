"""laser.py – G-Code für die Teststation am Napf (Diodenlaser, GRBL 1.1, CNCjs).

Erzeugt im Ordner gcode/ neben diesem Skript:

  1_materialtest.nc      Reststück derselben Spanplatte: Nut-Felder bei verschiedener
                         Leistung, Geschwindigkeit und Zahl der Durchgänge
  2_passprobe.nc         Reststück: Umriss der Spule als Linie (Spule auflegen) und
                         eine Ecke der Nut in voller Tiefe (Spule einlegen)
  3_platte_markierung.nc Platte: Napfkreis, Mittelstriche, Vorbohrungen für die
                         Passstifte der Keile
  4_platte_nut.nc        Platte: Nut für die Antenne und Zuleitungsnut
  teststation.svg        Vorschau im Maßstab 1:1 (Platte und Materialtest)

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

# --- Napf (Angabe 20.11.2026: Ø 13 cm, 3 cm hoch) -------------------------------
NAPF_D = 130.0
NAPF_RAND_HINTEN = 2.0    # Abstand Napf - Hinterkante der Platte
NAPF_U = PLATTE_L - NAPF_RAND_HINTEN - NAPF_D / 2      # Napfmitte = 88 mm

# --- Spule (Antenne des ZC-134, Angabe 20.11.2026) ------------------------------
SPULE_AUSSEN = 100.0
SPULE_INNEN = 97.0
SPULE_DICKE = 1.8
SPULE_ECKRADIUS = 4.0     # Außenradius der Ecken: ANNAHME, an der Spule messen
SPULE_VORN = 10.0         # Abstand Spulenaußenkante - Plattenvorderkante

# --- Nut ---------------------------------------------------------------------------
NUT_SPIEL = 0.25          # je Seite
NUT_TIEFE = 2.0           # Spule 1,8 mm, oben 0,2 mm für Klebeband oder Deckel
ZULEITUNG_U = 98.0        # wo die Zuleitung die Spule verlässt (u der Nutmitte): MESSEN
ZULEITUNG_KANTE = "rechts"  # Plattenkante, an der die Zuleitung austritt: "links"/"rechts"
ZULEITUNG_B = 3.0         # Breite der Zuleitungsnut

# --- Passstifte der Keile -------------------------------------------------------------
STIFT_U = 17.0            # zwischen Nut (endet bei 11,75) und Napfrand (23)
STIFT_V_ABSTAND = 70.0    # Mitte zu Mitte, symmetrisch zur Mittellinie
STIFT_BOHRUNG = 5.0       # Bohrer, die Vorbohrung ist nur ein Körner

# --- Laser (Startwerte, ungeprüft) ------------------------------------------------
KERF = 0.15               # Breite einer gelaserten Linie
BAHNABSTAND = 0.12        # Abstand der Bahnen beim Ausräumen
TIEFE_JE_DURCHGANG = 0.3  # aus dem Materialtest
Z_NACHFUEHREN = True      # Fokus je Durchgang um TIEFE_JE_DURCHGANG absenken
NUT_F, NUT_S = 600, 1000  # mm/min, S von 1000
MARK_F, MARK_S = 3000, 300
KOERNER_F, KOERNER_S, KOERNER_DURCHGAENGE = 300, 1000, 4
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
# Geometrie: Bahnen als Listen von Punkten (u, v) in Plattenkoordinaten
# =============================================================================

def rundes_rechteck(mu, mv, a, b, r, schritt=0.5):
    """Geschlossener Umriss: Mitte (mu, mv), Seiten a x b, Eckradius r (0 = scharf)."""
    r = max(0.0, min(r, a / 2, b / 2))
    hu, hv = a / 2 - r, b / 2 - r
    pkt = []
    for cu, cv, w0 in ((hu, -hv, -90), (hu, hv, 0), (-hu, hv, 90), (-hu, -hv, 180)):
        n = max(1, int(math.ceil(r * math.pi / 2 / schritt))) if r > 0 else 1
        for i in range(n + 1):
            w = math.radians(w0 + 90 * i / n)
            pkt.append((mu + cu + r * math.cos(w), mv + cv + r * math.sin(w)))
    pkt.append(pkt[0])
    return pkt


def kreis(mu, mv, d, schritt=0.5):
    n = max(12, int(math.ceil(math.pi * d / schritt)))
    return [(mu + d / 2 * math.cos(2 * math.pi * i / n), mv + d / 2 * math.sin(2 * math.pi * i / n))
            for i in range(n + 1)]


def linie(u0, v0, u1, v1):
    return [(u0, v0), (u1, v1)]


def bahnen_ringnut(mu, mv, seite_mitte, r_mitte, breite):
    """Ringnut mit rundem Rechteck als Mittellinie: konzentrische Bahnen von innen nach außen.
    Die äußersten Bahnen liegen KERF/2 innerhalb der Nutkante."""
    d0 = -breite / 2 + KERF / 2
    n = max(1, int(math.ceil((breite - KERF) / BAHNABSTAND)))
    bahnen = []
    for i in range(n + 1):
        d = d0 + (breite - KERF) * i / n
        bahnen.append(rundes_rechteck(mu, mv, seite_mitte + 2 * d, seite_mitte + 2 * d, r_mitte + d))
    return bahnen


def bahnen_streifen(u0, v0, u1, v1, breite):
    """Gerade Nut von (u0, v0) nach (u1, v1), Breite quer dazu, Bahnen im Zickzack."""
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


def spirale(mu, mv, d, abstand=0.12):
    """Gefüllter Kreis (Körner für die Bohrung)."""
    pkt, r, w = [], 0.0, 0.0
    while r < d / 2 - KERF / 2:
        pkt.append((mu + r * math.cos(w), mv + r * math.sin(w)))
        w += 0.3
        r = abstand * w / (2 * math.pi)
    return [pkt]


# Siebensegment-Ziffern für die Beschriftung des Materialtests (Höhe h)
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
ANT_MU = SPULE_VORN + SPULE_AUSSEN / 2
SEITE_MITTE = (SPULE_AUSSEN + SPULE_INNEN) / 2
R_MITTE = SPULE_ECKRADIUS - (SPULE_AUSSEN - SPULE_INNEN) / 4
NUT_B = (SPULE_AUSSEN - SPULE_INNEN) / 2 + 2 * NUT_SPIEL
STIFTE = [(STIFT_U, MV - STIFT_V_ABSTAND / 2), (STIFT_U, MV + STIFT_V_ABSTAND / 2)]


def platte_nut():
    bahnen = bahnen_ringnut(ANT_MU, MV, SEITE_MITTE, R_MITTE, NUT_B)
    v_spule = MV + SPULE_AUSSEN / 2 if ZULEITUNG_KANTE == "rechts" else MV - SPULE_AUSSEN / 2
    # Die Nut endet 0,3 mm vor der Kante: An der linken Kante liegt der Anschlag, und ein
    # Strahl über die Kante hinaus träfe ihn. Den Rest mit dem Cutter abstechen.
    v_kante = PLATTE_B - 0.3 if ZULEITUNG_KANTE == "rechts" else 0.3
    v_start = v_spule - math.copysign(NUT_B, v_kante - v_spule)   # beginnt in der Ringnut
    bahnen += bahnen_streifen(ZULEITUNG_U, v_start, ZULEITUNG_U, v_kante, ZULEITUNG_B)
    return bahnen


def platte_markierung():
    bahnen = [kreis(NAPF_U, MV, NAPF_D + 1.0)]
    bahnen += [linie(RAND_FREI, MV, RAND_FREI + 5, MV),               # Mittelstriche an den Kanten
               linie(PLATTE_L - RAND_FREI - 5, MV, PLATTE_L - RAND_FREI, MV)]
    for su, sv in STIFTE:
        bahnen += [linie(su - 4, sv, su + 4, sv), linie(su, sv - 4, su, sv + 4)]
    bahnen += [linie(NAPF_U - 5, MV, NAPF_U + 5, MV), linie(NAPF_U, MV - 5, NAPF_U, MV + 5)]
    return bahnen


def platte_koerner():
    bahnen = []
    for su, sv in STIFTE:
        bahnen += spirale(su, sv, 1.5)
    return bahnen


def pruefe_platte():
    """Abstände prüfen, bevor G-Code entsteht."""
    nut_vorn = SPULE_VORN - NUT_SPIEL
    nut_innen_vorn = SPULE_VORN + (SPULE_AUSSEN - SPULE_INNEN) / 2 + NUT_SPIEL
    nut_hinten = SPULE_VORN + SPULE_AUSSEN + NUT_SPIEL
    napf_vorn = NAPF_U - NAPF_D / 2
    fehler = []
    if nut_vorn < 5:
        fehler.append(f"Nut nur {nut_vorn:.1f} mm von der Vorderkante (mindestens 5 mm)")
    if (PLATTE_B - SPULE_AUSSEN) / 2 - NUT_SPIEL < 5:
        fehler.append("Nut zu dicht an den Seitenkanten")
    if nut_hinten > PLATTE_L - 5:
        fehler.append("Nut zu dicht an der Hinterkante")
    if STIFT_U - STIFT_BOHRUNG / 2 - nut_innen_vorn < 2:
        fehler.append(f"Passstift zu dicht an der Nut ({STIFT_U - STIFT_BOHRUNG / 2 - nut_innen_vorn:.1f} mm)")
    if STIFT_U + STIFT_BOHRUNG / 2 > napf_vorn - 2:
        fehler.append("Passstift unter dem Napf")
    if abs(STIFT_V_ABSTAND / 2) + STIFT_BOHRUNG / 2 > SPULE_INNEN / 2 - NUT_SPIEL - 2:
        fehler.append("Passstift trifft die seitliche Nut")
    if not SPULE_VORN + 15 < ZULEITUNG_U < SPULE_VORN + SPULE_AUSSEN - 5:
        fehler.append("Zuleitung nicht an der Seite der Spule")
    if R_MITTE < 0:
        fehler.append("Eckradius kleiner als die halbe Wickelbreite")
    if fehler:
        raise SystemExit("Platte passt nicht:\n  " + "\n  ".join(fehler))
    return dict(nut_vorn=nut_vorn, nut_innen_vorn=nut_innen_vorn, napf_vorn=napf_vorn,
                antenne_vor_napf=NAPF_U - ANT_MU)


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
    """Umriss der Spule als Linie (Mittellinie der Wicklung) und eine Nut-Ecke in voller Tiefe."""
    mu, mv = 8 + SPULE_AUSSEN / 2, 8 + SPULE_AUSSEN / 2
    umriss = [rundes_rechteck(mu, mv, SPULE_AUSSEN, SPULE_AUSSEN, SPULE_ECKRADIUS),
              rundes_rechteck(mu, mv, SPULE_INNEN, SPULE_INNEN, max(0.0, SPULE_ECKRADIUS - 1.5))]
    # Ecke: Ringnut, auf eine Ecke von 35 x 35 mm beschnitten
    ecke = []
    grenze = mu + SEITE_MITTE / 2 - 35, mv + SEITE_MITTE / 2 - 35
    for b in bahnen_ringnut(mu, mv, SEITE_MITTE, R_MITTE, NUT_B):
        stueck = []
        for p in b:
            if p[0] >= grenze[0] and p[1] >= grenze[1]:
                stueck.append(p)
            elif stueck:
                ecke.append(stueck)
                stueck = []
        if stueck:
            ecke.append(stueck)
    return [(umriss, MARK_F, MARK_S, 1, "Umriss der Spule (außen und innen)"),
            (ecke, NUT_F, NUT_S, durchgaenge(), "Nut-Ecke in voller Tiefe")]


def durchgaenge():
    return max(1, int(math.ceil(NUT_TIEFE / TIEFE_JE_DURCHGANG - 1e-9)))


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
    masse = pruefe_platte()
    os.makedirs(AUSGABE, exist_ok=True)
    n = durchgaenge()
    nut = platte_nut()
    mark = platte_markierung()
    koerner = platte_koerner()
    test = materialtest()
    probe = passprobe()

    dateien = [
        ("1_materialtest.nc", "Materialtest (Reststück, mind. 110 x 60 mm)", test,
         ["Felder 15 x 4 mm. Zeilen: F in 100 mm/min (3/6/12), Spalten: S in % (60/80/100).",
          f"Rechte Spalte: F{TEST_TIEFE_FS[0]} S{TEST_TIEFE_FS[1]} mit 2/4/6 Durchgängen, "
          f"Fokus je Durchgang {TIEFE_JE_DURCHGANG} mm tiefer.",
          "Messen: Tiefe (Tiefenmaß) und Breite jedes Feldes, Brandspuren notieren."]),
        ("2_passprobe.nc", "Passprobe (Reststück, mind. 120 x 120 mm)", probe,
         ["Spule auf den Umriss legen: Passen Außenmaß und Ecken?",
          "Ecke der Nut in voller Tiefe: Spule einlegen, sie muss ohne Druck bündig liegen."]),
        ("3_platte_markierung.nc", "Platte: Markierung und Körner", [
            (mark, MARK_F, MARK_S, 1, "Napfkreis, Mittelstriche, Kreuze"),
            (koerner, KOERNER_F, KOERNER_S, KOERNER_DURCHGAENGE, "Körner für die Passstifte")],
         [f"Platte {PLATTE_L:.0f} x {PLATTE_B:.0f} x {PLATTE_D:.0f} mm, Vorderkante (Katze) rechts am Anschlag.",
          f"Danach Passstiftlöcher Ø {STIFT_BOHRUNG:.0f} mm, 12 mm tief, an den Körnern bohren."]),
        ("4_platte_nut.nc", "Platte: Nut für die Antenne", [
            (nut, NUT_F, NUT_S, n, "Ringnut und Zuleitungsnut")],
         [f"Nut {NUT_B:.2f} mm breit, {NUT_TIEFE:.1f} mm tief: {n} Durchgänge zu {TIEFE_JE_DURCHGANG} mm.",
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
         [(nut, "#b04000", 0.12), (mark, "black", 0.3), (koerner, "red", 0.3)]),
        ("Materialtest", 110, 60, [(sum((j[0] for j in test), []), "#b04000", 0.12)]),
        ("Passprobe", 116, 116, [(probe[0][0], "black", 0.3), (probe[1][0], "#b04000", 0.12)]),
    ]
    with open(os.path.join(AUSGABE, "teststation.svg"), "w") as fh:
        fh.write(svg(teile))

    print(f"\nNut: {NUT_B:.2f} mm breit, {NUT_TIEFE:.1f} mm tief, {len(bahnen_ringnut(0, 0, SEITE_MITTE, R_MITTE, NUT_B))} Bahnen, "
          f"Vorderkante {masse['nut_vorn']:.2f} mm von der Plattenkante")
    print(f"Antennenmitte {masse['antenne_vor_napf']:.1f} mm vor der Napfmitte (sim/teststation.py: FLACH_X)")
    print(f"Napfmitte {NAPF_U:.1f} mm hinter der Vorderkante, Napfrand vorn bei {masse['napf_vorn']:.1f} mm")
    print(f"Passstifte bei u = {STIFT_U:.1f} mm, v = {STIFTE[0][1]:.1f} / {STIFTE[1][1]:.1f} mm, "
          f"{STIFT_U - STIFT_BOHRUNG / 2 - masse['nut_innen_vorn']:.1f} mm Wand zur Nut")
    print(f"Auf der Maschine: X von {-PLATTE_L:.0f} bis 0, Y von 0 bis {PLATTE_B:.0f} mm")


if __name__ == "__main__":
    main()
