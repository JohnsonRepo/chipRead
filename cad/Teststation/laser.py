"""laser.py – G-Code für die Teststation am Napf (Diodenlaser, GRBL 1.1, CNCjs).

Aufbau (Vorgabe 20.11.2026, Fusion-Skizze des Entwicklers): Die gedruckte Abdeckung
steckt mit ihren Wänden in einer gelaserten Rechtecknut der Spanplatte. Oben ist sie
glatt und hat einen Rand für die Silikonmatte, darauf der Napf. Innen hat sie zwei
parallele Schrägen (45°), dazwischen sitzt die Spule. Die untere Spulenkante steckt in
einer gelaserten Grube, 20 mm tief (Vorgabe 20.11.2026: Spule tiefer, 45° bleibt):
ein schmaler Schacht für die untere Wicklung, Treppen unter den Seiten, jede Stufe ein
Laserdurchgang. Zwei Gruben für die zwei Kipprichtungen, je Kipprichtung eine eigene
Abdeckung:
  Grube 1 (Mitte): hohe Kante vorn, zur Katze
  Grube 2 (vorn):  hohe Kante hinten, unter dem Napf

Erzeugt im Ordner gcode/ neben diesem Skript:

  1_materialtest.nc       Reststück derselben Spanplatte: Felder bei verschiedener
                          Leistung, Geschwindigkeit und Zahl der Durchgänge
  Mit GRUBE_FRAESEN = True (Standard) fräst die Oberfräse je Grube eine gerade Nut auf
  volle Tiefe, der Laser markiert sie vorher und lasert danach nur die Stufen:
  2a_passprobe_markierung.nc  Reststück: Umriss der Fräsnut für das Endstück von Grube 1
  2b_passprobe_stufen.nc      Reststück, nach dem Fräsen: Stufen des Endstücks
  3_platte_markierung.nc  Platte: Mittelstriche, Ziffern 1 und 2, Umriss der Fräsnuten
                          mit Kreuzen für die Vorbohrungen
  4_platte_nut.nc         Platte: Rechtecknut für die Wände der Abdeckung
  5_platte_stufen1.nc     Platte, nach dem Fräsen: Stufen von Grube 1
  6_platte_stufen2.nc     Platte, nach dem Fräsen: Stufen von Grube 2
  Mit GRUBE_FRAESEN = False lasert der Laser alles (2_passprobe.nc, 5_platte_grube1.nc,
  6_platte_grube2.nc).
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
20.11.2026 (600 mm/min, 100 %, 0,8 mm je Durchgang). In der tiefen Grube geht der
Fokus je Durchgang nur GRUBE_STUFE tiefer, weniger als der Laser abträgt (siehe dort).
Ändern sich die Werte, hier eintragen und das Skript neu laufen lassen.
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
# Fokus je Durchgang tiefer (Z) funktioniert.
KERF = 0.15               # Breite einer Linie in der flachen Nut (Startwert, nicht gemessen)
KERF_GRUBE = 0.65         # gemessen 20.11.2026: Schacht mit Bahnen über 3,85 mm kam 4,5 mm breit
BAHNABSTAND = 0.12        # Abstand der Bahnen beim Ausräumen
TIEFE_JE_DURCHGANG = 0.8  # gemessen 20.11.2026 (flach, bis ca. 3 mm Tiefe), für die Nut
Z_NACHFUEHREN = True      # Fokus je Durchgang absenken (Nut: TIEFE_JE_DURCHGANG, Grube: GRUBE_STUFE)
NUT_F, NUT_S = 600, 1000  # mm/min, S von 1000 (gemessen 20.11.2026: beste Einstellung)
MARK_F, MARK_S = 3000, 300
EILGANG = 3000            # nur für die Zeitschätzung (G0)

# --- Grube für die untere Spulenkante (Vorgabe 20.11.2026: Spule tiefer, 45° bleibt) ---
# Tiefe = ganze Zahl von Durchgängen, jede Stufe ist ein Durchgang. Gelasert wird nur,
# was die hohle Spule braucht: ein senkrechter Schacht über die ganze Länge für die
# untere Kante, Treppen unter den beiden Seiten und etwas mehr Platz an den Ecken.
# Die Spule wird senkrecht von oben eingesetzt.
#
# Fokus in der Tiefe (Passprobe 20.11.2026: 25 Durchgänge mit je 0,8 mm Fokus tiefer
# ergaben nur 10 mm): Senkt man den Fokus je Durchgang um mehr, als der Laser abträgt,
# läuft der Fokus dem Grund davon, der Fleck am Grund wird größer, der Abtrag kleiner,
# das schaukelt sich auf. Senkt man ihn um weniger, eilt der Grund dem Fokus etwas
# voraus, der Abtrag sinkt, bis er gleich der Stufe ist: Das regelt sich selbst.
# Deshalb GRUBE_STUFE deutlich unter den gemessenen 0,8 mm.
GRUBE_STUFE = 0.5         # Fokus je Durchgang tiefer, zugleich Stufenhöhe der Treppe
TREPPE_STUFEN = 40
TREPPE_TIEFE = TREPPE_STUFEN * GRUBE_STUFE   # 20 mm: so tief sitzt die unterste Spulenkante
GRUBE_TIEFE_GEMESSEN = None   # nach dem Lasern: Tiefe des Schachts in mm eintragen, dann
                              # sitzen Spule, Abdeckung und Napf im Modell auf dieser Tiefe
PAUSE_ALLE = 10           # Pause (M0) nach so vielen Durchgängen: Kohle saugen, Tiefe messen
TREPPE_SPIEL = 0.2        # je Seite
TREPPE_UEBERLAENGE = 1.0  # je Ende über die Spule hinaus
SPULE_ECKRADIUS = 5.0     # Außenradius der Spulenecken, gemessen 20.11.2026
SCHACHT_BREITE = 2.0      # Vorgabe 20.11.2026 (1,8–2 mm reichen, 4,5 mm waren zu viel)
SCHACHT_SPIEL_MIN = 0.1   # je Seite mindestens zwischen Wicklung und Schachtwand

# --- Fräsen statt Lasern (Vorschlag des Entwicklers 20.11.2026) ---------------------------
# Die Oberfräse fräst je Grube eine gerade Nut auf volle Tiefe (Tiefenanschlag), der Laser
# markiert sie vorher (Umriss, Kreuze für die Vorbohrungen) und lasert danach nur noch die
# Stufen unter den Seiten der Spule. Die Außenkante der Nut (gegenüber den Stufen) liegt
# an der Außenkante des Schachts, zu den Stufen hin ist die Nut so breit wie der Fräser.
# Die Breite stört nicht: Die Spule halten Schrägschlitz, Grund und Decke. Je breiter der
# Fräser, desto mehr von den tiefen Ecken und Stufen nimmt er mit.
GRUBE_FRAESEN = True
FRAESER_D = 6.0           # vorhanden 3, 4, 5, 6 mm. Die Schneidenlänge muss TREPPE_TIEFE schaffen
LASER_IN_NUT = 0.5        # Stufen reichen so weit in die Fräsnut (kein Steg, falls die Nut etwas versetzt ist)
REST_MIN = 0.5            # schmalere Reste neben der Fräsnut lasert der Laser nicht (die Prüfung zeigt, ob das geht)
SPULE_VORN = 10.0         # vorderster Punkt von Spule bzw. Grube ab der Vorderkante (3,6 mm Steg zur Nut)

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


def _bereiche(u0, z0, s, n, unten_seite):
    """Grube je Laserdurchgang. Drei Bänder quer zur Spule (v ab Plattenmitte):
       Mitte: nur der Schacht für die untere Wicklung, senkrecht bis zum Grund
       Ecke:  Schacht so breit wie die gerundete Ecke der Spule
       Seite: Treppe unter der Seite der Spule, Stufe = ein Durchgang, Gegenwand senkrecht
    Die Grube ist von oben offen, die Spule lässt sich senkrecht einsetzen.
    unten_seite: -1, wenn die Unterseite der Spule zu kleinem u zeigt."""
    D, t, sp = TREPPE_TIEFE, GRUBE_STUFE, TREPPE_SPIEL

    def bereich(laenge):
        lo, hi = _u_bereich(_band(u0, z0, s, n, laenge), -D - 1, 0.0)
        return lo - sp, hi + sp

    uc = u0 + SPULE_BUENDEL / 2 * s[0]                # Mitte der unteren Wicklung
    sch_lo, sch_hi = uc - SCHACHT_BREITE / 2, uc + SCHACHT_BREITE / 2
    ecke_lo, ecke_hi = bereich(SPULE_ECKRADIUS + SPULE_BUENDEL)
    ecke = (min(ecke_lo, sch_lo), max(ecke_hi, sch_hi))
    band = _band(u0, z0, s, n)
    lo_ganz, hi_ganz = _u_bereich(band, -D, 0.0)
    a = SPULE_AUSSEN / 2
    v_seite = (a - SPULE_BUENDEL - sp, a + TREPPE_UEBERLAENGE)
    v_ecke = (a - SPULE_ECKRADIUS - sp - 0.5, v_seite[0])
    k_max = TREPPE_STUFEN
    durchgaenge = []
    for k in range(k_max):
        z_o, z_u = -k * t, -min((k + 1) * t, D)
        lo, hi = _u_bereich(band, -D, z_o)            # alles, was unterhalb von z_o liegt
        seite = (lo - sp, hi_ganz + sp) if unten_seite < 0 else (lo_ganz - sp, hi + sp)
        seite = (min(seite[0], ecke[0]), max(seite[1], ecke[1]))
        durchgaenge.append(dict(z_o=z_o, z_u=z_u, mitte=(sch_lo, sch_hi), ecke=ecke, seite=seite))
    return durchgaenge, dict(mitte=(0.0, v_ecke[0]), ecke=v_ecke, seite=v_seite)


def rechtecke(durchgang, baender, mv):
    """Rechtecke (u_lo, u_hi, v_lo, v_hi) eines Durchgangs in Plattenkoordinaten."""
    r = [(*durchgang["mitte"], mv - baender["mitte"][1], mv + baender["mitte"][1])]
    for name in ("ecke", "seite"):
        v0, v1 = baender[name]
        r.append((*durchgang[name], mv + v0, mv + v1))
        r.append((*durchgang[name], mv - v1, mv - v0))
    return r


def buendel_halb(richtung_e):
    """Halbe Ausdehnung des Wicklungsbündels in Richtung richtung_e (Einheitsvektor in
    der u-z-Ebene). Querschnitt gerundet, als Ellipse gerechnet: SPULE_BUENDEL in der
    Spulenebene, SPULE_DICKE quer dazu. Unter 45° ist das Bündel waagerecht 1,66 mm
    breit, passend zur Angabe des Entwicklers (1,8–2 mm reichen)."""
    w = math.radians(KIPPWINKEL)
    s, n = (math.cos(w), math.sin(w)), (-math.sin(w), math.cos(w))
    ps = s[0] * richtung_e[0] + s[1] * richtung_e[1]
    pn = n[0] * richtung_e[0] + n[1] * richtung_e[1]
    return math.hypot(SPULE_BUENDEL / 2 * ps, SPULE_DICKE / 2 * pn)


def fraesnut(l, mv):
    """Fräsnut einer Grube: (u_lo, u_hi, v_lo, v_hi), auf voller Breite von v_lo bis v_hi.
    Der Fräser taucht bei v_lo und v_hi auf der Mittellinie ein, die runden Enden reichen
    FRAESER_D / 2 darüber hinaus."""
    sch_lo, sch_hi = l["durchgaenge"][-1]["mitte"]
    if l["richtung"] == "vorn":                   # Stufen bei kleinerem u
        u_lo, u_hi = sch_hi - FRAESER_D, sch_hi
    else:
        u_lo, u_hi = sch_lo, sch_lo + FRAESER_D
    a = SPULE_AUSSEN / 2 + TREPPE_UEBERLAENGE
    return u_lo, u_hi, mv - a, mv + a


def rest_u(lo, hi, l, mv=None):
    """u-Bereich lo..hi ohne die Fräsnut: Liste der Stücke, die der Laser ausräumt
    (bis LASER_IN_NUT in die Nut hinein). Reste unter REST_MIN fallen weg."""
    if not GRUBE_FRAESEN:
        return [(lo, hi)]
    t_lo, t_hi, _, _ = fraesnut(l, MV if mv is None else mv)
    if hi <= t_lo or lo >= t_hi:
        return [(lo, hi)]
    stuecke = []
    if t_lo - lo >= REST_MIN:
        stuecke.append((lo, t_lo + LASER_IN_NUT))
    if hi - t_hi >= REST_MIN:
        stuecke.append((t_hi - LASER_IN_NUT, hi))
    return stuecke


def laser_rechtecke(d, l, mv):
    """Was der Laser in Durchgang d ausräumt: die Rechtecke der Grube, mit Fräsnut ohne
    deren Bereich (rest_u)."""
    return [(a, b, v0, v1) for lo, hi, v0, v1 in rechtecke(d, l["baender"], mv)
            for a, b in rest_u(lo, hi, l, mv)]


def lage(richtung):
    """Lage der 45°-Spule für richtung "vorn" (hohe Kante zur Katze, Grube 1) oder
    "hinten" (hohe Kante hinten, Grube 2). Maße in mm, u ab Vorderkante, z = 0
    Plattenoberseite. s zeigt in der Spulenebene von der unteren zur oberen Kante,
    n zur Oberseite der Spule (von der Treppe weg)."""
    w = math.radians(KIPPWINKEL)
    c, sn = math.cos(w), math.sin(w)
    h = SPULE_DICKE / 2
    # tiefster Punkt der unteren Wicklung (Ellipse um ihre Mitte) auf dem Grund der Grube
    z0 = -TREPPE_TIEFE - SPULE_BUENDEL / 2 * sn + buendel_halb((0.0, 1.0))
    if richtung == "vorn":
        s, n = (-c, sn), (sn, c)                  # steigt zur Katze (-u) an
        vorderste = SPULE_AUSSEN * c + h * sn     # obere Kante vor u0
        u0 = SPULE_VORN + vorderste
        unten_seite = -1                          # Unterseite der Spule zeigt nach vorn (-u)
    else:
        s, n = (c, sn), (-sn, c)                  # steigt nach hinten (+u) an
        unten_seite = 1
        # vorderster Punkt der Grube auf SPULE_VORN
        probe, _ = _bereiche(0.0, z0, s, n, unten_seite)
        u0 = SPULE_VORN - min(min(d["mitte"][0], d["ecke"][0], d["seite"][0]) for d in probe)
    durchgaenge, baender = _bereiche(u0, z0, s, n, unten_seite)
    oben = durchgaenge[0]
    z0_soll = z0
    if GRUBE_TIEFE_GEMESSEN:                      # Spule steht senkrecht im Schacht: nur z ändert sich
        z0 += TREPPE_TIEFE - GRUBE_TIEFE_GEMESSEN
    oben_z = z0 + SPULE_AUSSEN * sn + h * c       # als Rechteck gerechnet: etwas Luft zur Decke
    return dict(
        richtung=richtung, winkel=KIPPWINKEL, s=s, n=n,
        u0=u0, z0=z0, z0_soll=z0_soll,                      # Mitte der unteren Außenkante
        tiefe=GRUBE_TIEFE_GEMESSEN or TREPPE_TIEFE,         # so tief steht die Spule
        durchgaenge=durchgaenge, baender=baender,           # Grube je Laserdurchgang
        treppe=(min(oben["mitte"][0], oben["seite"][0]), max(oben["mitte"][1], oben["seite"][1])),
        oben_u=u0 + SPULE_AUSSEN * s[0], oben_z=oben_z,     # Mitte der oberen Außenkante
        hoechster_punkt=oben_z,
        mitte_u=u0 + SPULE_AUSSEN / 2 * s[0], mitte_z=z0 + SPULE_AUSSEN / 2 * s[1],
    )


def spule_in_grube(l, mv):
    """Prüft am Querschnitt der Wicklung (Ellipse, siehe buendel_halb) entlang der ganzen
    Spule (untere Wicklung, Ecken, Seiten), dass alles unter der Plattenoberseite in der
    Grube liegt und die Spule beim senkrechten Einsetzen nirgends ansteht. Geprüft wird
    die geplante Lage (z0_soll). Gibt eine Liste von Fehlern zurück."""
    s, n, h = l["s"], l["n"], SPULE_DICKE / 2
    a, r, b = SPULE_AUSSEN / 2, SPULE_ECKRADIUS, SPULE_BUENDEL
    rc = r - b / 2                                # Radius der Mittellinie in der Ecke
    mitten = []                                   # (s, q, Normale in der Ebene (ms, mq))
    for i in range(41):
        q = -(a - r) + 2 * (a - r) * i / 40
        mitten.append((b / 2, q, (-1.0, 0.0)))    # untere Wicklung
    for i in range(19):                           # Ecken
        phi = math.radians(i * 5)
        for vz in (1, -1):
            mitten.append((r - rc * math.cos(phi), vz * (a - r + rc * math.sin(phi)),
                           (-math.cos(phi), vz * math.sin(phi))))
    for i in range(36):                           # Seiten
        for vz in (1, -1):
            mitten.append((r + i * 1.0, vz * (a - b / 2), (0.0, float(vz))))
    fehler = []
    for ss, q, (ms, mq) in mitten:
        for k in range(24):
            psi = 2 * math.pi * k / 24
            e_s, d = b / 2 * math.cos(psi), h * math.sin(psi)
            p_s, p_q = ss + e_s * ms, q + e_s * mq
            x = l["u0"] + d * n[0] + p_s * s[0]
            z = l["z0_soll"] + d * n[1] + p_s * s[1]
            v = mv + p_q
            if z >= 0:
                continue
            if z < -TREPPE_TIEFE - 1e-6:
                fehler.append(f"Spule unter dem Grund bei s={p_s:.1f}, q={p_q:.1f}")
                continue
            # beim Einsetzen fährt der Punkt senkrecht durch alle Durchgänge darüber
            for dg in l["durchgaenge"][:min(int(-z / GRUBE_STUFE), len(l["durchgaenge"]) - 1) + 1]:
                frei = laser_rechtecke(dg, l, mv) + ([fraesnut(l, mv)] if GRUBE_FRAESEN else [])
                if not any(lo - 1e-6 <= x <= hi + 1e-6 and v0 - 1e-6 <= v <= v1 + 1e-6
                           for lo, hi, v0, v1 in frei):
                    fehler.append(f"Spule stößt an die Grube bei s={p_s:.1f}, q={p_q:.1f}, z={z:.1f}")
                    break
    sp_schacht = (SCHACHT_BREITE / 2 - buendel_halb((1.0, 0.0)))
    if GRUBE_FRAESEN and FRAESER_D < SCHACHT_BREITE:
        fehler.append(f"Fräser {FRAESER_D} mm schmaler als der Schacht ({SCHACHT_BREITE} mm)")
    if sp_schacht < SCHACHT_SPIEL_MIN - 1e-9:
        fehler.append(f"Schacht zu schmal: {sp_schacht:.2f} mm Spiel je Seite")
    return fehler


TREPPEN = [("1", lage("vorn")), ("2", lage("hinten"))]   # Ziffer auf der Platte, Lage

MV = PLATTE_B / 2
TREPPE_V = (MV - SPULE_AUSSEN / 2 - TREPPE_UEBERLAENGE, MV + SPULE_AUSSEN / 2 + TREPPE_UEBERLAENGE)


def grube_flaeche(l, mv=None):
    """Fläche der Grube an der Oberfläche (für die Vorschau), Rechtecke des ersten Durchgangs."""
    return rechtecke(l["durchgaenge"][0], l["baender"], MV if mv is None else mv)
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

def rechteck_bahnen(lo, hi, v0, v1, umkehren=False, kerf=KERF):
    """Fläche u = lo..hi, v = v0..v1 im Zickzack, Bahnen entlang der längeren Seite,
    die äußersten Bahnen KERF/2 innen. Die Rechtecke einer Grube berühren sich nur an
    den Kanten, so trifft der Laser keine Stelle doppelt."""
    if hi - lo >= v1 - v0:          # Bahnen entlang u, Schritt in v
        n = max(0, int(math.floor((v1 - v0 - kerf) / BAHNABSTAND + 1e-9)))
        vs = [v0 + kerf / 2 + i * BAHNABSTAND for i in range(n + 1)]
        bahnen = [[(lo + kerf / 2, v), (hi - kerf / 2, v)] if i % 2 == 0 else
                  [(hi - kerf / 2, v), (lo + kerf / 2, v)] for i, v in enumerate(vs)]
    else:                            # Bahnen entlang v, Schritt in u
        n = max(0, int(math.floor((hi - lo - kerf) / BAHNABSTAND + 1e-9)))
        us = [lo + kerf / 2 + i * BAHNABSTAND for i in range(n + 1)]
        bahnen = [[(u, v0 + kerf / 2), (u, v1 - kerf / 2)] if i % 2 == 0 else
                  [(u, v1 - kerf / 2), (u, v0 + kerf / 2)] for i, u in enumerate(us)]
    return bahnen[::-1] if umkehren else bahnen


def grube_jobs(l, mv, name, u_versatz=0.0, v_fenster=None):
    """Je Durchgang ein Job, Fokus auf der Tiefe des Durchgangs. v_fenster schneidet
    die Grube in v zu (für die Passprobe). Mit Fräsnut nur die Stufen daneben, die Jobs
    enden mit dem letzten Durchgang, der noch etwas auszuräumen hat."""
    jobs = []
    n_ges = len([d for d in l["durchgaenge"] if laser_rechtecke(d, l, mv)])
    for k, d in enumerate(l["durchgaenge"]):
        rects = []
        for lo, hi, v0, v1 in laser_rechtecke(d, l, mv):
            if v_fenster:
                v0, v1 = max(v0, v_fenster[0]), min(v1, v_fenster[1])
                if v1 <= v0:
                    continue
            rects.append((lo + u_versatz, hi + u_versatz, v0, v1))
        if not rects:
            break
        rects.sort(key=lambda r: r[2])               # quer über die Platte der Reihe nach
        if k % 2:
            rects.reverse()
        bahnen = []
        for r in rects:
            bahnen += rechteck_bahnen(*r, umkehren=bool(k % 2), kerf=KERF_GRUBE)
        jobs.append((bahnen, NUT_F, NUT_S, 1, f"{name}, Stufe {k + 1}", -d["z_o"]))
        if PAUSE_ALLE and (k + 1) % PAUSE_ALLE == 0 and k + 1 < n_ges:
            soll = -d["z_u"]
            if GRUBE_FRAESEN:
                wo = "Die tiefste Stufe neben der Fräsnut soll"
                ende = "Sonst in CNCjs fortsetzen."
            else:
                wo = "Der Schacht soll"
                ende = f"Ist sie schon über {TREPPE_TIEFE:.0f} mm, abbrechen: tief genug. Sonst in CNCjs fortsetzen."
            jobs.append((None, 0, 0, 0, [
                f"PAUSE nach Durchgang {k + 1} von {n_ges}: {wo} jetzt ca. {soll:.1f} mm tief sein.",
                "Kohle heraussaugen, Tiefe mit dem Tiefenmaß messen und notieren.",
                f"Liegt sie mehr als 1 mm unter {soll:.1f} mm, abbrechen: Der Laser kommt nicht hinterher.",
                ende], 0.0))
    return jobs


def platte_treppen():
    jobs = []
    for ziffer, l in TREPPEN:
        jobs += grube_jobs(l, MV, f"Grube {ziffer}")
    return jobs


def ring_durchgaenge():
    return RING_DURCHGAENGE


def fraes_umriss(u_lo, u_hi, v_lo, v_hi, kreuz=1.5):
    """Umriss einer Fräsnut (gerade Kanten, runde Enden) und Kreuze an den Eintauchpunkten."""
    r, um = (u_hi - u_lo) / 2, (u_lo + u_hi) / 2
    bahnen = [linie(u_lo, v_lo, u_lo, v_hi), linie(u_hi, v_lo, u_hi, v_hi)]
    for vm, vz in ((v_lo, -1), (v_hi, 1)):
        bahnen.append([(um - r * math.cos(math.pi * i / 24), vm + vz * r * math.sin(math.pi * i / 24))
                       for i in range(25)])
        bahnen += [linie(um - kreuz, vm, um + kreuz, vm), linie(um, vm - kreuz, um, vm + kreuz)]
    return bahnen


def platte_markierung():
    r = RING_RAND - 1.0
    bahnen = [linie(RAND_FREI, MV, r, MV), linie(PLATTE_L - r, MV, PLATTE_L - RAND_FREI, MV)]   # Mittelstriche
    for ziffer, l in TREPPEN:
        um = sum(l["treppe"]) / 2
        bahnen += text(um + textbreite(ziffer) / 2, TREPPE_V[0] - 6.5, ziffer)
        if GRUBE_FRAESEN:
            bahnen += fraes_umriss(*fraesnut(l, MV))
    return bahnen


def pruefe_platte():
    """Abstände prüfen, bevor G-Code entsteht."""
    fehler = []
    ring_innen = RING_RAND + RING_BREITE
    (_, l1), (_, l2) = TREPPEN
    for ziffer, l in TREPPEN:
        if l["treppe"][0] < ring_innen + 3:
            fehler.append(f"Grube {ziffer} reicht in die Rechtecknut")
        fehler += [f"Grube {ziffer}: {f}" for f in spule_in_grube(l, MV)[:5]]
    if l1["treppe"][0] < l2["treppe"][1] + 10:
        fehler.append("Gruben zu dicht beieinander")
    if TREPPE_V[0] < ring_innen + 6:
        fehler.append("Grube zu dicht an der seitlichen Nut")
    if GRUBE_FRAESEN:
        for ziffer, l in TREPPEN:
            u_lo, u_hi, v_lo, v_hi = fraesnut(l, MV)
            if min(u_lo, PLATTE_L - u_hi) < ring_innen + 3 or v_lo - FRAESER_D / 2 < ring_innen + 3:
                fehler.append(f"Fräsnut {ziffer} zu dicht an der Rechtecknut")
        (a1, b1, _, _), (a2, b2, _, _) = fraesnut(l1, MV), fraesnut(l2, MV)
        if a1 < b2 + 10:
            fehler.append("Fräsnuten zu dicht beieinander")
    if TREPPE_TIEFE > PLATTE_D - 4:
        fehler.append("Grube zu tief für die Platte (mindestens 4 mm Boden)")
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


def _probe_lage():
    """Endstück von Grube 1 (30 mm) auf dem Reststück: (Lage, mv, u-Versatz, v-Fenster)."""
    l = TREPPEN[0][1]
    lo, hi = l["treppe"]
    v_ende = MV + SPULE_AUSSEN / 2 + TREPPE_UEBERLAENGE
    fenster = (v_ende - 30.0, v_ende)
    u_versatz = 10.0 - lo
    v_versatz = 10.0 - fenster[0]
    return l, MV + v_versatz, u_versatz, (fenster[0] + v_versatz, fenster[1] + v_versatz)


def passprobe():
    """Endstück von Grube 1 (30 mm: Schacht bzw. Fräsnut, Ecke und Seite) auf einem
    Reststück, in voller Tiefe. Zeigt, ob der Laser die Tiefe schafft und die Ecke der
    Spule hineinpasst."""
    l, mv, u_versatz, fenster = _probe_lage()
    return grube_jobs(l, mv, "Probe", u_versatz, fenster)


def passprobe_markierung():
    """Umriss der Fräsnut für die Passprobe: vom Anfang des Endstücks (dort eintauchen)
    bis zu seinem Ende."""
    l, mv, u_versatz, fenster = _probe_lage()
    u_lo, u_hi, v_lo, v_hi = fraesnut(l, mv)
    return fraes_umriss(u_lo + u_versatz, u_hi + u_versatz, fenster[0], v_hi)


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
        if bahnen is None:                        # Pause: Laser aus, Kopf hoch und zur Ecke
            z += ["M5 S0", "G0 Z0", "G0 X0 Y0"] + ["; " + t for t in text_] + ["M0"]
            continue
        z.append(f"; --- {text_}: F{f} S{s}, {n} {'Durchgang' if n == 1 else 'Durchgänge'}")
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
    return [b for j in jobs if j[0] is not None for b in j[0]]


def main():
    pruefe_platte()
    os.makedirs(AUSGABE, exist_ok=True)
    alte = ["4_platte_schlitze.nc", "5_platte_treppen.nc"]       # Dateien früherer Stände
    alte += (["2_passprobe.nc", "5_platte_grube1.nc", "6_platte_grube2.nc"] if GRUBE_FRAESEN else
             ["2a_passprobe_markierung.nc", "2b_passprobe_stufen.nc", "5_platte_stufen1.nc", "6_platte_stufen2.nc"])
    for alt in alte:
        if os.path.exists(os.path.join(AUSGABE, alt)):
            os.remove(os.path.join(AUSGABE, alt))
    ring = rechteck_ring(RING_RAND, RING_BREITE)
    gruben = [grube_jobs(l, MV, f"Grube {ziffer}") for ziffer, l in TREPPEN]
    treppen = gruben[0] + gruben[1]
    mark = platte_markierung()
    test = materialtest()
    probe = passprobe()
    (_, l1), (_, l2) = TREPPEN

    stufen_hinweis = [f"Fokus je Durchgang {GRUBE_STUFE} mm tiefer. Alle {PAUSE_ALLE} Durchgänge Pause (M0):",
                      "Kohle saugen, Tiefe messen, dann in CNCjs fortsetzen. Glut beobachten."]
    dateien = [
        ("1_materialtest.nc", "Materialtest (Reststück, mind. 110 x 60 mm)", test,
         ["Felder 15 x 4 mm. Zeilen: F in 100 mm/min (3/6/12), Spalten: S in % (60/80/100).",
          f"Rechte Spalte: F{TEST_TIEFE_FS[0]} S{TEST_TIEFE_FS[1]} mit 2/4/6 Durchgängen, "
          f"Fokus je Durchgang {TIEFE_JE_DURCHGANG} mm tiefer.",
          "Messen: Tiefe (Tiefenmaß) und Breite jedes Feldes, Brandspuren notieren."]),
    ]
    if GRUBE_FRAESEN:
        pm = passprobe_markierung()
        dateien += [
            ("2a_passprobe_markierung.nc", "Passprobe, Teil 1: Umriss der Fräsnut (Reststück)",
             [(pm, MARK_F, MARK_S, 1, "Umriss Fräsnut, Kreuze an den Eintauchpunkten", 0.0)],
             [f"Reststück derselben Platte, groß genug zum sicheren Fräsen (z. B. 150 x 100 mm), am Anschlag.",
              "Nach dem Fräsen das Reststück wieder genau an den Anschlag legen (gleiche Ecke, gleiche Seite oben).",
              f"Fräsnut {FRAESER_D:.0f} mm, {TREPPE_TIEFE:.0f} mm tief, an den Kreuzen eintauchen."]),
            ("2b_passprobe_stufen.nc", "Passprobe, Teil 2: Stufen (nach dem Fräsen)", probe,
             ["Erst die Nut fräsen, dann das Reststück wieder an den Anschlag, Autofokus.",
              "Endstück von Grube 1 (30 mm lang): Stufen und Ecke neben der Fräsnut."] + stufen_hinweis +
             ["Am Ende: Spulenecke unter 45° von oben einsetzen. Sie muss bis auf den Grund",
              "gehen und mit der Seite auf den Stufen liegen."]),
        ]
    else:
        dateien += [
            ("2_passprobe.nc", "Passprobe (Reststück, mind. 50 x 45 mm)", probe,
             [f"Endstück von Grube 1 (30 mm lang: Schacht, Ecke, Seite), {TREPPE_TIEFE:.0f} mm tief,",
              f"Schacht {SCHACHT_BREITE} mm breit."] + stufen_hinweis +
             ["Am Ende: Tiefe und Breite des Schachts messen. Spulenecke unter 45° von oben einsetzen:",
              "Sie muss bis auf den Grund gehen und mit der Seite auf den Stufen liegen."]),
        ]
    dateien += [
        ("3_platte_markierung.nc", "Platte: Markierung",
         [(mark, MARK_F, MARK_S, 1, "Mittelstriche, Ziffern" + (", Umriss der Fräsnuten" if GRUBE_FRAESEN else ""), 0.0)],
         [f"Platte {PLATTE_L:.0f} x {PLATTE_B:.0f} x {PLATTE_D:.0f} mm, Vorderkante (Katze) rechts am Anschlag."] +
         ([f"Fräsnuten: Umriss {FRAESER_D:.0f} mm breit, Kreuze = Eintauchpunkte (vorbohren)."] if GRUBE_FRAESEN else [])),
        ("4_platte_nut.nc", "Platte: Rechtecknut für die Wände der Abdeckung",
         [(ring, NUT_F, NUT_S, ring_durchgaenge(), "Rechtecknut", 0.0)],
         [f"Nut {RING_BREITE} mm breit, {RING_TIEFE} mm tief, Außenkante {RING_RAND} mm von der Plattenkante.",
          "Nach jedem Durchgang Glut prüfen. Zwischendurch pausieren ist erlaubt."]),
    ]
    for nr, (ziffer, l), jobs, wo in ((5, TREPPEN[0], gruben[0], "hohe Kante vorn, Abdeckung_vorn"),
                                     (6, TREPPEN[1], gruben[1], "hohe Kante hinten, Abdeckung_hinten")):
        if GRUBE_FRAESEN:
            dateien.append((f"{nr}_platte_stufen{ziffer}.nc", f"Platte: Stufen von Grube {ziffer} ({wo}), nach dem Fräsen", jobs,
                            [f"Erst die Fräsnut {ziffer} fräsen ({FRAESER_D:.0f} mm, {TREPPE_TIEFE:.0f} mm tief), "
                             "dann Platte wieder an den Anschlag, Autofokus.",
                             f"Stufen unter den Seiten der Spule und Ecken neben der Fräsnut, "
                             f"{len([j for j in jobs if j[0] is not None])} Durchgänge."] + stufen_hinweis))
        else:
            dateien.append((f"{nr}_platte_grube{ziffer}.nc", f"Platte: Grube {ziffer} ({wo})", jobs,
                            [f"Grube {ziffer}, {TREPPE_TIEFE:.0f} mm tief, {TREPPE_STUFEN} Durchgänge.",
                             f"Schacht {SCHACHT_BREITE} mm breit über die ganze Länge, Treppen unter den Seiten der Spule."]
                            + stufen_hinweis))
    print("Teststation, Laserdateien in", os.path.relpath(AUSGABE))
    gesamt = 0.0
    for datei, name, jobs, hinweise in dateien:
        txt, sek = gcode(name, jobs, hinweise)
        with open(os.path.join(AUSGABE, datei), "w") as fh:
            fh.write(txt)
        print(f"  {datei:24s} {sek / 60:5.1f} min (geschätzt, ohne Beschleunigung)")
        if datei.startswith(("3", "4", "5", "6")):
            gesamt += sek
    print(f"  Platte zusammen          {gesamt / 60:5.1f} min")

    teile = [
        ("Platte von oben, Lage wie auf der Maschine (Anschlag rechts unten), 1:1", PLATTE_L, PLATTE_B,
         [(ring, "#b04000", 0.12), (alle_bahnen(treppen), "#b04000", 0.12), (mark, "black", 0.3)]),
        ("Materialtest", 110, 60, [(alle_bahnen(test), "#b04000", 0.12)]),
        ("Passprobe", 50, 50, [(alle_bahnen(probe), "#b04000", 0.12)] +
         ([(passprobe_markierung(), "black", 0.3)] if GRUBE_FRAESEN else [])),
    ]
    with open(os.path.join(AUSGABE, "teststation.svg"), "w") as fh:
        fh.write(svg(teile))

    print(f"\nSpule {KIPPWINKEL:.0f}° geneigt, Gruben {TREPPE_TIEFE:.1f} mm tief ({TREPPE_STUFEN} Stufen zu {GRUBE_STUFE} mm), "
          f"v = {TREPPE_V[0]:.1f} bis {TREPPE_V[1]:.1f} mm")
    for ziffer, l in TREPPEN:
        d0, dn = l["durchgaenge"][0], l["durchgaenge"][-1]
        print(f"  Grube {ziffer} (hohe Kante {l['richtung']}): oben u = {l['treppe'][0]:.2f} bis {l['treppe'][1]:.2f} mm, "
              f"{'Platz für die Wicklung' if GRUBE_FRAESEN else 'Schacht'} u = {dn['mitte'][0]:.2f} bis {dn['mitte'][1]:.2f} mm ({dn['mitte'][1] - dn['mitte'][0]:.1f} breit), "
              f"Seiten oben u = {d0['seite'][0]:.2f} bis {d0['seite'][1]:.2f} mm")
        print(f"      obere Spulenkante bei u = {l['oben_u']:.1f} mm, {l['oben_z']:.1f} mm über der Platte"
              + (f" (Grube gemessen {GRUBE_TIEFE_GEMESSEN} mm)" if GRUBE_TIEFE_GEMESSEN else ""))
    if GRUBE_FRAESEN:
        for ziffer, l in TREPPEN:
            u_lo, u_hi, v_lo, v_hi = fraesnut(l, MV)
            n = len([j for j in grube_jobs(l, MV, "") if j[0] is not None])
            kante = u_hi if l["richtung"] == "vorn" else u_lo
            print(f"  Fräsnut {ziffer}: u = {u_lo:.2f} bis {u_hi:.2f} mm ({FRAESER_D:.0f} mm, Außenkante u = {kante:.2f}), "
                  f"eintauchen bei v = {v_lo:.1f} und {v_hi:.1f} mm, {TREPPE_TIEFE:.1f} mm tief; "
                  f"Laser danach {n} Durchgänge bis {n * GRUBE_STUFE:.1f} mm")
    print(f"  Wicklung unter {KIPPWINKEL:.0f}° waagerecht {2 * buendel_halb((1.0, 0.0)):.2f} mm breit, "
          f"Schacht {SCHACHT_BREITE} mm (Spiel {SCHACHT_BREITE / 2 - buendel_halb((1.0, 0.0)):.2f} je Seite)")
    print(f"  Rechtecknut: Außenkante {RING_RAND} mm von der Plattenkante, {RING_BREITE} breit, {RING_TIEFE} tief")
    print(f"Auf der Maschine: X von {-PLATTE_L:.0f} bis 0, Y von 0 bis {PLATTE_B:.0f} mm")


if __name__ == "__main__":
    main()
