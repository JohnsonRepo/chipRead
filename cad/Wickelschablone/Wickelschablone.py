# Wickelschablone.py – Schablone zum Wickeln einer Rechteckspule aus Kupferlackdraht
#
# Wunsch des Entwicklers 30.11.2026: ein druckbares Modell, um die Spule für die
# Türöffnung der Kastenfalle zu wickeln (docs/08, "Antenne an der Türöffnung").
# Gilt auch für die Probespule aus docs/06, Schritt 11, und für andere Rechteckspulen
# bis ca. 400 × 400 mm. SPULE unten wählt die Spule:
#   'kastenfalle'   Türspule der Kastenfalle 222 × 244 mm (Rev. 1, so gedruckt)
#   'vereinsfalle'  Spule 350 × 350 mm für ein Brett in der Türführung der Vereinsfalle
#                   (docs/05, Wunsch 30.11.2026)
# Nabe und Arme gehören zur Spulengröße (die Schlitze der Nabe zeigen zu den Ecken),
# die Kappen passen zu beiden.
#
#              Kappe (aufgesteckt)        Draufsicht, eine Ecke
#           ┌──────────┐                        ┌─────────────╮  ← Kappe, ragt 4 mm über
#   Draht ▓▓│  Pfosten │ Wickelraum 3 mm        │  Pfosten    │▓ ← Draht an der Wickelfläche
#        ═══╧══════════╧═══ Arm (Flansch)       │  20 × 20    │▓
#                                               └──┬───┬──────╯
#                                     Arm zur Nabe ╱   ╱
#
# Erzeugt ein neues Dokument (Bauteil, mehrere Körper):
#   - Nabe: Scheibe Ø 84 mit Achsloch für eine M8-Schraube oder Gewindestange, vier
#     Schlitzen für die Arme und Mutterntaschen M3 auf der Unterseite. Die Schablone
#     dreht sich lose auf der Achse, eine Umdrehung = eine Windung.
#   - Arm_1 bis Arm_4: von der Nabe zu den Ecken der Spule, am Ende ein Eckpfosten.
#     Seine zwei Außenseiten sind die Wickelflächen, der Arm darunter ist der untere
#     Flansch. Arm_1 und Arm_3 sind gleich, Arm_2 und Arm_4 ebenso (gespiegelt).
#     Je Arm ein Ankerloch Ø 3 für den Drahtanfang.
#   - Kappe_1 bis Kappe_4: oberer Flansch, wird mit Klemmrippen auf den Pfosten
#     gesteckt (Werte wie der Antennendeckel der Napfstation). Nach dem Wickeln
#     abziehen, dann lässt sich die Spule nach oben abheben.
#   - REF_Spule: das Drahtbündel, nur Ansicht, nicht drucken
#   - Bohrlehre_Nabe (ausgeblendet): Lochbild von Achse und M3-Schrauben
#
# Zwischen den Ecken liegt der Draht frei, dort wird das Bündel abgebunden.
# Kein Metall an der Spule nötig: Achse und Schrauben dürfen aus Stahl sein, die
# Schablone ist beim Messen nicht dabei.
#
# Koordinaten (mm): Nabenmitte im Ursprung, x = Spulenbreite (DRAHT_B), y = Spulenhöhe
# (DRAHT_H, im Stirnbrett senkrecht), z nach oben, Unterseite der Arme z = 0.
# Das Modell zeigt die Schablone zusammengebaut. Gedruckt wird jedes Teil einzeln
# (Lage im Bericht), zusammen ist sie größer als das Druckbett.
#
# Außerhalb von Fusion gestartet (python3 cad/Wickelschablone/Wickelschablone.py)
# rechnet das Skript nur die Maße und prüft Wände, Passungen und Druckbett.
#
# Daneben gehört die gleichnamige .manifest-Datei.

import math
import sys
import traceback

try:
    import adsk.core
    import adsk.fusion
except ImportError:            # außerhalb von Fusion: nur Maßprüfung
    adsk = None

SKRIPT_NAME = 'Wickelschablone'  # = Dateiname des Skripts
REVISION = 2                     # bei jeder Änderung hochzählen
# r1: Erste Fassung (30.11.2026): Nabe auf M8-Achse, vier Arme mit Eckpfosten (Ecken R 2,5),
#     aufgesteckte Kappen mit Klemmrippen, für die Türspule 222 x 244 mm (Drahtmitte).
# r2: Schalter SPULE (30.11.2026): zusätzlich 350 x 350 mm für die Vereinsfalle, mit 10 mm dicken
#     Armen (233 mm lang statt 151 mm) und eigener Nabe (Schlitze unter 45°). 'kastenfalle' wie r1.

# --- Spule ------------------------------------------------------------------------
SPULE = 'vereinsfalle'         # Schlüssel aus SPULEN
SPULEN = {
    # b x h = Drahtmitte (mm); n_start = Startwert für 590 µH (Modell, python3 sim/vergleich.py
    # --tuer bzw. --vereinstuer); n_wickeln = so viele wickeln, dann abnehmen; arm_d = Dicke der
    # Arme (lange Arme dicker, der Draht drückt außermittig auf die Pfosten); nut = Breite der Nut,
    # in die das Bündel später kommt (nur für die Prüfung), None = keine Nut
    'kastenfalle': dict(b=222.0, h=244.0, n_start=27, n_wickeln=30, arm_d=6.0, nut=3.0,
                        name='Türspule der Kastenfalle (docs/08)'),
    'vereinsfalle': dict(b=350.0, h=350.0, n_start=21, n_wickeln=24, arm_d=10.0, nut=None,
                         name='Brett in der Türführung der Vereinsfalle (docs/05)'),
}
DRAHT_B = SPULEN[SPULE]['b']   # Drahtmitte quer (x)
DRAHT_H = SPULEN[SPULE]['h']   # Drahtmitte hoch (y)
DRAHT_D = 0.30                 # Kupferlackdraht, blank
DRAHT_D_LACK = 0.33            # mit Lack (Grad 1)
N_START = SPULEN[SPULE]['n_start']
N_WICKELN = SPULEN[SPULE]['n_wickeln']
ZULEITUNG = 400.0              # Anfang und Ende je so lang stehen lassen
FUELLFAKTOR = 0.8              # gewickeltes Bündel: Anteil Draht gegenüber dichtester Lage
NUT_B = SPULEN[SPULE]['nut']   # Nut, in die das Bündel später kommt (nur für die Prüfung)

# --- Eckpfosten und Flansche --------------------------------------------------------
WICKEL_H = 3.0                 # Wickelraum zwischen Arm und Kappe (Bündelhöhe, = Nuttiefe im Holz minus Luft)
ECKE_R = 2.5                   # Radius der Wickelfläche in der Ecke (Bündel innen)
PFOSTEN_L = 20.0               # Pfosten: Kantenlänge, so lang führen die Wickelflächen den Draht
PFOSTEN_R = 1.0                # übrige senkrechte Kanten des Pfostens
BORD = 4.0                     # so weit ragen Arm und Kappe außen über die Wickelfläche

# --- Kappe (Klemmrippen wie ANT_DECKEL_* der Napfstation, dort mit PETG bestätigt) --
KAPPE_TASCHE = 1.6             # so tief steckt der Pfosten in der Kappe
KAPPE_DECKE = 1.6              # Kappe über der Tasche
KAPPE_WAND = 2.0               # Kappe innen über den Pfosten (dort mit dem Fingernagel abheben)
KAPPE_SPIEL = 0.15             # je Seite zwischen Pfosten und Tasche
KAPPE_PRESS = 0.15             # so weit drücken die Rippen in die Taschenwand
RIPPE_D = 1.0                  # Klemmrippen am Pfosten, je zwei an den zwei Innenseiten

# --- Arme und Nabe ------------------------------------------------------------------
ARM_D = SPULEN[SPULE]['arm_d'] # Dicke der Arme (= unterer Flansch)
ARM_B = 14.0                   # Breite der Arme
NABE_D = 84.0                  # Durchmesser der Nabe
NABE_UNTEN = 6.0               # Nabe reicht so weit unter die Arme (Boden der Schlitze, Mutterntaschen)
SCHLITZ_R = 16.0               # Armende im Schlitz, Abstand von der Achse (Anschlag, der Draht drückt den Arm hinein)
SCHLITZ_SPIEL = 0.2            # je Seite zwischen Arm und Schlitz
ACHSE_D = 8.4                  # Achsloch: M8-Schraube oder Gewindestange, läuft lose
SCHRAUBE_R = 29.0              # M3-Schraube durch Arm und Nabe, Abstand von der Achse
M3_LOCH = 3.4                  # Durchgang M3
MUTTER_SW = 5.8                # Mutterntasche M3: Schlüsselweite 5,5 + 0,3
MUTTER_T = 2.7                 # Mutterntasche: Mutter 2,4 + 0,3
ANKER_D = 3.0                  # Loch für den Drahtanfang
ANKER_R = 80.0                 # Ankerloch, Abstand von der Achse

# --- Sonstiges ----------------------------------------------------------------------
BOHRLEHRE_D = 2.0              # Dicke der Bohrlehre
BAURAUM = 250.0                # A1: 256, mit Rand
CU_RHO = 0.0175                # Ohm mm²/m

# Quadranten der Arme: (Vorzeichen x, Vorzeichen y, Nummer)
ARME = [(1, 1, 1), (-1, 1, 2), (-1, -1, 3), (1, -1, 4)]
MATERIAL_PRAEFIX = [('Nabe', 'PLA'), ('Arm_', 'PLA'), ('Kappe_', 'PLA'), ('Bohrlehre', 'PLA'),
                    ('REF_Spule', 'Copper')]


# =============================================================================
# Maße (ohne Fusion)
# =============================================================================

def schraube_m3():
    """Länge der M3-Schrauben durch Arm und Nabe bis in die Mutter (Normlängen)."""
    return next(l for l in (12, 16, 20, 25) if l >= ARM_D + NABE_UNTEN)


def buendel():
    """Dicke des Drahtbündels quer zur Wickelfläche (mm)."""
    return N_WICKELN * DRAHT_D_LACK ** 2 / (WICKEL_H * FUELLFAKTOR)


def rund_rechteck(x0, x1, y0, y1, radien):
    """Rechteck als Polygon (gegen den Uhrzeigersinn), Ecken gerundet.
    radien = (links unten, rechts unten, rechts oben, links oben)."""
    ecken = [((x0, y0), (1, 1), 180), ((x1, y0), (-1, 1), 270),
             ((x1, y1), (-1, -1), 0), ((x0, y1), (1, -1), 90)]
    punkte = []
    for ((ex, ey), (dx, dy), a0), r in zip(ecken, radien):
        if r <= 1e-9:
            punkte.append((ex, ey))
            continue
        cx, cy = ex + dx * r, ey + dy * r
        n = max(4, min(16, int(math.ceil(r * 2))))
        for i in range(n + 1):
            a = math.radians(a0 + 90.0 * i / n)
            punkte.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return punkte


def gedreht_rechteck(winkel, r0, r1, halb):
    """Streifen entlang der Richtung winkel (rad) von r0 bis r1, halbe Breite halb."""
    ux, uy = math.cos(winkel), math.sin(winkel)
    nx, ny = -uy, ux
    return [(r0 * ux - halb * nx, r0 * uy - halb * ny), (r1 * ux - halb * nx, r1 * uy - halb * ny),
            (r1 * ux + halb * nx, r1 * uy + halb * ny), (r0 * ux + halb * nx, r0 * uy + halb * ny)]


def sechseck(cx, cy, sw):
    r = sw / math.sqrt(3)
    return [(cx + r * math.cos(math.radians(60 * i)), cy + r * math.sin(math.radians(60 * i))) for i in range(6)]


def spiegeln(punkte, sx, sy):
    return [(sx * x, sy * y) for x, y in punkte]


def masse():
    """Alle Maße im ersten Quadranten (Arm_1); die anderen Arme sind gespiegelt."""
    b = buendel()
    xi, yi = (DRAHT_B - b) / 2, (DRAHT_H - b) / 2          # Wickelflächen (Innenseite des Bündels)
    L = PFOSTEN_L
    xc, yc = xi - L / 2, yi - L / 2                       # Pfostenmitte
    winkel = math.atan2(yc, xc)
    r_pfosten = math.hypot(xc, yc)
    z_kanal, z_kappe = ARM_D, ARM_D + WICKEL_H
    z_pfosten = z_kappe + KAPPE_TASCHE                    # Oberkante Pfosten = Decke der Tasche
    s = KAPPE_SPIEL
    m = {
        'b': b, 'xi': xi, 'yi': yi, 'winkel': winkel, 'r_pfosten': r_pfosten,
        'z_kanal': z_kanal, 'z_kappe': z_kappe, 'z_pfosten': z_pfosten,
        'z_kappe_oben': z_kappe + KAPPE_TASCHE + KAPPE_DECKE,
        # Arm: Steg von der Nabe zur Pfostenmitte, Kopf (unterer Flansch), Pfosten
        'steg': gedreht_rechteck(winkel, SCHLITZ_R, r_pfosten, ARM_B / 2),
        'kopf': rund_rechteck(xi - L, xi + BORD, yi - L, yi + BORD,
                              (PFOSTEN_R, PFOSTEN_R, ECKE_R + BORD, PFOSTEN_R)),
        'pfosten': rund_rechteck(xi - L, xi, yi - L, yi, (PFOSTEN_R, PFOSTEN_R, ECKE_R, PFOSTEN_R)),
        'kappe': rund_rechteck(xi - L - KAPPE_WAND, xi + BORD, yi - L - KAPPE_WAND, yi + BORD,
                               (KAPPE_WAND, KAPPE_WAND, ECKE_R + BORD, KAPPE_WAND)),
        'tasche': rund_rechteck(xi - L - s, xi + s, yi - L - s, yi + s,
                                (PFOSTEN_R + s, PFOSTEN_R + s, ECKE_R + s, PFOSTEN_R + s)),
        'schlitz': gedreht_rechteck(winkel, SCHLITZ_R - SCHLITZ_SPIEL, NABE_D / 2 + 2, ARM_B / 2 + SCHLITZ_SPIEL),
        'schraube': (SCHRAUBE_R * math.cos(winkel), SCHRAUBE_R * math.sin(winkel)),
        'anker': (ANKER_R * math.cos(winkel), ANKER_R * math.sin(winkel)),
    }
    # Klemmrippen an den zwei Innenseiten des Pfostens, Mitte so weit im Pfosten,
    # dass sie KAPPE_PRESS in die Taschenwand drücken
    k = RIPPE_D / 2 - s - KAPPE_PRESS
    m['rippen'] = ([(xi - L + k, yi - L + L * f) for f in (0.25, 0.75)] +
                   [(xi - L + L * f, yi - L + k) for f in (0.25, 0.75)])
    # Spule: Wickelfläche innen, Bündel außen
    m['spule_innen'] = rund_rechteck(-xi, xi, -yi, yi, (ECKE_R,) * 4)
    m['spule_aussen'] = rund_rechteck(-xi - b, xi + b, -yi - b, yi + b, (ECKE_R + b,) * 4)
    return m


def _bbox(*polygone):
    xs = [x for p in polygone for x, _ in p]
    ys = [y for p in polygone for _, y in p]
    return min(xs), max(xs), min(ys), max(ys)


def _abstand_punkt_strecke(p, a, b):
    ax, ay = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((p[0] - a[0]) * ax + (p[1] - a[1]) * ay) / (ax * ax + ay * ay)))
    return math.hypot(p[0] - a[0] - t * ax, p[1] - a[1] - t * ay)


def _innen(p, poly):
    """Punkt im Polygon (Strahlverfahren)."""
    x, y = p
    drin = False
    for i in range(len(poly)):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % len(poly)]
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            drin = not drin
    return drin


def pruefen():
    zeilen, fehler = [], []
    m = masse()
    b, xi, yi, w = m['b'], m['xi'], m['yi'], m['winkel']
    rc = ECKE_R + b / 2
    umfang = 2 * (DRAHT_B + DRAHT_H) - (8 - 2 * math.pi) * rc
    laenge = (N_WICKELN * umfang + 2 * ZULEITUNG) / 1000.0
    ohm = laenge * CU_RHO / (math.pi * (DRAHT_D / 2) ** 2)
    zeilen.append('Spule {!r}: {}'.format(SPULE, SPULEN[SPULE]['name']))
    zeilen.append('  Drahtmitte {:.0f} x {:.0f} mm, Ecken R {:.1f} (Bündel innen R {:.1f}), Umfang {:.0f} mm'.format(
        DRAHT_B, DRAHT_H, rc, ECKE_R, umfang))
    zeilen.append('  {} Windungen {:.2f} mm mit 2 x {:.0f} cm Zuleitung: {:.1f} m Draht, ca. {:.1f} Ohm '
                  '(Startwert {} Windungen für 590 µH)'.format(N_WICKELN, DRAHT_D, ZULEITUNG / 10, laenge, ohm, N_START))
    zeilen.append('  Wickelflächen {:.1f} x {:.1f} mm, Wickelraum {:.1f} mm hoch, Bündel ca. {:.1f} mm dick'.format(
        2 * xi, 2 * yi, WICKEL_H, b))

    # Wickelraum: Bündel bleibt unter dem Rand der Flansche
    if b > BORD - 1.0:
        fehler.append('Bündel {:.1f} mm dick, Flansche ragen nur {:.1f} mm über (BORD oder WICKEL_H erhöhen)'.format(b, BORD))
    # Bündel passt in eine eckig gefräste Nut NUT_B (Bündel mittig, innere Nutecke scharf)
    stoerung = math.sqrt(2) * (ECKE_R + b / 2 - (NUT_B or 0) / 2) - ECKE_R
    if NUT_B is None:
        pass
    elif b > NUT_B - 0.5:
        fehler.append('Bündel {:.1f} mm dick, Nut im Stirnbrett nur {:.1f} mm breit'.format(b, NUT_B))
    elif stoerung > 0.05:
        zeilen.append('  Hinweis: In einer eckig gefrästen {:.0f}-mm-Nut drückt die innere Nutecke {:.1f} mm ins Bündel, '
                      'Ecke der Nut runden oder ECKE_R kleiner'.format(NUT_B, stoerung))
    else:
        zeilen.append('  Das Bündel passt auch in die Ecken einer eckig gefrästen {:.0f}-mm-Nut'.format(NUT_B))
    if ECKE_R > PFOSTEN_L / 2 or ECKE_R < 2 * DRAHT_D:
        fehler.append('ECKE_R {:.1f} mm passt nicht zum Pfosten bzw. Draht'.format(ECKE_R))

    # Kappe und Klemmrippen
    for name, wert, mindest in (('Kappe innen über dem Pfosten', KAPPE_WAND - KAPPE_SPIEL, 1.6),
                                ('Kappe außen', BORD - KAPPE_SPIEL, 2.0),
                                ('Kappe über der Tasche', KAPPE_DECKE, 1.2),
                                ('Nabe: Wand zwischen Achsloch und Schlitz', SCHLITZ_R - SCHLITZ_SPIEL - ACHSE_D / 2, 4.0),
                                ('Nabe: Boden unter den Schlitzen über der Mutter', NABE_UNTEN - MUTTER_T, 2.5),
                                ('Nabe: Rand um die Mutter', NABE_D / 2 - SCHRAUBE_R - MUTTER_SW / math.sqrt(3), 3.0),
                                ('Arm um das Ankerloch', ARM_B / 2 - ANKER_D / 2, 4.0)):
        if wert < mindest - 1e-9:
            fehler.append('{}: {:.2f} mm (mindestens {:.1f})'.format(name, wert, mindest))
    rippe_raus = RIPPE_D / 2 - (RIPPE_D / 2 - KAPPE_SPIEL - KAPPE_PRESS)
    zeilen.append('Kappe: Spalt {:.2f} mm je Seite, {} Klemmrippen Ø {:.1f} stehen {:.2f} mm vor und drücken {:.2f} mm, '
                  'Pfosten steckt {:.1f} mm in der Kappe'.format(KAPPE_SPIEL, len(m['rippen']), RIPPE_D, rippe_raus,
                                                                   KAPPE_PRESS, KAPPE_TASCHE))

    # Schlitze der Nabe: Wand zwischen benachbarten Schlitzen
    winkel = [math.atan2(sy * math.sin(w), sx * math.cos(w)) for sx, sy, _ in ARME]
    schlitze = [spiegeln(m['schlitz'], sx, sy) for sx, sy, _ in ARME]
    wand = min(min(_abstand_punkt_strecke(p, a, c) for p in schlitze[i] for a, c in
                   zip(schlitze[(i + 1) % 4], schlitze[(i + 1) % 4][1:] + schlitze[(i + 1) % 4][:1]))
               for i in range(4))
    if wand < 3.0:
        fehler.append('Nabe: Schlitze nur {:.1f} mm auseinander'.format(wand))
    if not SCHLITZ_R < SCHRAUBE_R < NABE_D / 2 - MUTTER_SW:
        fehler.append('Nabe: M3-Schraube liegt nicht im Schlitz')
    zeilen.append('Nabe Ø {:.0f} x {:.0f} mm, Arme unter {:.1f}° / {:.1f}°, Wand zwischen den Schlitzen mindestens {:.1f} mm, '
                  'Achsloch Ø {:.1f}'.format(NABE_D, NABE_UNTEN + ARM_D, math.degrees(winkel[0]),
                                            math.degrees(winkel[1]) % 360, wand, ACHSE_D))
    zeilen.append('  M3-Schrauben {} mm lang (Arm {:.0f} + Nabe darunter {:.0f} mm)'.format(
        schraube_m3(), ARM_D, NABE_UNTEN))

    # Arm: Steg bleibt innerhalb der Wickelflächen, Ankerloch im Steg, Rippen am Pfosten
    if any(x > xi - 1 or y > yi - 1 for x, y in m['steg']):
        fehler.append('Arm: Steg ragt über die Wickelfläche hinaus')
    if not (NABE_D / 2 + 8 < ANKER_R < m['r_pfosten'] - PFOSTEN_L):
        fehler.append('Arm: Ankerloch liegt nicht frei am Steg')
    if not _innen(m['anker'], m['steg']):
        fehler.append('Arm: Ankerloch nicht im Steg')
    if m['r_pfosten'] - NABE_D / 2 < 20:
        fehler.append('Arm: Spule zu klein für die Nabe')
    ax0, ax1, ay0, ay1 = _bbox(m['steg'], m['kopf'])
    zeilen.append('Arm: {:.0f} x {:.0f} x {:.1f} mm (Lage wie im Modell), Steg {:.0f} mm lang'.format(
        ax1 - ax0, ay1 - ay0, m['z_pfosten'], m['r_pfosten'] - SCHLITZ_R))
    kx0, kx1, ky0, ky1 = _bbox(m['kappe'])
    zeilen.append('Kappe: {:.0f} x {:.0f} x {:.1f} mm'.format(kx1 - kx0, ky1 - ky0, KAPPE_TASCHE + KAPPE_DECKE))
    for name, gr in (('Arm', max(ax1 - ax0, ay1 - ay0)), ('Nabe', NABE_D)):
        if gr > BAURAUM:
            fehler.append('{} passt nicht auf das Druckbett ({:.0f} mm)'.format(name, gr))
    gx, gy = 2 * (xi + BORD), 2 * (yi + BORD)
    zeilen.append('Zusammengebaut {:.0f} x {:.0f} mm: Teile einzeln drucken'.format(gx, gy))
    # Keine Linie der Skizzen kürzer als 0,05 mm (Fusion bricht bei Nulllinien ab)
    for name in ('steg', 'kopf', 'pfosten', 'kappe', 'tasche', 'schlitz', 'spule_innen', 'spule_aussen'):
        p = m[name]
        kurz = min(math.hypot(x2 - x1, y2 - y1) for (x1, y1), (x2, y2) in zip(p, p[1:] + p[:1]))
        if kurz < 0.05:
            fehler.append('Skizze {}: Linie nur {:.3f} mm lang'.format(name, kurz))
    return zeilen, fehler


# =============================================================================
# Fusion
# =============================================================================

if adsk:
    NEU = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
    DAZU = adsk.fusion.FeatureOperations.JoinFeatureOperation
    WEG = adsk.fusion.FeatureOperations.CutFeatureOperation


def pt(x, y, z):
    """mm -> Point3D (cm)"""
    return adsk.core.Point3D.create(x / 10.0, y / 10.0, z / 10.0)


def VI(ausdruck):
    return adsk.core.ValueInput.createByString(ausdruck)


# --- Materialien (Standardblock, in jedem Skript identisch) ------------------
# Material im Design -> (Dichte in g/cm³, Suchnamen in den Fusion-Bibliotheken).
# Fusion zeigt Material- und Eigenschaftsnamen in der Sprache der Oberfläche,
# deshalb englische und deutsche Suchnamen (Reihenfolge = Vorrang). Leere Liste:
# eigenes Material als Kopie von MATERIAL_BASIS (PLA, PETG, ...). Wird ein
# Bibliotheksmaterial nicht gefunden, entsteht es ebenso als Kopie. Die Dichte
# wird immer auf den Tabellenwert gestellt und am ersten Körper nachgemessen
# (Masse / Volumen, beides in der API in kg und cm³ dokumentiert). Damit stimmt
# die Masse auch dann, wenn die Optik nicht passt. Alles, was nicht wie geplant
# lief, steht im Validierungsbericht mit "!" ganz oben.
# Ändern nur über `python3 cad/standardbloecke.py --von <Skript>` (übernimmt den
# Block in alle Skripte und testet ihn ohne Fusion).
MATERIALIEN = {
    'PLA':           (1.24, []),
    'PETG':          (1.27, []),
    'Polycarbonat':  (1.20, []),
    'Spanplatte':    (0.65, []),
    'ABS Plastic':   (1.06, ['ABS Plastic', 'ABS-Kunststoff', 'Kunststoff ABS', 'Plastic ABS', 'ABS']),
    'Copper':        (8.96, ['Copper', 'Kupfer']),
    'Ceramic':       (2.40, ['Ceramic', 'Keramik', 'Porcelain', 'Porzellan']),
    'Glass':         (2.50, ['Glass', 'Glas']),
    'Aluminum 6061': (2.70, ['Aluminum 6061', 'Aluminium 6061', 'Aluminum', 'Aluminium']),
    'Steel':         (7.85, ['Steel', 'Stahl']),
}
MATERIAL_BASIS = 'ABS Plastic'        # Vorlage für Kopien
DICHTE_ID = 'structural_Density'      # ID der Dichte (ihr Name ist übersetzt)
_MAT = {'index': None, 'bibliotheken': '', 'status': {}, 'warnungen': []}


def material_zuweisen(app, design, ziel, name):
    """Setzt das Material `name` (Schlüssel aus MATERIALIEN oder ein Name aus der
    Bibliothek) auf `ziel` (BRepBody oder Component). Gibt das Material zurück,
    None nur, wenn gar keins zugewiesen werden konnte. Bricht nie ab, Probleme
    stehen im Validierungsbericht."""
    try:
        mat = _mat_im_design(design, name)
        neu = mat is None
        if neu:
            mat = _material_anlegen(app, design, ziel, name)
            if mat is None:
                return None
        elif name not in _MAT['status']:
            _MAT['status'][name] = 'war schon im Design'
        ziel.material = mat
        if neu:
            _dichte_einstellen(mat, ziel, name)
        return mat
    except Exception as e:
        _mat_warnung('! {}: Zuweisung gescheitert ({}), Fusion-Standard bleibt'.format(name, e))
        return None


def _material_anlegen(app, design, ziel, name):
    """Kopiert das Material aus der Bibliothek ins Design, sonst eine Kopie der Vorlage."""
    dichte, suchnamen = MATERIALIEN.get(name, (None, [name]))
    if suchnamen:
        treffer = _bibliotheksmaterial(app, suchnamen)
        if treffer:
            _MAT['status'][name] = "'{}' aus {}".format(treffer[0].name, treffer[1])
            return design.materials.addByCopy(treffer[0], name)
        if dichte is None:
            _mat_warnung('! {}: weder in MATERIALIEN noch in der Bibliothek, Fusion-Standard bleibt. '
                         'Bibliotheken: {}'.format(name, _MAT['bibliotheken']))
            return None
    vorlage = _bibliotheksmaterial(app, MATERIALIEN[MATERIAL_BASIS][1])
    if vorlage:
        herkunft = "Kopie von '{}' aus {}".format(vorlage[0].name, vorlage[1])
        vorlage = vorlage[0]
    else:
        vorlage = ziel.material         # Bibliothek unbrauchbar: bisheriges Material kopieren
        herkunft = "Kopie von '{}' (Material des Körpers)".format(vorlage.name)
        _mat_warnung('! {} nicht in der Bibliothek gefunden, Kopien entstehen aus dem Fusion-Standard '
                     '(Masse stimmt, Optik nicht). Bibliotheken: {}'.format(MATERIAL_BASIS, _MAT['bibliotheken']))
    if suchnamen:
        _mat_warnung('{} nicht in der Bibliothek (gesucht: {}), stattdessen {}. Masse stimmt, Optik nicht.'.format(
            name, ', '.join(suchnamen), herkunft))
        if _MAT['index']:
            _mat_warnung('   Bibliotheken: {}. Materialnamen z. B.: {}'.format(_MAT['bibliotheken'], _mat_beispiele()))
    _MAT['status'][name] = herkunft
    return design.materials.addByCopy(vorlage, name)


def _dichte_einstellen(mat, ziel, name):
    """Stellt die Dichte auf den Tabellenwert: am Körper messen, dann im Verhältnis
    skalieren. So ist die Einheit der Eigenschaft egal."""
    soll = MATERIALIEN.get(name, (None,))[0]
    if soll is None:
        return
    try:
        prop, ist = _dichte_eigenschaft(mat), _dichte(ziel.physicalProperties)
        if prop is None or not ist:
            raise ValueError('keine Dichte-Eigenschaft' if prop is None else 'Körper ohne Masse oder Volumen')
        if abs(ist / soll - 1) > 0.005:
            prop.value = prop.value * soll / ist
            _MAT['status'][name] += ', Dichte {:.2f} -> {:.2f} g/cm³'.format(ist, soll)
    except Exception as e:
        _mat_warnung('! {}: Dichte nicht einstellbar ({}), Masse prüfen'.format(name, e))


def _dichte_eigenschaft(mat):
    props = mat.materialProperties
    try:
        p = props.itemById(DICHTE_ID)
    except Exception:
        p = None
    for i in range(0 if p else props.count):
        q = props.item(i)
        if 'density' in (q.id or '').lower() or (q.name or '').lower() in ('density', 'dichte'):
            p = q
            break
    return adsk.core.FloatProperty.cast(p) if p else None


def _dichte(pp):
    """Dichte in g/cm³ aus den physikalischen Eigenschaften (Masse kg, Volumen cm³)."""
    return pp.mass * 1000.0 / pp.volume if pp.volume > 1e-9 else None


def _mat_im_design(design, name):
    try:
        return design.materials.itemByName(name)
    except Exception:
        return None


def _mat_norm(text):
    """Kleinbuchstaben, Satzzeichen als Leerzeichen: 'ABS-Kunststoff' -> 'abs kunststoff'."""
    return ' '.join(''.join(c if c.isalnum() else ' ' for c in str(text).lower()).split())


def _bibliotheksindex(app):
    """Alle Materialien aller geladenen Bibliotheken, einmal je Lauf gelesen."""
    if _MAT['index'] is None:
        _MAT['index'], info = [], []
        try:
            libs = app.materialLibraries
            for k in range(libs.count):
                lib = libs.item(k)
                try:
                    mats, nativ = lib.materials, bool(lib.isNative)
                    for i in range(mats.count):
                        m = mats.item(i)
                        _MAT['index'].append((_mat_norm(m.name), m, "'{}'".format(lib.name), nativ))
                    info.append("'{}' ({} Materialien{})".format(lib.name, mats.count,
                                                                ', mitgeliefert' if nativ else ''))
                except Exception as e:
                    info.append("'{}' (nicht lesbar: {})".format(lib.name, e))
        except Exception as e:
            info.append('materialLibraries nicht lesbar: {}'.format(e))
        _MAT['bibliotheken'] = ', '.join(info) or 'keine geladen'
    return _MAT['index']


def _bibliotheksmaterial(app, suchnamen):
    """(Material, Bibliothek) zum ersten passenden Suchnamen oder None. Je Suchname:
    gleicher Name (ohne Groß-/Kleinschreibung und Satzzeichen), dann alle Wörter
    enthalten, dann (ab 5 Zeichen) als Teilwort. Mitgelieferte Bibliotheken und
    kürzere Namen gehen vor ('Copper' vor 'Copper Alloy')."""
    index = _bibliotheksindex(app)
    for s in suchnamen:
        n = _mat_norm(s)
        w = set(n.split())
        for passt in (lambda m: m == n, lambda m: w <= set(m.split()), lambda m: len(n) >= 5 and n in m):
            treffer = [e for e in index if passt(e[0])]
            if treffer:
                e = min(treffer, key=lambda e: (not e[3], len(e[0]), e[0]))
                return e[1], e[2]
    return None


def _mat_beispiele(anzahl=15):
    """Einige Materialnamen der Bibliotheken, damit man Sprache und Schreibweise sieht."""
    namen = sorted(set(e[1].name for e in _MAT['index']))
    return ', '.join(namen[:anzahl]) + (', ...' if len(namen) > anzahl else '')


def _mat_warnung(text):
    if text not in _MAT['warnungen']:
        _MAT['warnungen'].append(text)


def material_pruefen(koerper, pp):
    """Für den Validierungsbericht: ('Material Dichte', Problem oder None)."""
    try:
        name, dichte = koerper.material.name, _dichte(pp)
        text = '{} {}'.format(name, '(ohne Volumen)' if dichte is None else '{:.2f} g/cm³'.format(dichte))
        soll = MATERIALIEN.get(name, (None,))[0]
        if name not in _MAT['status']:
            return text, 'kein Material zugewiesen, Fusion-Standard'
        if soll and dichte is not None and abs(dichte / soll - 1) > 0.03:
            return text, 'Dichte {:.2f} statt {:.2f} g/cm³'.format(dichte, soll)
        return text, None
    except Exception as e:
        return 'Material ?', 'Material nicht lesbar ({})'.format(e)


def material_zusammenfassung(probleme):
    """(Warnzeilen für den Kopf, Herkunft für den Schluss) des Berichts. Setzt den
    Stand danach zurück, damit ein neuer Lauf frisch beginnt."""
    warnungen = list(_MAT['warnungen'])
    if probleme:
        warnungen.append('! {} Körper mit falscher Dichte oder ohne Material:'.format(len(probleme)))
        warnungen += ['   ' + p for p in probleme[:12]] + (['   ...'] if len(probleme) > 12 else [])
    herkunft = ['Materialien: ' + '; '.join('{} = {}'.format(n, t) for n, t in sorted(_MAT['status'].items()))
                ] if _MAT['status'] else []
    _MAT.update(index=None, bibliotheken='', status={}, warnungen=[])
    return warnungen, herkunft
# -----------------------------------------------------------------------------

# --- Validierung (Standardblock, in jedem Skript identisch) -------------------
def validierungs_bericht(app, design, ui, hinweise=None):
    """Meldet am Skriptende alle Körper mit Masse, Material, Dichte und Abmessungen
    per messageBox. Materialprobleme (Zeilen mit "!") stehen ganz oben, woher die
    Materialien kommen, ganz unten. Scheitert nie – Validierung darf das Skript
    nicht abbrechen."""
    try:
        zeilen, probleme = [], []
        comps = design.allComponents
        for k in range(comps.count):
            comp = comps.item(k)
            for i in range(comp.bRepBodies.count):
                b = comp.bRepBodies.item(i)
                bb = b.boundingBox
                gr = ((bb.maxPoint.x - bb.minPoint.x) * 10,
                      (bb.maxPoint.y - bb.minPoint.y) * 10,
                      (bb.maxPoint.z - bb.minPoint.z) * 10)
                praefix = '' if comps.count == 1 else comp.name + ' > '
                status = '' if b.isLightBulbOn else '  [ausgeblendet]'
                pp = b.physicalProperties
                mat, problem = material_pruefen(b, pp)
                if problem:
                    probleme.append('{}{}: {} ({})'.format(praefix, b.name, problem, mat))
                zeilen.append('{}{}: {:.1f} g, {}, {:.0f} x {:.0f} x {:.0f} mm{}'.format(
                    praefix, b.name, pp.mass * 1000, mat, gr[0], gr[1], gr[2], status))
        warnungen, herkunft = material_zusammenfassung(probleme)
        kopf = ['{} (Rev. {})'.format(SKRIPT_NAME, REVISION), '']
        if warnungen:
            kopf += warnungen + ['']
        zeilen = kopf + zeilen
        if hinweise:
            zeilen += [''] + list(hinweise)
        if herkunft:
            zeilen += [''] + herkunft
        ui.messageBox('\n'.join(zeilen), 'Validierung')
    except:
        pass
# -----------------------------------------------------------------------------


def kleinstes_profil(sk):
    return min((sk.profiles.item(i) for i in range(sk.profiles.count)),
               key=lambda p: p.areaProperties().area)


class Bauer:
    def __init__(self, design, root):
        self.design, self.root = design, root
        self.feats = root.features
        self.warnungen = []

    def skizze(self, name):
        sk = self.root.sketches.add(self.root.xYConstructionPlane)
        sk.name = name
        return sk

    def _polylinie(self, sk, punkte):
        """Geschlossenes Polygon aus Linien, die Endpunkte sind verbunden."""
        linien = sk.sketchCurves.sketchLines
        ps = [pt(x, y, 0) for x, y in punkte]
        erste = vorige = None
        for i in range(len(ps)):
            start = vorige.endSketchPoint if vorige else ps[0]
            ende = erste.startSketchPoint if (erste and i == len(ps) - 1) else ps[(i + 1) % len(ps)]
            l = linien.addByTwoPoints(start, ende)
            erste = erste or l
            vorige = l

    def prisma(self, name, punkte, z0, z1, op=None, koerper=None):
        """Polygon (mm, xy) von z0 bis z1 extrudieren. op None = neuer Körper."""
        sk = self.skizze(name)
        self._polylinie(sk, punkte)
        return self._hoch(sk, kleinstes_profil(sk), name, z0, z1, op, koerper)

    def ring(self, name, aussen, innen, z0, z1):
        """Fläche zwischen zwei Polygonen extrudieren, neuer Körper."""
        sk = self.skizze(name)
        self._polylinie(sk, aussen)
        self._polylinie(sk, innen)
        return self._hoch(sk, kleinstes_profil(sk), name, z0, z1, None, None)

    def zylinder(self, name, cx, cy, d, z0, z1, op=None, koerper=None):
        sk = self.skizze(name)
        sk.sketchCurves.sketchCircles.addByCenterRadius(pt(cx, cy, 0), d / 20.0)
        return self._hoch(sk, kleinstes_profil(sk), name, z0, z1, op, koerper)

    def _hoch(self, sk, profil, name, z0, z1, op, koerper):
        ei = self.feats.extrudeFeatures.createInput(profil, op if op is not None else NEU)
        if abs(z0) > 1e-9:
            ei.startExtent = adsk.fusion.OffsetStartDefinition.create(VI('{} mm'.format(z0)))
        ei.setDistanceExtent(False, VI('{} mm'.format(z1 - z0)))
        if koerper is not None:
            ei.participantBodies = [koerper]
        f = self.feats.extrudeFeatures.add(ei)
        if op is None:
            f.bodies.item(0).name = name
            return f.bodies.item(0)
        return f


def nabe_bauen(b, m):
    n = b.zylinder('Nabe', 0, 0, NABE_D, -NABE_UNTEN, ARM_D)
    b.zylinder('Nabe_Achsloch', 0, 0, ACHSE_D, -NABE_UNTEN - 1, ARM_D + 1, WEG, n)
    for sx, sy, _ in ARME:
        b.prisma('Nabe_Schlitz', spiegeln(m['schlitz'], sx, sy), 0, ARM_D + 1, WEG, n)
        x, y = m['schraube']
        b.zylinder('Nabe_Schraube', sx * x, sy * y, M3_LOCH, -NABE_UNTEN - 1, ARM_D + 1, WEG, n)
        b.prisma('Nabe_Mutter', sechseck(sx * x, sy * y, MUTTER_SW), -NABE_UNTEN - 1, -NABE_UNTEN + MUTTER_T, WEG, n)
    return n


def arm_bauen(b, m, sx, sy, nr):
    a = b.prisma('Arm_{}'.format(nr), spiegeln(m['steg'], sx, sy), 0, ARM_D)
    b.prisma('Arm_Kopf', spiegeln(m['kopf'], sx, sy), 0, ARM_D, DAZU, a)
    b.prisma('Arm_Pfosten', spiegeln(m['pfosten'], sx, sy), ARM_D - 0.01, m['z_pfosten'], DAZU, a)
    for x, y in m['rippen']:
        b.zylinder('Arm_Rippe', sx * x, sy * y, RIPPE_D, m['z_kappe'], m['z_pfosten'], DAZU, a)
    x, y = m['schraube']
    b.zylinder('Arm_Schraube', sx * x, sy * y, M3_LOCH, -1, ARM_D + 1, WEG, a)
    x, y = m['anker']
    b.zylinder('Arm_Anker', sx * x, sy * y, ANKER_D, -1, ARM_D + 1, WEG, a)
    return a


def kappe_bauen(b, m, sx, sy, nr):
    k = b.prisma('Kappe_{}'.format(nr), spiegeln(m['kappe'], sx, sy), m['z_kappe'], m['z_kappe_oben'])
    b.prisma('Kappe_Tasche', spiegeln(m['tasche'], sx, sy), m['z_kappe'] - 1, m['z_pfosten'], WEG, k)
    return k


def bohrlehre_bauen(b, m):
    z0 = -NABE_UNTEN - 20
    lehre = b.zylinder('Bohrlehre_Nabe', 0, 0, NABE_D, z0, z0 + BOHRLEHRE_D)
    b.zylinder('Bohrlehre_Achse', 0, 0, ACHSE_D, z0 - 1, z0 + BOHRLEHRE_D + 1, WEG, lehre)
    for sx, sy, _ in ARME:
        x, y = m['schraube']
        b.zylinder('Bohrlehre_Loch', sx * x, sy * y, M3_LOCH, z0 - 1, z0 + BOHRLEHRE_D + 1, WEG, lehre)
    lehre.isLightBulbOn = False
    return lehre


def hinweise(m):
    return [
        'Drucken (PLA reicht, Schicht 0,2 mm, ohne Stützen, je Teil einzeln oder mehrere auf einer Platte): '
        'Arme flach wie im Modell, Pfosten nach oben. Nabe mit der Unterseite (Mutterntaschen) aufs Bett. '
        'Kappen umgedreht, Oberseite aufs Bett. Arm_1 = Arm_3 und Arm_2 = Arm_4, die beiden Paare sind '
        'gespiegelt. REF_Spule nicht drucken, Bohrlehre_Nabe (ausgeblendet) nur zum Prüfen der Löcher.',
        'Spule {!r} ({}). Nabe und Arme gehören zu dieser Spulengröße, die Kappen passen zu jeder. '
        'Für die andere Spule SPULE oben im Skript umstellen.'.format(SPULE, SPULEN[SPULE]['name']),
        'Kaufteile: 4 Schrauben M3 x {} mit 4 Muttern M3; Achse M8 (Schraube M8 x 60 oder Gewindestange) '
        'mit 2 Muttern und 2 Scheiben.'.format(schraube_m3()),
        'Zusammenbau: Muttern von unten in die Nabe drücken, Arme von oben in die Schlitze legen (Ankerloch '
        'zur Nabe hin), M3 x {} von oben durch Arm und Nabe. Auf die M8-Achse stecken, die Schablone muss sich '
        'lose drehen, Achse in den Schraubstock. Der Draht drückt die Arme beim Wickeln gegen den Anschlag.'
        .format(schraube_m3()),
        'Wickeln: Kappen abziehen. Drahtanfang {:.0f} cm stehen lassen, durch ein Ankerloch fädeln und mit '
        'Klebeband am Arm sichern. Kappen aufstecken. Drahtrolle auf einen Stift, damit sie sich dreht (Draht '
        'nie über die Rollenkante abziehen). {} Windungen = {} Umdrehungen, unter leichtem, gleichmäßigem Zug, '
        'Strichliste führen. Ende {:.0f} cm stehen lassen.'.format(ZULEITUNG / 10, N_WICKELN, N_WICKELN,
                                                                  ZULEITUNG / 10),
        'Abbinden: an jeder Seite zwischen den Pfosten 2-3 Stellen mit Kapton- oder Isolierband. Kappen abziehen '
        '(Fingernagel unter den inneren Rand), Spule nach oben abheben, die Ecken abbinden. Zuleitung verdrillen.',
        'Abgleichen und einbauen wie in docs/08 ("Antenne an der Türöffnung") bzw. docs/05 (Vereinsfalle): '
        'Windungen bis zur Induktivität der Originalantenne abnehmen (eine Windung ca. {:.0f} %), fein über die '
        'Kondensatoren des Moduls, eingebaut nachstimmen. Neben Metall bei 100 kHz messen, nicht bei 1 kHz.'
        .format(((N_START + 1) ** 2 / N_START ** 2 - 1) * 100),
        'Kappe zu stramm: KAPPE_PRESS auf 0,1 senken, zu lose: auf 0,2 erhöhen. Andere Spule: einen Eintrag in '
        'SPULEN anlegen, SPULE darauf stellen und neu laufen lassen.',
    ]


def run(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface
        zeilen, fehler = pruefen()
        if fehler:
            ui.messageBox('Maße passen nicht:\n' + '\n'.join(fehler), SKRIPT_NAME)
            return

        doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        try:
            doc.name = '{}_{}_r{}'.format(SKRIPT_NAME, SPULE, REVISION)
        except RuntimeError:
            pass
        design = adsk.fusion.Design.cast(app.activeProduct)
        design.designType = adsk.fusion.DesignTypes.ParametricDesignType
        root = design.rootComponent
        b = Bauer(design, root)
        m = masse()

        nabe_bauen(b, m)
        for sx, sy, nr in ARME:
            arm_bauen(b, m, sx, sy, nr)
            kappe_bauen(b, m, sx, sy, nr)
        b.ring('REF_Spule', m['spule_aussen'], m['spule_innen'], m['z_kanal'], m['z_kappe'])
        bohrlehre_bauen(b, m)

        for i in range(root.bRepBodies.count):
            k = root.bRepBodies.item(i)
            for praefix, mat in MATERIAL_PRAEFIX:
                if k.name.startswith(praefix):
                    material_zuweisen(app, design, k, mat)
                    break
        app.activeViewport.fit()
        validierungs_bericht(app, design, ui, zeilen + [''] + hinweise(m) + b.warnungen)

    except:
        if ui:
            ui.messageBox('Skript fehlgeschlagen:\n{}'.format(traceback.format_exc()))


if __name__ == '__main__' and adsk is None:
    z, f = pruefen()
    print('\n'.join(z))
    print('\n'.join('FEHLER: ' + x for x in f) if f else 'Prüfung bestanden')
    sys.exit(1 if f else 0)
