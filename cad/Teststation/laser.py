"""laser.py – G-Code für die Teststation am Napf (Diodenlaser, GRBL 1.1, CNCjs).

Aufbau (Vorgabe 20.11.2026, Fusion-Skizze des Entwicklers): Die gedruckte Abdeckung
steckt mit ihren Wänden in einer gelaserten Rechtecknut der Spanplatte. Oben ist sie
glatt und hat einen Rand für die Silikonmatte, darauf der Napf. Innen hat sie zwei
parallele Schrägen (45°), dazwischen sitzt die Spule. Die untere Spulenkante steckt in
einer gelaserten Treppe: Jede Stufe ist ein Laserdurchgang tief, so liegt die Spule
„schräg auf fast schräg“ und ist eingeklemmt. Zwei Treppen für die zwei Kipprichtungen,
je Kipprichtung eine eigene Abdeckung:
  Treppe 1 (Mitte): hohe Kante vorn, zur Katze
  Treppe 2 (vorn):  hohe Kante hinten, unter dem Napf

Erzeugt im Ordner gcode/ neben diesem Skript:

  1_materialtest.nc       Reststück derselben Spanplatte: Felder bei verschiedener
                          Leistung, Geschwindigkeit und Zahl der Durchgänge
  2_passprobe.nc          Reststück: zwei 30 mm lange Treppen (Sollmaß und 0,3 mm
                          weiter), die Spulenkante probehalber einstellen
  3_platte_markierung.nc  Platte: Mittelstriche, Ziffern 1 und 2 an den Treppen
  4_platte_nut.nc         Platte: Rechtecknut für die Wände der Abdeckung
  5_platte_treppen.nc     Platte: Treppe 1 und Treppe 2
  teststation.svg         Vorschau im Maßstab 1:1

Die Geometrie der geneigten Spule (lage(), treppe()) nutzen auch das Fusion-Skript
Teststation.py und sim/teststation.py, damit Platte, Druck und Modell zusammenpassen.

Nur Standardbibliothek. Aufruf:  python3 cad/Teststation/laser.py

Maschine (Repo engraver): Nullpunkt G54 an der Innenecke des Anschlags vorn rechts,
X+ nach rechts, Y+ nach hinten, das Werkstück liegt bei X <= 0 und Y >= 0. Lasermodus
$32=1, $30=1000, M4 (Leistung folgt der Geschwindigkeit). Z0 = Fokus auf der
Oberfläche, eingestellt per Autofokus. Air Assist und Absaugung laufen von Hand.

Lage der Platte auf der Maschine: Vorderkante (Seite der Katze) rechts am Anschlag
(X = 0), die aus Sicht der Katze linke Kante vorn am Anschlag (Y = 0).
Plattenkoordinaten: u = Abstand von der Vorderkante (zum Napf hin), v = Abstand von
der linken Kante. Auf der Maschine: X = -u, Y = v.

Leistung, Geschwindigkeit und Tiefe je Durchgang stammen aus dem Materialtest vom
20.11.2026 (600 mm/min, 100 %, 0,8 mm je Durchgang). Tiefen von Nut und Treppe sind
ganze Vielfache davon, die Stufenhöhe der Treppe ist TIEFE_JE_DURCHGANG. Ändern sich
die Werte, hier eintragen und das Skript neu laufen lassen.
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

# --- Laser (Materialtest 20.11.2026, Spanplatte 25 mm) ----------------------------
# Gemessen: 600 mm/min bei 100 % ist die beste Einstellung, 0,8 mm Tiefe je Durchgang,
# Fokus je Durchgang tiefer (Z) funktioniert. KERF ist noch der Startwert.
KERF = 0.15               # Breite einer gelaserten Linie (Startwert, nicht gemessen)
BAHNABSTAND = 0.12        # Abstand der Bahnen beim Ausräumen
TIEFE_JE_DURCHGANG = 0.8  # gemessen 20.11.2026, zugleich Stufenhöhe der Treppe
Z_NACHFUEHREN = True      # Fokus je Durchgang um TIEFE_JE_DURCHGANG absenken
NUT_F, NUT_S = 600, 1000  # mm/min, S von 1000 (gemessen 20.11.2026: beste Einstellung)
MARK_F, MARK_S = 3000, 300
EILGANG = 3000            # nur für die Zeitschätzung (G0)

# --- Treppe für die untere Spulenkante ----------------------------------------------
# Tiefe = ganze Zahl von Durchgängen, jede Stufe ist ein Durchgang
TREPPE_STUFEN = 4
TREPPE_TIEFE = TREPPE_STUFEN * TIEFE_JE_DURCHGANG   # 3,2 mm: so tief sitzt die unterste Spulenkante
TREPPE_SPIEL = 0.2        # je Seite
TREPPE_UEBERLAENGE = 1.0  # je Ende über die Spule hinaus
SPULE_VORN = 10.0         # vorderster Punkt von Spule bzw. Treppe ab der Vorderkante (3,6 mm Steg zur Nut)

# --- Rechtecknut für die Wände der Abdeckung -------------------------------------------
RING_RAND = 4.0           # Abstand Außenkante der Nut - Plattenkante
RING_BREITE = 2.4         # Wand 2,0 mm + Spiel
RING_DURCHGAENGE = 2
RING_TIEFE = RING_DURCHGAENGE * TIEFE_JE_DURCHGANG  # 1,6 mm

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

def _band(u0, z0, s, n, laenge=200.0):
    """Wicklung als Band entlang der Spulenebene: Viereck ab der unteren Außenkante
    (Mitte u0, z0), halbe Dicke je Seite. n zeigt zur Oberseite der Spule."""
    h = SPULE_DICKE / 2
    a = (u0 - h * n[0], z0 - h * n[1])     # Unterseite
    b = (u0 + h * n[0], z0 + h * n[1])     # Oberseite
    return [a, b, (b[0] + laenge * s[0], b[1] + laenge * s[1]), (a[0] + laenge * s[0], a[1] + laenge * s[1])]


def _u_bereich(poly, z_unten, z_oben):
    """u-Bereich des Polygons zwischen z_unten und z_oben."""
    us = []
    n = len(poly)
    for i in range(n):
        (u1, z1), (u2, z2) = poly[i], poly[(i + 1) % n]
        if z_unten <= z1 <= z_oben:
            us.append(u1)
        for zg in (z_unten, z_oben):
            if (z1 - zg) * (z2 - zg) < 0:
                t = (zg - z1) / (z2 - z1)
                us.append(u1 + t * (u2 - u1))
    return min(us), max(us)


def _treppe_roh(u0, z0, s, n, unten_seite):
    """Treppe als Liste von (z_oben, z_unten, u_lo, u_hi) je Laserdurchgang.
    Die Grube muss von oben offen sein: Auf der Seite der Spulenoberseite ist die
    Wand senkrecht (über die ganze Tiefe so weit wie die Spule unten reicht), auf der
    Seite der Spulenunterseite folgt sie in Stufen der Spule. unten_seite: -1, wenn
    die Unterseite der Spule zu kleinem u zeigt."""
    band = _band(u0, z0, s, n)
    t = TIEFE_JE_DURCHGANG
    k_max = max(1, int(math.ceil(TREPPE_TIEFE / t - 1e-9)))
    lo_ganz, hi_ganz = _u_bereich(band, -TREPPE_TIEFE, 0.0)
    stufen = []
    for k in range(k_max):
        z_o, z_u = -k * t, -min((k + 1) * t, TREPPE_TIEFE)
        lo, hi = _u_bereich(band, -TREPPE_TIEFE, z_o)     # alles, was unterhalb von z_o liegt
        if unten_seite < 0:
            stufen.append((z_o, z_u, lo - TREPPE_SPIEL, hi_ganz + TREPPE_SPIEL))
        else:
            stufen.append((z_o, z_u, lo_ganz - TREPPE_SPIEL, hi + TREPPE_SPIEL))
    return stufen


def lage(richtung):
    """Lage der 45°-Spule für richtung "vorn" (hohe Kante zur Katze, Treppe 1) oder
    "hinten" (hohe Kante hinten, Treppe 2). Maße in mm, u ab Vorderkante, z = 0
    Plattenoberseite. s zeigt in der Spulenebene von der unteren zur oberen Kante,
    n zur Oberseite der Spule (von der Treppe weg)."""
    w = math.radians(KIPPWINKEL)
    c, sn = math.cos(w), math.sin(w)
    h = SPULE_DICKE / 2
    z0 = -TREPPE_TIEFE + h * c                    # tiefster Punkt auf dem Grund der Treppe
    if richtung == "vorn":
        s, n = (-c, sn), (sn, c)                  # steigt zur Katze (-u) an
        vorderste = SPULE_AUSSEN * c + h * sn     # obere Kante vor u0
        u0 = SPULE_VORN + vorderste
        unten_seite = -1                          # Unterseite der Spule zeigt nach vorn (-u)
    else:
        s, n = (c, sn), (-sn, c)                  # steigt nach hinten (+u) an
        # vorderster Punkt der Treppe (Oberseite der Spule auf dem Grund) auf SPULE_VORN
        u0 = 0.0
        lo, _ = _u_bereich(_band(u0, z0, s, n), -TREPPE_TIEFE, 0.0)
        u0 = SPULE_VORN + TREPPE_SPIEL + (u0 - lo)
        unten_seite = 1
    stufen = _treppe_roh(u0, z0, s, n, unten_seite)
    oben_z = z0 + SPULE_AUSSEN * sn + h * c
    return dict(
        richtung=richtung, winkel=KIPPWINKEL, s=s, n=n,
        u0=u0, z0=z0,                                       # Mitte der unteren Außenkante
        stufen=stufen,                                      # Treppe je Laserdurchgang
        treppe=(min(st[2] for st in stufen), max(st[3] for st in stufen)),
        oben_u=u0 + SPULE_AUSSEN * s[0], oben_z=oben_z,     # Mitte der oberen Außenkante
        hoechster_punkt=oben_z,
        mitte_u=u0 + SPULE_AUSSEN / 2 * s[0], mitte_z=z0 + SPULE_AUSSEN / 2 * s[1],
    )


TREPPEN = [("1", lage("vorn")), ("2", lage("hinten"))]   # Ziffer auf der Platte, Lage

MV = PLATTE_B / 2
TREPPE_V = (MV - SPULE_AUSSEN / 2 - TREPPE_UEBERLAENGE, MV + SPULE_AUSSEN / 2 + TREPPE_UEBERLAENGE)
RING_MITTE = RING_RAND + RING_BREITE / 2          # Mittellinie der Nut ab Plattenkante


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


def streifen_u(lo, hi, v0, v1):
    """Fläche zwischen u = lo und u = hi, von v0 bis v1, Bahnen parallel zu v."""
    um = (lo + hi) / 2
    return bahnen_streifen(um, v0, um, v1, hi - lo)


def rechteck_ring(rand, breite):
    """Nut entlang eines Rechtecks, Außenkante `rand` von den Plattenkanten:
    konzentrische Rechtecke von innen nach außen."""
    n = max(1, int(math.ceil((breite - KERF) / BAHNABSTAND)))
    bahnen = []
    for i in range(n + 1):
        d = rand + KERF / 2 + (breite - KERF) * i / n     # Abstand der Bahn von der Kante
        bahnen.append([(d, d), (PLATTE_L - d, d), (PLATTE_L - d, PLATTE_B - d), (d, PLATTE_B - d), (d, d)])
    return bahnen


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
# Jobs: (Bahnen, F, S, Durchgänge, Beschreibung, Fokus-Versatz des ersten Durchgangs)
# =============================================================================

def treppe_jobs(l, v0, v1, weiter=0.0, name="Treppe"):
    """Je Stufe ein Job mit einem Durchgang, Fokus auf der Tiefe der Stufe."""
    jobs = []
    for k, (z_o, z_u, lo, hi) in enumerate(l["stufen"]):
        bahnen = streifen_u(lo - weiter / 2, hi + weiter / 2, v0, v1)
        jobs.append((bahnen, NUT_F, NUT_S, 1, f"{name}, Stufe {k + 1}: u {lo:.2f}-{hi:.2f}", -z_o))
    return jobs


def platte_treppen():
    jobs = []
    for ziffer, l in TREPPEN:
        jobs += treppe_jobs(l, *TREPPE_V, name=f"Treppe {ziffer}")
    return jobs


def ring_durchgaenge():
    return RING_DURCHGAENGE


def platte_markierung():
    r = RING_RAND - 1.0
    bahnen = [linie(RAND_FREI, MV, r, MV), linie(PLATTE_L - r, MV, PLATTE_L - RAND_FREI, MV)]   # Mittelstriche
    for ziffer, l in TREPPEN:
        um = sum(l["treppe"]) / 2
        bahnen += text(um + textbreite(ziffer) / 2, TREPPE_V[0] - 7, ziffer)
    return bahnen


def pruefe_platte():
    """Abstände prüfen, bevor G-Code entsteht."""
    fehler = []
    ring_innen = RING_RAND + RING_BREITE
    (_, l1), (_, l2) = TREPPEN
    for ziffer, l in TREPPEN:
        if l["treppe"][0] < ring_innen + 3:
            fehler.append(f"Treppe {ziffer} reicht in die Rechtecknut")
    if l1["treppe"][0] < l2["treppe"][1] + 10:
        fehler.append("Treppen zu dicht beieinander")
    if TREPPE_V[0] < ring_innen + 6:
        fehler.append("Treppe zu dicht an der seitlichen Nut")
    if TREPPE_TIEFE > PLATTE_D - 15:
        fehler.append("Treppe zu tief für die Platte")
    if fehler:
        raise SystemExit("Platte passt nicht:\n  " + "\n  ".join(fehler))


# =============================================================================
# Materialtest und Passprobe (auf einem Reststück, gleiche Lage am Anschlag)
# =============================================================================

def materialtest():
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
            jobs.append((bahnen, f, s, 1, f"Feld F{f} S{s}, 1 Durchgang", 0.0))
    for j, s in enumerate(TEST_S):
        beschriftung += text(u0 + j * du + fl / 2 + textbreite(str(s // 10)) / 2, v0 + len(TEST_F) * dv, str(s // 10))
    u = u0 + len(TEST_S) * du + 4
    f, s = TEST_TIEFE_FS
    for i, n in enumerate(TEST_TIEFE):
        v = v0 + i * dv
        bahnen = bahnen_streifen(u, v + fb / 2, u + fl, v + fb / 2, fb)
        jobs.append((bahnen, f, s, n, f"Feld F{f} S{s}, {n} Durchgänge", 0.0))
        beschriftung += text(u + fl + 3 + textbreite(str(n)), v, str(n))
    jobs.insert(0, (beschriftung, MARK_F, MARK_S, 1, "Beschriftung", 0.0))
    return jobs


def passprobe():
    """Zwei 30 mm lange Stücke von Treppe 1: Sollmaß und 0,3 mm weiter, beschriftet 1 und 2.
    Auf dem Reststück liegen sie bei u = 10 bzw. 25 mm (verschoben, gleiche Form)."""
    l = TREPPEN[0][1]
    lo, hi = l["treppe"]
    jobs, beschriftung = [], []
    for i, weiter in enumerate((0.0, 0.3)):
        versatz = 10 + i * 15 - lo
        verschoben = dict(l, stufen=[(a, b, c + versatz, d + versatz) for a, b, c, d in l["stufen"]])
        jobs += treppe_jobs(verschoben, 8, 38, weiter, name=f"Probe {i + 1}")
        um = (lo + hi) / 2 + versatz
        beschriftung += text(um + textbreite(str(i + 1)) / 2, 42, str(i + 1))
    return [(beschriftung, MARK_F, MARK_S, 1, "Beschriftung", 0.0)] + jobs


# =============================================================================
# G-Code
# =============================================================================

def gcode(name, jobs, hinweise):
    """jobs: [(Bahnen, F, S, Durchgänge, Beschreibung, Fokus-Versatz)]. Gibt (Text, Sekunden)."""
    z = ["; ChipRead Teststation: " + name,
         "; erzeugt von cad/Teststation/laser.py, nicht von Hand ändern",
         "; Vorher: Homing, Werkstück an den Anschlag, Autofokus (Z0 = Oberfläche),",
         ";         Air Assist und Absaugung an, Schutzbrille, Makro Rahmen.",
         "; Nie unbeaufsichtigt lasern."]
    z += ["; " + h for h in hinweise]
    z += ["G21 G90 G54 G17", "M5 S0", "G0 Z0"]
    zeit, pos = 0.0, (0.0, 0.0)
    for bahnen, f, s, n, text_, versatz in jobs:
        z.append(f"; --- {text_}: F{f} S{s}, {n} Durchgang/Durchgänge")
        for k in range(n):
            tiefe = (versatz + k * TIEFE_JE_DURCHGANG) if Z_NACHFUEHREN else 0.0
            if n > 1 or tiefe:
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


def alle_bahnen(jobs):
    return [b for j in jobs for b in j[0]]


def main():
    pruefe_platte()
    os.makedirs(AUSGABE, exist_ok=True)
    for alt in ("4_platte_schlitze.nc",):      # Datei des vorigen Aufbaus (gerade Schlitze)
        if os.path.exists(os.path.join(AUSGABE, alt)):
            os.remove(os.path.join(AUSGABE, alt))
    ring = rechteck_ring(RING_RAND, RING_BREITE)
    treppen = platte_treppen()
    mark = platte_markierung()
    test = materialtest()
    probe = passprobe()
    (_, l1), (_, l2) = TREPPEN

    dateien = [
        ("1_materialtest.nc", "Materialtest (Reststück, mind. 110 x 60 mm)", test,
         ["Felder 15 x 4 mm. Zeilen: F in 100 mm/min (3/6/12), Spalten: S in % (60/80/100).",
          f"Rechte Spalte: F{TEST_TIEFE_FS[0]} S{TEST_TIEFE_FS[1]} mit 2/4/6 Durchgängen, "
          f"Fokus je Durchgang {TIEFE_JE_DURCHGANG} mm tiefer.",
          "Messen: Tiefe (Tiefenmaß) und Breite jedes Feldes, Brandspuren notieren."]),
        ("2_passprobe.nc", "Passprobe (Reststück, mind. 45 x 50 mm)", probe,
         [f"Zwei Stücke von Treppe 1, {TREPPE_TIEFE} mm tief, Nr. 2 ist 0,3 mm weiter.",
          "Spulenkante unter 45° hineinstellen: Sie muss mit der Unterseite auf den Stufen liegen."]),
        ("3_platte_markierung.nc", "Platte: Markierung", [(mark, MARK_F, MARK_S, 1, "Mittelstriche, Ziffern", 0.0)],
         [f"Platte {PLATTE_L:.0f} x {PLATTE_B:.0f} x {PLATTE_D:.0f} mm, Vorderkante (Katze) rechts am Anschlag."]),
        ("4_platte_nut.nc", "Platte: Rechtecknut für die Wände der Abdeckung",
         [(ring, NUT_F, NUT_S, ring_durchgaenge(), "Rechtecknut", 0.0)],
         [f"Nut {RING_BREITE} mm breit, {RING_TIEFE} mm tief, Außenkante {RING_RAND} mm von der Plattenkante.",
          "Nach jedem Durchgang Glut prüfen. Zwischendurch pausieren ist erlaubt."]),
        ("5_platte_treppen.nc", "Platte: Treppen für die untere Spulenkante", treppen,
         [f"Treppe 1 und 2, {TREPPE_TIEFE} mm tief, Stufe {TIEFE_JE_DURCHGANG} mm (ein Durchgang je Stufe).",
          "Die Stufen liegen unter der Spule, die Gegenseite ist senkrecht.",
          "Nach jedem Durchgang Glut prüfen. Zwischendurch pausieren ist erlaubt."]),
    ]
    print("Teststation, Laserdateien in", os.path.relpath(AUSGABE))
    gesamt = 0.0
    for datei, name, jobs, hinweise in dateien:
        txt, sek = gcode(name, jobs, hinweise)
        with open(os.path.join(AUSGABE, datei), "w") as fh:
            fh.write(txt)
        print(f"  {datei:24s} {sek / 60:5.1f} min (geschätzt, ohne Beschleunigung)")
        if datei.startswith(("3", "4", "5")):
            gesamt += sek
    print(f"  Platte zusammen          {gesamt / 60:5.1f} min")

    teile = [
        ("Platte von oben, Lage wie auf der Maschine (Anschlag rechts unten), 1:1", PLATTE_L, PLATTE_B,
         [(ring, "#b04000", 0.12), (alle_bahnen(treppen), "#b04000", 0.12), (mark, "black", 0.3)]),
        ("Materialtest", 110, 60, [(alle_bahnen(test), "#b04000", 0.12)]),
        ("Passprobe", 45, 50, [(probe[0][0], "black", 0.3), (alle_bahnen(probe[1:]), "#b04000", 0.12)]),
    ]
    with open(os.path.join(AUSGABE, "teststation.svg"), "w") as fh:
        fh.write(svg(teile))

    print(f"\nSpule {KIPPWINKEL:.0f}° geneigt, Treppen {TREPPE_TIEFE} mm tief, v = {TREPPE_V[0]:.1f} bis {TREPPE_V[1]:.1f} mm")
    for ziffer, l in TREPPEN:
        print(f"  Treppe {ziffer} (hohe Kante {l['richtung']}): u = {l['treppe'][0]:.2f} bis {l['treppe'][1]:.2f} mm "
              f"(oben), Grund {l['stufen'][-1][2]:.2f} bis {l['stufen'][-1][3]:.2f} mm, "
              f"obere Spulenkante bei u = {l['oben_u']:.1f} mm, {l['oben_z']:.1f} mm über der Platte")
    print(f"  Rechtecknut: Außenkante {RING_RAND} mm von der Plattenkante, {RING_BREITE} breit, {RING_TIEFE} tief")
    print(f"Auf der Maschine: X von {-PLATTE_L:.0f} bis 0, Y von 0 bis {PLATTE_B:.0f} mm")


if __name__ == "__main__":
    main()
