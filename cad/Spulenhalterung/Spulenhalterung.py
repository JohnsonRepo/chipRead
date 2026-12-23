# Spulenhalterung.py – Druckzeit-optimierte, katzensichere Einlege-Halterung 360 × 350 mm
#
# Konstruiert einen auf minimale Druckzeit und geringes Gewicht optimierten, rundum
# katzensicher geschlossenen Hohlrahmen zum Einlegen einer fertig gewickelten Rechteckspule
# (Standard: 360 × 350 mm = 50,2 cm Diagonale, 2 mm Dicke, 30 mm Tiefe, mit großzügigem
# Einlegespiel) für den Bambu Lab A1 (256 × 256 × 256 mm).
#
# Warum diese Bauweise ca. 75 % Druckzeit spart:
#   - 2,4-mm-Dünnwand-U-Profil (= 6 durchgehende Wandlinien bei 0,4-mm-Düse, 0 % Infill!).
#   - Bündig einrastender 2,0-mm-Klemmdeckel mit Klemmrippen (keine Zwischenflansche,
#     keine hohen Steckzapfen, keine 16 Einzelkeile nötig).
#   - Lokale Verbindungsblöcke nur an den Segmentstößen und Standfuß-Aufnahmen.
#   - Schmale L-Segmente (nur 11,3 mm Profilbreite) lassen sich auf dem A1-Druckbett
#     platzsparend ineinander verschachteln (Gesamtgewicht nur ca. 420 g statt > 1,5 kg).
#
#   Querschnitt durch das geschlossene Kastenprofil (Einlegen von rechts/oben)
#
#                2,0 mm Deckel (bündig versenkt, mit Klemmrippen, katzensicher!)
#                    ▼
#        ┌──────────╦═╦──────────┐  z = 36,0 mm
#        │ 2,4 mm   ╚╦╝   2,4 mm │
#        │ Innenwand ║  Außenwand│  ◄── 6,5 mm breite × 32,0 mm tiefe Spulenkammer
#        │ (glatt)  ▓▓▓          │      (für 2 mm dicke × 30 mm breite Spule + reichlich Spiel)
#        │          ▓▓▓          │
#        └───────────────────────┘  z = 0,0 mm (2,0 mm geschlossener Boden)
#
# Erzeugt ein neues Dokument mit den druckbaren Komponenten (PETG) und REF_Spule (Kupfer):
#   - Rahmen_A (Unten-Links 180°) und Rahmen_A_oben (Oben-Rechts 0°): U-Kanal mit
#     Schwalbenschwanz-Zapfen außen, Boden-Puzzlenase, Standfuß-/Aufhängelasche und
#     0,45-mm-Ausbrechmembran für die Zuleitung.
#   - Rahmen_B (Unten-Rechts 180°) und Rahmen_B_oben (Oben-Links 0°): gespiegeltes Gegenstück
#     mit Schwalbenschwanz-Taschen.
#   - Deckel_A, Deckel_B (unten) und Deckel_A_oben, Deckel_B_oben (lokal auf z = 0): 2,0 mm
#     flache Klemmdeckel mit Klemmrippen (0,15 mm Spiel, 0,15 mm Pressung wie bei
#     Napfstation/Wickelschablone) und Hebelkerbe.
#   - Rev. 5: Die oberen Teile (_oben) haben um OBEN_LAENGER (12 mm) längere senkrechte Schenkel,
#     die Nut ist dadurch 12 mm höher. Die unteren Teile sind dieselben wie in Rev. 3 und
#     bleiben (schon gedruckt). Mit OBEN_LAENGER = 0 sind oben und unten wieder gleich (je 2 ×
#     Rahmen_A, Rahmen_B, Deckel_A, Deckel_B wie Rev. 3).
#   - Standfuss (2 ×): gewichtsoptimierter Fachwerk-Standfuß (greift an den Außenlaschen an,
#     ohne die Spulenkammer zu öffnen).
#   - Verbindungskeil (4 ×): bündiger Riegelstift für die 4 Schwalbenschwanz-Stöße.
#   - Riegel_Standfuss (2 ×): werkzeugloser Snap-Fit-Steckriegel für die 2 Standfüße.
#   - REF_Spule: Platzhalter der eingelegten 360 × 350 × 30 mm Spule (nur Ansicht).
#   - Elektronikbox (Rev. 4, Schalter ELEKTRONIKBOX): Kasten für Akku, ESP32 und Lesemodul oben
#     auf dem Rahmen. Hält wie die Standfüße: zwei Klauen umgreifen die beiden oberen Laschen,
#     je ein Riegel_Standfuss geht quer durch Klaue, Laschenschlitz und Klaue (also 4 Riegel).
#     Darunter ein Tunnel über den oberen Schenkel (Laschen, Verbindermuffe, Zuleitung aus der
#     Ausbrechmembran), unten 45° zur vollen Tiefe, so druckt die Box aufrecht ohne Stützen.
#     Akkuplatte (NP-F) an einer Längswand, Deckel mit Kragen und 4 Einschmelzgewinden M3 wie bei
#     der Napfstation. Dazu Elektronikbox_Deckel und die Platzhalter REF_Akkuplatte, REF_NPF750.
#
#     Querschnitt durch die Box an einer Lasche (Blick entlang des Schenkels)
#
#              ┌──────────────────────────────┐  Deckel mit Kragen, 4 x M3
#              │  Akkuplatte ▓  NP-F750 ░░░   │
#              │             ▓  ░░░░░░░░░░░   │
#              │             ▓                │
#              └╲                            ╱┘  45°: druckt ohne Stützen
#                ╲___________  ____________╱
#           Riegel ══╪═══╪══════════╪═══╪══►    Klaue | Lasche mit Schlitz | Klaue
#                    │   │▒ Lasche ▒│   │
#                    │   └──────────┘   │       Tunnelwand reicht 5 mm über den Rahmen
#                    │   │  Rahmen  │   │
#
# Außerhalb von Fusion gestartet (python3 cad/Spulenhalterung/Spulenhalterung.py) rechnet das
# Skript die Maße, das Einlegespiel, die geschätzte PETG-Masse und prüft den A1-Bauraum, mit
# --schnitt zeichnet es Schnitte der Elektronikbox nach cad/Spulenhalterung/schnitt_elektronikbox.svg.
#
# Daneben gehört die gleichnamige .manifest-Datei.

import math
import os
import sys
import traceback

try:
    import adsk.core
    import adsk.fusion
except ImportError:            # außerhalb von Fusion: nur Maßprüfung
    adsk = None

SKRIPT_NAME = 'Spulenhalterung'  # = Dateiname des Skripts
REVISION = 5                     # bei jeder Änderung hochzählen
# r1: Erste Fassung (01.12.2026): massiver Wickelkörper 350 x 350 x 30 mm zum direkten Bewickeln.
# r2: Rundum katzensichere Kapselung (01.12.2026) mit separater L-Haube im Labyrinthfalz.
# r3: Druckzeit-Optimierung für fertig gewickelte Einlegespule 360 x 350 mm, 2 mm Dicke
#     (01.12.2026): 2,4-mm-Dünnwand-Hohlrahmen (0 % Infill), bündige 2-mm-Klemmdeckel mit
#     Klemmrippen, Paar-Symmetrie Rahmen_A/B für Rechteckmaße und Fachwerk-Standfüße (~75 %
#     weniger Druckzeit und Material).
# r4: Elektronikbox auf dem oberen Schenkel (02.12.2026, Wunsch des Entwicklers: Kasten für die
#     Elektronik wie die Box der Napfstation, aber mit dem Mechanismus der Standfüße). Klauen an
#     den beiden oberen Laschen mit Riegel_Standfuss, Tunnel über Muffe und Zuleitung, Akkuplatte,
#     Deckel mit 4 x M3. Rahmen, Deckel, Standfuß und Riegel unverändert wie r3.
# r5: Nut 12 mm höher (02.12.2026, Rückmeldung des Entwicklers: die Breite passt, in der Höhe wird
#     die Spule im gedruckten Rahmen zusammengedrückt; Wunsch: nur eine Seite ändern, damit nicht
#     alle vier Rahmenteile neu gedruckt werden müssen). Nur die oberen Teile werden länger:
#     Rahmen_A_oben, Rahmen_B_oben und ihre Deckel_A_oben, Deckel_B_oben haben je 12 mm längere
#     senkrechte Schenkel (OBEN_LAENGER). Die Stöße an den Seiten bleiben bei y = 0, unten passen
#     die gedruckten Rahmen_A, Rahmen_B, Deckel_A, Deckel_B, Standfüße, Keile und Riegel
#     unverändert. Die Elektronikbox sitzt 12 mm höher, sonst wie r4.

STL_EXPORT = False               # True: schreibt die Druckteile als STL in EXPORT_ORDNER
EXPORT_ORDNER = os.path.expanduser('~/Desktop/FusionExport/Spulenhalterung')

# --- Spulen- & Rahmenmaße (mm, werden in Fusion auch als Benutzerparameter angelegt) -
SPULE_B = 360.0                  # Außenmaß der fertigen Rechteckspule quer (36 cm)
SPULE_H = 350.0                  # Außenmaß hoch, nach dem die UNTEREN Rahmenteile gebaut sind (Rev. 3, gedruckt)
OBEN_LAENGER = 12.0              # Rev. 5: obere Rahmenteile und Deckel mit so viel längeren senkrechten Schenkeln,
                                 # die Nut wird so viel höher (Spule ca. 362 statt 350 mm); 0 = oben wie unten
SPULE_DICKE = 2.0                # gemessene Dicke des Drahtbündels (2 mm, für Spielberechnung)
NUT_SPIEL_AUSSEN = 2.0           # radiales Einlegespiel außen je Seite (Nut außen = 364 x 354 mm)
NUT_BREITE = 6.5                 # Gesamtbreite der Spulennut (2 mm Spule -> 4,5 mm Gesamtspiel)
NUT_TIEFE = 32.0                 # Tiefe der Spulennut (30 mm = 3 cm Spule + 2 mm Tiefenspiel)
ECKE_R = 40.0                    # sanfter Eckradius (Nut-Außenwand) für fertig gebogene Spulen

WAND_D = 2.4                     # 6 Wandlinien à 0,4 mm -> 0 % langsames Infill, katzensicher!
BODEN_D = 2.0                    # geschlossener Kammerboden (z = 0 .. 2,0 mm)
DECKEL_D = 2.0                   # bündig versenkter Klemmdeckel
DECKEL_SPIEL = 0.15              # Spalt je Seite am Klemmdeckel (wie Napfstation)
DECKEL_PRESS = 0.15              # Übermaß der Klemmrippen am Deckelsteg (in PETG bewährt)
STECK_SPIEL = 0.20               # Spiel je Seite für Schwalbenschwanz- und Steckverbinder

FUSS_SPANNWEITE = 136.0          # Standfuß-Länge quer zur Spulenebene
FUSS_FREI = 24.0                 # Bodenfreiheit unter dem Rahmen im Stand
BAURAUM = 250.0                  # Bambu Lab A1: 256 x 256 x 256 mm, mit Sicherheitsrand

# --- Elektronikbox auf dem oberen Schenkel (Rev. 4, Wunsch des Entwicklers 02.12.2026) ---------
# Eigenes System der Box (so wird sie auch gedruckt): x entlang des oberen Schenkels (Mitte = 0),
# y quer zur Spulenebene (Mitte der Rahmendicke = 0), z nach oben ab der Außenseite des oberen
# Schenkels. Die Box sitzt mittig. Zwei Klauen umgreifen die oberen Laschen bei x = ±s_foot_x wie
# die Backen des Standfußes, die Box liegt mit zwei Auflagen auf den Laschen, je ein
# Riegel_Standfuss hält sie (Klauen außen genauso weit auseinander wie am Standfuß).
ELEKTRONIKBOX = True             # False: nur die Spulenhalterung wie Rev. 3
BOX_L = 210.0                    # Länge entlang des Schenkels, reicht über beide Laschen (Klauen bis ±101,7)
BOX_D = 90.0                     # Tiefe quer zur Spulenebene, mittig über dem Rahmen (Akku 71 mm tief)
BOX_INNEN_H = 84.0               # Innenhöhe vom Boden über dem Tunnel bis zur Oberkante (Deckel liegt darauf)
BOX_WAND = 2.4                   # wie der Rahmen: 6 Wandlinien
BOX_BODEN = 2.0                  # Decke des Tunnels = Boden der Box
BOX_LUFT_MUFFE = 1.5             # Tunneldecke über der Verbindermuffe (die Brücke hängt beim Druck etwas durch)
BOX_SPIEL = 0.3                  # Spalt je Seite zwischen Tunnelwand und Rahmenfläche (210 mm lang, etwas mehr als 0,2)
BOX_UEBERDECKUNG = 5.0           # so weit reichen die Tunnelwände an den Rahmenflächen hinunter
KLAUE_B = 16.0                   # Breite der Klauen und Auflagen entlang des Schenkels (wie der Standfuß dick ist)
KLAUE_LOCH_UNTEN = 0.5           # Riegelloch in der Klaue nach unten länger: hängt die Auflage (Brücke) durch,
                                 # sitzt die Box höher, der Riegel klemmt trotzdem nicht
KABEL_DURCHLASS = 12.0           # Breite der Durchlässe in der Tunneldecke über der Ausbrechmembran (bei ±s_cable_x)
BOX_ECKE_R = 3.0                 # senkrechte Außenkanten (wie die Box der Napfstation)
BOX_DECKEL_D = 2.0
KRAGEN_H, KRAGEN_B = 3.0, 1.6    # Kragen des Deckels greift innen in die Box
KRAGEN_SPIEL = 0.2               # je Seite zwischen Kragen und Wand

# Deckel verschrauben wie bei der Napfstation (Rev. 22): vier Einschmelzgewinde in Domen in den Ecken,
# die Dome enden unter dem Kragen, unten 45° schräg. Maße der Einsätze aus dem Datenblatt (ruthex).
EINSATZ = (4.0, 5.7)             # M3 (ruthex RX-M3 x 5,7): Einpressbohrung Ø, Länge des Einsatzes
EINSATZ_TIEFE = 7.5              # Sackloch: Länge + 1,8
EINSATZ_FASE = 0.4               # oben Ø + 0,8 so tief, zum Ansetzen
EINSATZ_DOM = (10.0, 9.5)        # Dom: Länge (x), Breite ab der Längswand (y)
DECKEL_LOCH = 3.4                # Durchgang M3 im Deckel
SCHRAUBE_DECKEL = 'M3 x 10'      # Deckel 2 + Spalt 3,5 + 4,5 im Einsatz

# Akkuplatte wie bei der Napfstation (gemessen 27.11.2026): hochkant an einer Längswand (y > 0), lange
# Seite waagerecht, M6 von außen durch die Wand in ihr Innengewinde, zwei Stützen darunter. Sie steht
# auf der Seite ohne genutzten Kabeldurchlass (x < 0), ESP32 und Lesemodul kommen auf die andere Hälfte.
AKKUPLATTE = (92.0, 52.0, 23.0)  # Länge (x), Höhe (z), Dicke (y), ohne Akku
AKKU_STAPEL = 71.0               # Platte mit NP-F750 aufgesteckt
AKKU_NPF = (70.6, 38.2)          # NP-F750 Länge, Breite (Sony-Maß), nur für den Platzhalter
AKKU_X = -44.0                   # Mitte der Platte entlang des Schenkels
AKKU_LUFT = 0.7                  # Unterkante der Platte über dem Ende der Schräge
AKKU_ABNEHMEN = 5.0              # so weit wird der Akku zum Abnehmen von der Platte gezogen, dann nach oben
M6_LOCH = 6.8                    # Durchgang für die Schraube der Akkuplatte
STUETZE = (12.0, 8.0)            # Stützen unter der Platte: Tiefe ab der Wand (y), Breite (x)
STUETZE_RAND = 4.0               # Stützen so weit von den Enden der Platte nach innen

# Nur für die Abschätzung der Standsicherheit (nicht gewogen)
AKKU_MASSE = 0.23                # kg: NP-F750 ca. 0,17 + Akkuplatte ca. 0,06 (geschätzt)
ELEKTRONIK_MASSE = 0.06          # kg: ESP32, Lesemodul, Kabel (geschätzt)
SPULE_MASSE = 0.03               # kg: ca. 24 Windungen 0,3 mm Kupferlackdraht (geschätzt)
PETG_DICHTE = 1.27               # g/cm³

MATERIAL_PRAEFIX = [
    ('Rahmen_', 'PETG'),
    ('Deckel_', 'PETG'),
    ('Standfuss', 'PETG'),
    ('Verbindungskeil', 'PETG'),
    ('Riegel_', 'PETG'),
    ('Elektronikbox', 'PETG'),
    ('REF_Spule', 'Copper'),
    ('REF_Akkuplatte', 'ABS Plastic'),
    ('REF_NPF750', 'ABS Plastic'),
]


# =============================================================================
# Maße und Prüfung (ohne Fusion)
# =============================================================================

def abgeleitete_masse(
    coil_width=SPULE_B,
    coil_height=SPULE_H,
    outer_play=NUT_SPIEL_AUSSEN,
    slot_width=NUT_BREITE,
    slot_depth=NUT_TIEFE,
    corner_radius=ECKE_R,
    wall_thick=WAND_D,
    floor_thick=BODEN_D,
    lid_thick=DECKEL_D,
    clearance=STECK_SPIEL,
    foot_span=FUSS_SPANNWEITE,
    foot_drop=FUSS_FREI,
    top_extra=OBEN_LAENGER,
):
    """Berechnet alle abgeleiteten Geometriegrößen (in mm) aus den Grundparametern.

    Die Maße gelten für die unteren Rahmenteile. p['oben'] enthält dieselben Größen für die oberen
    Teile (Rev. 5): Sie sind wie für eine um 2 * top_extra höhere Spule gebaut, also mit um
    top_extra längeren senkrechten Schenkeln; der Stoß an den Seiten bleibt bei y = 0. Ohne
    top_extra ist p['oben'] dasselbe Wörterbuch wie p.
    """
    hx_slot_out = coil_width / 2.0 + outer_play
    hy_slot_out = coil_height / 2.0 + outer_play
    hx_slot_in = hx_slot_out - slot_width
    hy_slot_in = hy_slot_out - slot_width

    hx_in = hx_slot_in - wall_thick
    hy_in = hy_slot_in - wall_thick
    hx_out = hx_slot_out + wall_thick
    hy_out = hy_slot_out + wall_thick

    cx = hx_slot_out - corner_radius
    cy = hy_slot_out - corner_radius

    lid_shelf = max(0.8, min(1.0, wall_thick * 0.42))
    r_frame_in = corner_radius - slot_width - wall_thick
    r_slot_in = corner_radius - slot_width
    r_slot_out = corner_radius
    r_frame_out = corner_radius + wall_thick
    r_lid_in = r_slot_in - lid_shelf
    r_lid_out = r_slot_out + lid_shelf

    H_total = floor_thick + slot_depth + lid_thick
    lid_tongue_h = min(2.6, slot_depth * 0.4)

    boss_extra = 10.4
    boss_flat = 14.0
    L_dove = 10.0
    L_floor_tab = 5.5

    s_cable_x = 58.0
    s_foot_x = min(cx - 22.0, max(78.0, cx * 0.66))

    d = {
        'coil_width': coil_width,
        'coil_height': coil_height,
        'outer_play': outer_play,
        'slot_width': slot_width,
        'slot_depth': slot_depth,
        'corner_radius': corner_radius,
        'wall_thick': wall_thick,
        'floor_thick': floor_thick,
        'lid_thick': lid_thick,
        'lid_shelf': lid_shelf,
        'lid_tongue_h': lid_tongue_h,
        'clearance': clearance,
        'foot_span': foot_span,
        'foot_drop': foot_drop,
        'hx_slot_out': hx_slot_out,
        'hy_slot_out': hy_slot_out,
        'hx_slot_in': hx_slot_in,
        'hy_slot_in': hy_slot_in,
        'hx_in': hx_in,
        'hy_in': hy_in,
        'hx_out': hx_out,
        'hy_out': hy_out,
        'cx': cx,
        'cy': cy,
        'r_frame_in': r_frame_in,
        'r_slot_in': r_slot_in,
        'r_slot_out': r_slot_out,
        'r_frame_out': r_frame_out,
        'r_lid_in': r_lid_in,
        'r_lid_out': r_lid_out,
        'H_total': H_total,
        # Äußere Schwalbenschwanz-Muffe + Boden-Puzzlenase
        'boss_extra': boss_extra,
        'boss_flat': boss_flat,
        'L_dove': L_dove,
        'w_neck_dove': 3.6,
        'w_head_dove': 5.6,
        'd_pin': 5.0,
        'w_pin_hole': 3.6,
        'h_pin_rect': 3.8,
        'z_pin_bot': max(floor_thick + 2.0, H_total * 0.38),
        'L_floor_tab': L_floor_tab,
        'w_neck_floor': 2.8,
        'w_head_floor': 4.4,
        # Außenlasche für Standfuß & Aufhängung + Zuleitungs-Ausbrechmembran
        's_cable_x': s_cable_x,
        'knockout_wall': 0.45,
        's_foot_x': s_foot_x,
        'lug_extra': 7.6,
        'lug_flat': 18.0,
        'w_foot_slot': 7.6,
        'h_foot_slot': 3.6,
        'foot_thick': 16.0,
        'jaw_wall': 6.5,
    }
    d['top_extra'] = top_extra
    if abs(top_extra) < 1e-9:
        d['oben'] = d
    else:
        d['oben'] = abgeleitete_masse(
            coil_width, coil_height + 2.0 * top_extra, outer_play, slot_width, slot_depth, corner_radius,
            wall_thick, floor_thick, lid_thick, clearance, foot_span, foot_drop, top_extra=0.0)
    return d


def standfuss_profil_pts(p):
    """2D-Außenkontur des gewichtsoptimierten Standfußes auf der XY-Ebene."""
    half_open = (p['H_total'] / 2.0) + p['clearance']
    jaw_out = half_open + p['jaw_wall']
    jaw_top = p['lug_extra'] - 0.3
    half_span = p['foot_span'] / 2.0
    y_bot = -p['foot_drop']
    pad_w = 26.0
    arch_inset = pad_w + 5.0
    return [
        (-half_open, 0.0, 0.0),
        (-half_open, jaw_top, 0.0),
        (-jaw_out, jaw_top, 0.0),
        (-jaw_out, 0.0, 0.0),
        (-half_span, y_bot + 6.5, 0.0),
        (-half_span, y_bot, 0.0),
        (-half_span + pad_w, y_bot, 0.0),
        (-half_span + arch_inset, y_bot + 5.0, 0.0),
        (half_span - arch_inset, y_bot + 5.0, 0.0),
        (half_span - pad_w, y_bot, 0.0),
        (half_span, y_bot, 0.0),
        (half_span, y_bot + 6.5, 0.0),
        (jaw_out, 0.0, 0.0),
        (jaw_out, jaw_top, 0.0),
        (half_open, jaw_top, 0.0),
        (half_open, 0.0, 0.0),
    ]


def standfuss_truss_windows(p):
    """Zwei Dreiecks-Fachwerkfenster im Standfuß (spart Gewicht und Infill-Zeit)."""
    half_open = (p['H_total'] / 2.0) + p['clearance']
    jaw_out = half_open + p['jaw_wall']
    half_span = p['foot_span'] / 2.0
    y_bot = -p['foot_drop']
    x_in = jaw_out - 1.0
    x_out = half_span - 9.0
    return [
        [(-x_in, -4.5, 0.0), (-x_out, y_bot + 5.5, 0.0), (-x_in, y_bot + 5.5, 0.0)],
        [(x_in, -4.5, 0.0), (x_in, y_bot + 5.5, 0.0), (x_out, y_bot + 5.5, 0.0)],
    ]


# --- Elektronikbox (Rev. 4): Geometrie ohne Fusion -------------------------------
# Fusion-Aufbau, Prüfung und die Schnittzeichnung (--schnitt) nutzen dieselben Funktionen.

def box_masse(p):
    """Maße der Elektronikbox im System der Box (mm, siehe Parameterblock)."""
    hz = p['H_total'] / 2.0
    g = {'hz': hz}
    g['t_in'] = hz + BOX_SPIEL                   # Tunnel innen (halbe Breite)
    g['t_out'] = g['t_in'] + BOX_WAND            # Tunnelwand außen
    # Klauen außen wie die Backen des Standfußes, dann passt derselbe Riegel_Standfuss
    g['k_out'] = hz + p['clearance'] + p['jaw_wall']
    g['riegel_l'] = p['H_total'] + 2.0 * p['clearance'] + 2.0 * p['jaw_wall']
    g['d2'] = BOX_D / 2.0
    g['di2'] = g['d2'] - BOX_WAND
    g['x2'] = BOX_L / 2.0
    g['xi2'] = g['x2'] - BOX_WAND
    g['z_nb'] = -BOX_UEBERDECKUNG                # Unterkante der Tunnelwände und Klauen
    g['z_tc'] = p['boss_extra'] + BOX_LUFT_MUFFE  # Tunneldecke unten
    g['z_cf'] = g['z_tc'] + BOX_BODEN            # Boden innen über dem Tunnel
    g['z_sl'] = g['z_cf'] + (g['d2'] - g['t_out'])   # Schräge außen erreicht die volle Tiefe
    g['f'] = g['t_out'] - BOX_WAND * math.sqrt(2.0)  # halbe Breite des ebenen Bodens innen
    g['z_sli'] = g['z_cf'] + (g['di2'] - g['f'])    # Schräge innen erreicht die Längswand
    g['z_top'] = g['z_cf'] + BOX_INNEN_H
    g['z_kl'] = g['z_cf'] + (g['k_out'] - g['t_out'])  # Klaue außen oben (liegt auf der Schräge)
    # Laschen, Schlitz und Riegel (Maße des Rahmens)
    g['x_lasche'] = p['s_foot_x']
    zs = p['lug_extra'] * 0.52                   # Mitte des Laschenschlitzes über der Rahmenoberseite
    g['z_schlitz'] = (zs - p['h_foot_slot'] / 2.0, zs + p['h_foot_slot'] / 2.0)
    g['z_loch'] = (g['z_schlitz'][0] - KLAUE_LOCH_UNTEN, g['z_schlitz'][1])
    g['riegel_d'] = p['h_foot_slot'] - 1.5 * p['clearance']     # Dicke des Riegels (wie build_riegel_standfuss)
    g['z_auflage'] = p['lug_extra']              # die Box liegt auf den Laschen
    # Kabeldurchlass über der Ausbrechmembran in Rahmen_A (beide Seiten, falls die Box gedreht sitzt)
    g['x_kabel'] = p['s_cable_x']
    g['y_kabel'] = g['f'] - 0.3
    z0 = p['floor_thick'] + 1.0                  # Membran: Höhe über der Rahmenunterseite wie in Rahmen_A
    g['membran_y'] = (hz - (z0 + 4.0 + 2.1), hz - z0)
    return g


def box_profil_aussen(g):
    """Außenkontur im Querschnitt (y, z): Tunnelwände unten, 45° zur vollen Tiefe, senkrecht bis oben."""
    t, d, zc = g['t_out'], g['d2'], g['z_cf']
    return [(-t, g['z_nb']), (t, g['z_nb']), (t, zc), (d, g['z_sl']), (d, g['z_top']),
            (-d, g['z_top']), (-d, g['z_sl']), (-t, zc)]


def box_profil_innen(g, oben=1.0):
    """Innenraum im Querschnitt (y, z), überall BOX_WAND von der Außenkontur, oben `oben` darüber."""
    f, di, zc = g['f'], g['di2'], g['z_cf']
    return [(-f, zc), (f, zc), (di, g['z_sli']), (di, g['z_top'] + oben), (-di, g['z_top'] + oben),
            (-di, g['z_sli'])]


def box_profil_tunnel(g):
    return [(-g['t_in'], g['z_nb'] - 1.0), (g['t_in'], g['z_nb'] - 1.0), (g['t_in'], g['z_tc']),
            (-g['t_in'], g['z_tc'])]


def box_profil_klaue(g, s):
    """Klaue auf der Seite s (+1/-1) im Querschnitt: von der Tunnelwand innen bis außen wie der Standfuß,
    oben 0,5 mm in die Schräge hinein (Überlappung für das Vereinen, bleibt in der Wand)."""
    return [(s * g['t_in'], g['z_nb']), (s * g['k_out'], g['z_nb']), (s * g['k_out'], g['z_kl'] + 0.5),
            (s * g['t_out'], g['z_cf'] + 0.5), (s * g['t_in'], g['z_cf'] + 0.5)]


def schraege_innen(g, y):
    """Höhe der Innenfläche bei y (ebener Boden, dann 45° bis zur Längswand)."""
    return g['z_cf'] + min(max(0.0, abs(y) - g['f']), g['di2'] - g['f'])


def box_dome(g):
    """Dome der Einschmelzgewinde in den vier Ecken: Mittelpunkte (x, y) und Höhen."""
    lx, by = EINSATZ_DOM
    zt = g['z_top'] - KRAGEN_H - 0.5             # unter dem Kragen des Deckels
    zg = zt - (EINSATZ_TIEFE + 1.5)              # gerader Teil
    d = {'z_oben': zt, 'z_gerade': zg, 'z_unten': zg - by, 'punkte': [], 'x': []}
    for sx in (1, -1):
        x_a, x_b = sorted((sx * (g['xi2'] + 0.01), sx * (g['xi2'] - lx)))
        for sy in (1, -1):
            d['punkte'].append((sx * (g['xi2'] - lx / 2.0), sy * (g['di2'] - by / 2.0)))
            d['x'].append(((x_a, x_b), sy))
    return d


def box_profil_dom(g, d, sy):
    lx, by = EINSATZ_DOM
    yw, yi = sy * (g['di2'] + 0.01), sy * (g['di2'] - by)
    return [(yw, d['z_oben']), (yi, d['z_oben']), (yi, d['z_gerade']), (yw, d['z_unten'] - 0.01)]


def box_akku(g):
    """Akkuplatte, NP-F750 und Stützen als ((x0, x1), (y0, y1), (z0, z1)) im System der Box."""
    pl, ph, pd = AKKUPLATTE
    al, ab = AKKU_NPF
    yw = g['di2']
    zp = g['z_sli'] + AKKU_LUFT
    a = {'platte': ((AKKU_X - pl / 2.0, AKKU_X + pl / 2.0), (yw - pd, yw), (zp, zp + ph))}
    zm = zp + ph / 2.0
    a['npf'] = ((AKKU_X - al / 2.0, AKKU_X + al / 2.0), (yw - AKKU_STAPEL, yw - pd), (zm - ab / 2.0, zm + ab / 2.0))
    a['loch'] = (AKKU_X, zm)
    x0, x1 = a['platte'][0]
    a['stuetzen_x'] = [(x0 + STUETZE_RAND, x0 + STUETZE_RAND + STUETZE[1]),
                       (x1 - STUETZE_RAND - STUETZE[1], x1 - STUETZE_RAND)]
    a['stuetze_y'] = (yw - STUETZE[0], yw + 0.01)
    a['abnehmen_y'] = yw - AKKU_STAPEL - AKKU_ABNEHMEN
    return a


def box_profil_stuetze(g, a):
    """Stütze unter der Akkuplatte im Querschnitt: unten 0,5 mm in die Schräge, oben bis an die Platte."""
    y0, y1 = a['stuetze_y']
    zp = a['platte'][2][0]
    return [(y0, schraege_innen(g, y0) - 0.5), (y1, schraege_innen(g, y1) - 0.5), (y1, zp), (y0, zp)]


def _flaeche_schwerpunkt(pts):
    """Fläche (mm²) und Schwerpunkt (y, z) eines einfachen Polygons."""
    a = cy = cz = 0.0
    for (y0, z0), (y1, z1) in zip(pts, pts[1:] + pts[:1]):
        k = y0 * z1 - y1 * z0
        a += k
        cy += (y0 + y1) * k
        cz += (z0 + z1) * k
    a *= 0.5
    if abs(a) < 1e-12:
        return 0.0, (0.0, 0.0)
    return abs(a), (cy / (6.0 * a), cz / (6.0 * a))


def box_volumen(p, g=None):
    """Grobe Volumina (cm³) und Schwerpunkthöhe (z, mm) von Box und Deckel."""
    g = g or box_masse(p)
    teile = []                                   # (Volumen mm³, z-Schwerpunkt)
    a, (_, z) = _flaeche_schwerpunkt(box_profil_aussen(g))
    teile.append((a * BOX_L, z))
    a, (_, z) = _flaeche_schwerpunkt(box_profil_innen(g, oben=0.0))
    teile.append((-a * (BOX_L - 2.0 * BOX_WAND), z))
    a, (_, z) = _flaeche_schwerpunkt([(y, max(zz, g['z_nb'])) for y, zz in box_profil_tunnel(g)])
    teile.append((-a * BOX_L, z))
    for s in (1, -1):
        a, (_, z) = _flaeche_schwerpunkt(box_profil_klaue(g, s))
        ad, _ = _flaeche_schwerpunkt([(s * g['t_in'], g['z_nb']), (s * g['t_out'], g['z_nb']),
                                      (s * g['t_out'], g['z_cf']), (s * g['t_in'], g['z_cf'])])
        teile.append((2.0 * (a - ad) * KLAUE_B, z))
    teile.append((2.0 * KLAUE_B * 2.0 * g['t_in'] * (g['z_tc'] - g['z_auflage']), (g['z_tc'] + g['z_auflage']) / 2.0))
    d = box_dome(g)
    lx, by = EINSATZ_DOM
    teile.append((4.0 * lx * (by * (d['z_oben'] - d['z_gerade']) + 0.5 * by * by), d['z_gerade']))
    v = sum(t[0] for t in teile)
    z_s = sum(t[0] * t[1] for t in teile) / v
    deckel = (BOX_L * BOX_D * BOX_DECKEL_D
              + 2.0 * (2.0 * g['xi2'] + 2.0 * g['di2']) * KRAGEN_B * KRAGEN_H)
    return v / 1000.0, z_s, deckel / 1000.0


def masse_viertel(q):
    """Geschätzte PETG-Masse (g) eines Rahmenteils und seines Deckels (q = p oder p['oben'])."""
    viertel_l_cm = ((q['cx'] + q['cy']) + 0.5 * math.pi * q['corner_radius']) / 10.0
    querschnitt_u_cm2 = (
        (q['hx_out'] - q['hx_in']) * q['floor_thick']
        + 2.0 * q['wall_thick'] * (q['slot_depth'] + q['lid_thick'])
        - 2.0 * q['lid_shelf'] * q['lid_thick']
    ) / 100.0
    rahmen = (querschnitt_u_cm2 * viertel_l_cm + 3.8) * PETG_DICHTE
    deckel = (((q['slot_width'] + 2 * q['lid_shelf']) * q['lid_thick'] + 2.4 * q['lid_tongue_h'])
              / 100.0 * viertel_l_cm) * PETG_DICHTE
    return rahmen, deckel


def masse_spulenhalterung(p):
    """Geschätzte PETG-Masse (g) der Spulenhalterung ohne Box: Rahmen, Deckel, Füße, Keile, Riegel."""
    # je zwei Rahmenteile mit Deckel unten (p) und oben (p['oben'], ab Rev. 5 länger)
    return 2.0 * sum(masse_viertel(p)) + 2.0 * sum(masse_viertel(p['oben'])) + 42.0


def standsicherheit(p, g=None):
    """Kippwinkel quer zur Spulenebene (über die Standfüße) mit Box, Akku und Elektronik."""
    g = g or box_masse(p)
    h0 = p['hy_out'] + p['lug_extra'] + p['foot_drop']   # Stoß der Rahmenteile an den Seiten (y = 0) über dem Boden
    h_rahmen = h0 + p['top_extra'] / 2.0                 # Rahmenmitte (ab Rev. 5 ist die obere Hälfte länger)
    h_box = h0 + p['oben']['hy_out']                     # Oberseite des oberen Schenkels
    v_box, z_box, v_deckel = box_volumen(p, g)
    a = box_akku(g)
    teile = [  # (kg, Höhe über dem Boden in mm)
        (masse_spulenhalterung(p) / 1000.0 + SPULE_MASSE, h_rahmen),
        ((v_box + v_deckel) * PETG_DICHTE / 1000.0, h_box + z_box),
        (AKKU_MASSE, h_box + (a['platte'][2][0] + a['platte'][2][1]) / 2.0),
        (ELEKTRONIK_MASSE, h_box + g['z_cf'] + 10.0),
    ]
    m = sum(t[0] for t in teile)
    h = sum(t[0] * t[1] for t in teile) / m
    halb = p['foot_span'] / 2.0
    h_oben = h_box + g['z_top'] + BOX_DECKEL_D
    return {
        'masse': m, 'h': h, 'winkel': math.degrees(math.atan2(halb, h)),
        'winkel_ohne': math.degrees(math.atan2(halb, h_rahmen)),
        'kraft_oben': m * 9.81 * halb / h_oben, 'h_oben': h_oben,
        'spannweite_20': 2.0 * h * math.tan(math.radians(20.0)),
    }


def rahmen_a_oben(p):
    """Name des oberen Rahmen_A (rechts oben, unter der Elektronikbox)."""
    return 'Rahmen_A_oben' if p['oben'] is not p else 'Rahmen_A'


def box_pruefen(p):
    """Prüft die Elektronikbox gegen Rahmen, Standfuß-Mechanismus, Akku und Druckbett."""
    g = box_masse(p)
    a = box_akku(g)
    d = box_dome(g)
    zeilen, fehler = [], []
    hoehe = g['z_top'] - g['z_nb']
    zeilen.append('Elektronikbox {:.0f} x {:.0f} x {:.1f} mm (Klauen bis {:.1f} mm unter der Rahmenoberseite), '
                  'innen {:.0f} x {:.0f} mm, Boden {:.1f} mm, Oberkante {:.1f} mm über dem Rahmen'.format(
                      BOX_L, BOX_D, hoehe, -g['z_nb'], 2 * g['xi2'], 2 * g['di2'], g['z_cf'], g['z_top']))
    v_box, _, v_deckel = box_volumen(p, g)
    zeilen.append('  Masse ca. {:.0f} g PETG (Box) + {:.0f} g (Deckel), Bauraum Box {:.0f} x {:.0f} x {:.1f} mm, '
                  'aufrecht ohne Stützen'.format(v_box * PETG_DICHTE, v_deckel * PETG_DICHTE, BOX_L, BOX_D, hoehe))
    for name, bx, by, bz in (('Elektronikbox', BOX_L, BOX_D, hoehe),
                             ('Elektronikbox_Deckel', BOX_L, BOX_D, BOX_DECKEL_D + KRAGEN_H)):
        if max(bx, by, bz) > BAURAUM:
            fehler.append('{} überschreitet den Bauraum ({:.0f} x {:.0f} x {:.1f} mm)'.format(name, bx, by, bz))

    # Mechanismus wie am Standfuß
    if abs(2.0 * g['k_out'] - g['riegel_l']) > 1e-6:
        fehler.append('Klauen außen {:.2f} mm, Riegel_Standfuss braucht {:.2f} mm'.format(2 * g['k_out'], g['riegel_l']))
    if g['k_out'] - g['t_in'] < 4.0:
        fehler.append('Klaue nur {:.1f} mm dick'.format(g['k_out'] - g['t_in']))
    if g['k_out'] <= g['t_out']:
        fehler.append('Klaue nicht dicker als die Tunnelwand')
    zeilen.append('  Klauen bei x = ±{:.2f} mm, {:.1f} mm dick, außen {:.1f} mm auseinander = Riegel_Standfuss '
                  '(2 zusätzliche drucken)'.format(g['x_lasche'], g['k_out'] - g['t_in'], 2 * g['k_out']))
    if KLAUE_B > p['lug_flat'] + 1e-9:
        fehler.append('Auflage {:.1f} mm breiter als die Lasche oben ({:.1f} mm)'.format(KLAUE_B, p['lug_flat']))
    if g['x_lasche'] + KLAUE_B / 2.0 > g['x2'] + 1e-9:
        fehler.append('Klaue ragt über das Ende der Box hinaus')
    if g['x2'] > p['cx'] + 1e-9:
        fehler.append('Box länger als der gerade Teil des oberen Schenkels ({:.0f} mm)'.format(2 * p['cx']))
    luft_muffe = g['z_tc'] - p['boss_extra']
    if luft_muffe < 1.0 - 1e-9:
        fehler.append('Tunneldecke nur {:.1f} mm über der Verbindermuffe'.format(luft_muffe))
    if g['z_tc'] <= g['z_auflage']:
        fehler.append('Tunneldecke liegt nicht über den Laschen')
    lo, hi = g['z_loch']
    so, sh = g['z_schlitz']
    if lo > so + 1e-9 or hi < sh - 1e-9:
        fehler.append('Riegelloch der Klaue deckt den Laschenschlitz nicht')
    spiel_riegel = (sh - so - g['riegel_d']) / 2.0
    zeilen.append('  Riegelloch z {:.2f}–{:.2f} mm über dem Rahmen, Laschenschlitz {:.2f}–{:.2f} mm, Riegel {:.1f} mm dick '
                  '({:.2f} mm Spiel je Seite im Schlitz; Box darf bis {:.1f} mm höher sitzen)'.format(
                      lo, hi, so, sh, g['riegel_d'], spiel_riegel, KLAUE_LOCH_UNTEN + spiel_riegel))
    # Platz für Kopf und Federzunge des Riegels unter der Schräge
    z_riegel_oben = (so + sh) / 2.0 + g['riegel_d'] / 2.0
    platz = g['z_cf'] + (g['k_out'] + 6.0 - g['t_out']) - z_riegel_oben
    zeilen.append('  Über Riegelkopf und Federzunge {:.0f} mm frei bis zur Schräge, Tunneldecke {:.1f} mm über der Muffe, '
                  'Brücke {:.1f} mm'.format(platz, luft_muffe, 2 * g['t_in']))
    if platz < 8.0:
        fehler.append('Unter der Schräge nur {:.1f} mm über dem Riegel'.format(platz))
    # Kabeldurchlass über der Ausbrechmembran
    m0, m1 = g['membran_y']
    if not (max(abs(m0), abs(m1)) <= g['y_kabel'] and KABEL_DURCHLASS / 2.0 >= 2.1 + 1.0):
        fehler.append('Kabeldurchlass deckt die Ausbrechmembran nicht')
    if g['x_kabel'] + KABEL_DURCHLASS / 2.0 > g['x_lasche'] - KLAUE_B / 2.0 or \
            g['x_kabel'] - KABEL_DURCHLASS / 2.0 < p['boss_flat'] + p['boss_extra']:
        fehler.append('Kabeldurchlass trifft Auflage oder Verbindermuffe')
    zeilen.append('  Zuleitung: Membran bei x = {:.0f} mm in {} ausbrechen, Durchlass {:.0f} x {:.0f} mm in der '
                  'Tunneldecke (bei x = ±{:.0f}, Box in beiden Richtungen)'.format(
                      g['x_kabel'], rahmen_a_oben(p), KABEL_DURCHLASS, 2 * g['y_kabel'], g['x_kabel']))

    # Akku
    (px0, px1), (py0, py1), (pz0, pz1) = a['platte']
    (nx0, nx1), (ny0, ny1), (nz0, nz1) = a['npf']
    if px0 < -g['xi2'] or px1 > g['xi2']:
        fehler.append('Akkuplatte passt in der Länge nicht in die Box')
    if pz0 < g['z_sli'] - 1e-9:
        fehler.append('Akkuplatte sitzt auf der Schräge')
    kragen_unten = g['z_top'] - KRAGEN_H
    if pz1 > kragen_unten - 2.0:
        fehler.append('Akkuplatte nur {:.1f} mm unter dem Kragen des Deckels'.format(kragen_unten - pz1))
    if a['abnehmen_y'] < -g['di2']:
        fehler.append('Vor dem Akku fehlen {:.1f} mm zum Abnehmen'.format(-g['di2'] - a['abnehmen_y']))
    if nz0 < schraege_innen(g, ny0):
        fehler.append('NP-F750 stößt unten an die Schräge')
    for (dx, sy) in d['x']:
        if sy > 0 and dx[0] < px1 and px0 < dx[1] and d['z_unten'] < pz1:
            fehler.append('Akkuplatte stößt an einen Dom')
    if d['z_unten'] < g['z_sli']:
        fehler.append('Dome reichen bis auf die Schräge')
    zeilen.append('  Akkuplatte an der Längswand y > 0, x {:.0f}…{:.0f} mm, unten {:.1f} mm über dem Boden, oben {:.1f} mm '
                  'unter dem Kragen; vor dem NP-F750 {:.1f} mm frei'.format(
                      px0, px1, pz0 - g['z_cf'], kragen_unten - pz1, a['abnehmen_y'] + g['di2'] + AKKU_ABNEHMEN))
    zeilen.append('  Deckel mit Kragen, 4 Einschmelzgewinde M3 (Ø {:.1f}, {:.1f} tief), Schrauben {}'.format(
        EINSATZ[0], EINSATZ_TIEFE, SCHRAUBE_DECKEL))

    s = standsicherheit(p, g)
    zeilen.append('  Standsicherheit (Schätzung, Akku und Elektronik geschätzt): {:.2f} kg, Schwerpunkt {:.0f} mm hoch, '
                  'kippt quer ab {:.0f}° (ohne Box {:.0f}°), oben an der Box reichen ca. {:.1f} N; für 20° '
                  'FUSS_SPANNWEITE ≈ {:.0f} mm'.format(s['masse'], s['h'], s['winkel'], s['winkel_ohne'],
                                                     s['kraft_oben'], s['spannweite_20']))
    return zeilen, fehler


def pruefen(p=None):
    """Prüft Maße, Einlegespiel, Wandstärken, Masse und Bambu-Lab-A1-Druckbett."""
    if p is None:
        p = abgeleitete_masse()
    zeilen, fehler = [], []
    po = p['oben']
    getrennt = po is not p

    # Spule und Nut: unten wie gebaut, oben um top_extra höher (Rev. 5)
    spule_h = p['coil_height'] + p['top_extra']
    diag_cm = math.hypot(p['coil_width'], spule_h) / 10.0
    innen_spiel = (p['coil_width'] / 2.0 - SPULE_DICKE) - p['hx_slot_in']
    zeilen.append(
        'Spulenhalterung (Schnelldruck-Einlegerahmen): Spule {:.0f} x {:.0f} mm (Diagonale {:.1f} cm), '
        'lichter Durchgang {:.0f} x {:.0f} mm'.format(
            p['coil_width'], spule_h, diag_cm,
            2.0 * p['hx_in'], p['hy_in'] + po['hy_in']
        )
    )
    zeilen.append(
        '  Spulennut {:.1f} x {:.1f} mm (innen {:.0f}x{:.0f} bis außen {:.0f}x{:.0f} mm -> '
        'bei {:.1f} mm Spule {:.1f} mm Außen- und {:.1f} mm Innenspiel je Seite)'.format(
            p['slot_width'], p['slot_depth'],
            2.0 * p['hx_slot_in'], p['hy_slot_in'] + po['hy_slot_in'],
            2.0 * p['hx_slot_out'], p['hy_slot_out'] + po['hy_slot_out'],
            SPULE_DICKE, p['outer_play'], innen_spiel
        )
    )
    if getrennt:
        zeilen.append(
            '  Rev. 5: nur die oberen Teile neu (Rahmen_A_oben, Rahmen_B_oben, Deckel_A_oben, Deckel_B_oben): '
            'senkrechte Schenkel vom Stoß bis außen {:.1f} statt {:.1f} mm, Nut {:.0f} mm höher. Rahmen_A, Rahmen_B, '
            'Deckel_A, Deckel_B (unten), Standfüße, Keile und Riegel bleiben wie gedruckt.'.format(
                po['hy_out'], p['hy_out'], po['hy_slot_out'] - p['hy_slot_out']))
        if abs((po['hy_slot_out'] - p['hy_slot_out']) - p['top_extra']) > 1e-9 or \
                abs(po['hx_out'] - p['hx_out']) > 1e-9 or abs(po['s_foot_x'] - p['s_foot_x']) > 1e-9:
            fehler.append('Obere Rahmenteile passen nicht an die unteren (Breite, Laschen oder Stoß verschoben)')

    L_span = p['H_total'] + 2.0 * p['clearance'] + 2.0 * p['jaw_wall']

    def rahmen_masse(q):
        segA = (q['hx_out'] + q['boss_extra'] + q['L_dove'],
                q['hy_out'] + max(q['boss_extra'], q['lug_extra']) + q['L_dove'])
        segB = (q['hx_out'] + q['boss_extra'], q['hy_out'] + max(q['boss_extra'], q['lug_extra']))
        lid = (q['cx'] + q['r_lid_out'], q['cy'] + q['r_lid_out'])
        return segA, segB, lid

    hz_lid = p['lid_thick'] + p['lid_tongue_h']
    if getrennt:
        (ua, ub, ul), (oa, ob, ol) = rahmen_masse(p), rahmen_masse(po)
        teile_masse = [
            ('Rahmen_A_oben (1x, neu)', oa[0], oa[1], p['H_total']),
            ('Rahmen_B_oben (1x, neu)', ob[0], ob[1], p['H_total']),
            ('Deckel_A_oben / Deckel_B_oben (je 1x, neu)', ol[0], ol[1], hz_lid),
            ('Rahmen_A (1x, unten wie Rev. 3)', ua[0], ua[1], p['H_total']),
            ('Rahmen_B (1x, unten wie Rev. 3)', ub[0], ub[1], p['H_total']),
            ('Deckel_A / Deckel_B (je 1x, unten wie Rev. 3)', ul[0], ul[1], hz_lid),
        ]
    else:
        ua, ub, ul = rahmen_masse(p)
        teile_masse = [
            ('Rahmen_A (2x)', ua[0], ua[1], p['H_total']),
            ('Rahmen_B (2x)', ub[0], ub[1], p['H_total']),
            ('Deckel_A / Deckel_B (je 2x)', ul[0], ul[1], hz_lid),
        ]
    teile_masse += [
        ('Standfuss (2x, Fachwerk)', p['foot_span'], p['foot_drop'] + p['lug_extra'], p['foot_thick']),
        ('Verbindungskeil (4x)', p['w_pin_hole'], p['boss_extra'] + 1.0, p['h_pin_rect']),
        ('Riegel_Standfuss ({}x)'.format(4 if ELEKTRONIKBOX else 2), L_span + 12.0, p['w_foot_slot'] + 5.0, p['h_foot_slot']),
    ]
    for tname, bx, by, bz in teile_masse:
        zeilen.append('  {}: {:.1f} x {:.1f} x {:.1f} mm'.format(tname, bx, by, bz))
        if max(bx, by, bz) > BAURAUM:
            fehler.append('{} überschreitet Bauraum {:.0f} mm ({:.1f} x {:.1f} x {:.1f} mm)'.format(
                tname, BAURAUM, bx, by, bz
            ))

    # Geschätzte Gesamtmasse in PETG (1,27 g/cm³)
    profil_b = p['hx_out'] - p['hx_in']
    zeilen.append(
        'Leichtbau-Bilanz: Profilbreite nur {:.1f} mm ({:.1f} mm Wände = 0 % Infill), '
        'Gesamtgewicht komplett ca. {:.0f} g PETG (~3,5–4,5 h Druckzeit)'.format(
            profil_b, p['wall_thick'], masse_spulenhalterung(p)
        )
    )
    if getrennt:
        zeilen.append('  Neu zu drucken (Rev. 5): Rahmen_A_oben und Rahmen_B_oben je ca. {:.0f} g, Deckel_A_oben und '
                      'Deckel_B_oben je ca. {:.0f} g PETG'.format(*masse_viertel(po)))

    # Mindestwandstärken prüfen
    oben_rand = p['wall_thick'] - p['lid_shelf']
    wange_muffe = (p['boss_extra'] - (p['w_head_dove'] + 2.1 * p['clearance'])) / 2.0
    wand_lug = (p['lug_extra'] - p['h_foot_slot']) / 2.0

    for beschr, ist, mindest in (
        ('Oberer Wandrand neben bündigem Deckel', oben_rand, 1.2),
        ('Muffen-Wange neben Schwalbenschwanz', wange_muffe, 2.0),
        ('Wandstärke Standfuß-Außenlasche um Riegelschlitz', wand_lug, 1.6),
        ('Innenradius Rahmenecke', p['r_frame_in'], 8.0),
        ('Gerader Schenkel vor Eckradius', min(p['cx'], p['cy']), 90.0),
    ):
        if ist < mindest - 1e-9:
            fehler.append('{}: {:.2f} mm (mindestens {:.1f} mm)'.format(beschr, ist, mindest))

    for pname, pts in (('Standfuss', standfuss_profil_pts(p)),) + tuple(
        ('Truss_{}'.format(i), w) for i, w in enumerate(standfuss_truss_windows(p))
    ):
        kurz = min(
            math.sqrt((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2)
            for a, b in zip(pts, pts[1:] + pts[:1])
        )
        if kurz < 0.05:
            fehler.append('Skizze {}: Kante nur {:.3f} mm lang'.format(pname, kurz))

    if ELEKTRONIKBOX:
        bz, bf = box_pruefen(p)
        zeilen += bz
        fehler += bf
    return zeilen, fehler


# =============================================================================
# Fusion
# =============================================================================

if adsk:
    NEU = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
    DAZU = adsk.fusion.FeatureOperations.JoinFeatureOperation
    WEG = adsk.fusion.FeatureOperations.CutFeatureOperation


def mm(val_mm):
    """mm -> cm (interne Fusion-Einheit)."""
    return float(val_mm) * 0.1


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
    'Birke-Multiplex': (0.70, []),
    'GFK':           (1.90, []),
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


# =============================================================================
# Fusion-Geometriehilfen & Komponentenaufbau
# =============================================================================

def ensure_user_param(design, name, default_mm, comment):
    """Legt einen Benutzerparameter in Fusion an oder liest ihn (in mm) aus."""
    existing = design.userParameters.itemByName(name)
    if existing is not None:
        return float(existing.value) * 10.0
    val_in = adsk.core.ValueInput.createByString('{} mm'.format(default_mm))
    design.userParameters.add(name, val_in, 'mm', comment)
    return float(default_mm)


def pt_sketch(sketch, x_mm, y_mm, z_mm=0.0):
    """Transformiert einen 3D-Punkt (in Komponenten-mm) in den lokalen Skizzenraum."""
    return sketch.modelToSketchSpace(adsk.core.Point3D.create(mm(x_mm), mm(y_mm), mm(z_mm)))


def other_endpoint(curve, used_sketch_pt):
    """Gibt den jeweils anderen Endpunkt einer SketchCurve zurück (wichtig bei SketchArcs)."""
    if curve.startSketchPoint == used_sketch_pt:
        return curve.endSketchPoint
    if curve.endSketchPoint == used_sketch_pt:
        return curve.startSketchPoint
    d_start = curve.startSketchPoint.geometry.distanceTo(used_sketch_pt.geometry)
    d_end = curve.endSketchPoint.geometry.distanceTo(used_sketch_pt.geometry)
    return curve.endSketchPoint if d_start < d_end else curve.startSketchPoint


def add_closed_polygon(sketch, pts_3d_mm):
    """Zeichnet einen geschlossenen Polygonzug mit verketteten Endpunkten."""
    lines = sketch.sketchCurves.sketchLines
    s_pts = [pt_sketch(sketch, p[0], p[1], p[2]) for p in pts_3d_mm]
    first_line = lines.addByTwoPoints(s_pts[0], s_pts[1])
    prev_pt = first_line.endSketchPoint
    for i in range(2, len(s_pts)):
        seg = lines.addByTwoPoints(prev_pt, s_pts[i])
        prev_pt = seg.endSketchPoint
    lines.addByTwoPoints(prev_pt, first_line.startSketchPoint)


def draw_rect_l_band(comp, name, sx, cx, cy, r_in, r_out, end_overhang=0.0):
    """
    Zeichnet ein konzentrisch gerundetes 90°-Viertelring-Band für ein Rechteck um
    den Eckmittelpunkt `(sx * cx, cy)` (`sx = +1` für +X/+Y, `sx = -1` für -X/+Y).
    """
    sketch = comp.sketches.add(comp.xYConstructionPlane)
    sketch.name = name
    sketch.isComputeDeferred = True

    lines = sketch.sketchCurves.sketchLines
    arcs = sketch.sketchCurves.sketchArcs
    cos45 = math.sqrt(0.5)
    e0 = -float(end_overhang)

    x_out = cx + r_out
    y_out = cy + r_out
    x_in = cx + r_in
    y_in = cy + r_in

    l1 = lines.addByTwoPoints(
        pt_sketch(sketch, sx * e0, y_out, 0.0),
        pt_sketch(sketch, sx * cx, y_out, 0.0),
    )
    mid_out = pt_sketch(sketch, sx * (cx + r_out * cos45), cy + r_out * cos45, 0.0)
    end_out = pt_sketch(sketch, sx * x_out, cy, 0.0)
    arc_out = arcs.addByThreePoints(l1.endSketchPoint, mid_out, end_out)
    p_after_out = other_endpoint(arc_out, l1.endSketchPoint)

    l2 = lines.addByTwoPoints(p_after_out, pt_sketch(sketch, sx * x_out, e0, 0.0))
    l3 = lines.addByTwoPoints(l2.endSketchPoint, pt_sketch(sketch, sx * x_in, e0, 0.0))
    l4 = lines.addByTwoPoints(l3.endSketchPoint, pt_sketch(sketch, sx * x_in, cy, 0.0))

    mid_in = pt_sketch(sketch, sx * (cx + r_in * cos45), cy + r_in * cos45, 0.0)
    end_in = pt_sketch(sketch, sx * cx, y_in, 0.0)
    arc_in = arcs.addByThreePoints(l4.endSketchPoint, mid_in, end_in)
    p_after_in = other_endpoint(arc_in, l4.endSketchPoint)

    l5 = lines.addByTwoPoints(p_after_in, pt_sketch(sketch, sx * e0, y_in, 0.0))
    lines.addByTwoPoints(l5.endSketchPoint, l1.startSketchPoint)

    sketch.isComputeDeferred = False
    return sketch


def extrude_sketch(comp, sketch, dir_vec, distance_mm, operation, body_name=None, start_offset_mm=0.0):
    """Extrudiert alle geschlossenen Profile einer Skizze entlang `dir_vec`."""
    profs = adsk.core.ObjectCollection.create()
    for i in range(sketch.profiles.count):
        profs.add(sketch.profiles.item(i))
    if profs.count == 0:
        raise RuntimeError("Skizze '{}' enthält kein geschlossenes Profil.".format(sketch.name))

    p0 = sketch.sketchToModelSpace(adsk.core.Point3D.create(0, 0, 0))
    p1 = sketch.sketchToModelSpace(adsk.core.Point3D.create(0, 0, 1))
    normal = p0.vectorTo(p1)

    ext_dir = (
        adsk.fusion.ExtentDirections.PositiveExtentDirection
        if normal.dotProduct(dir_vec) >= 0.0
        else adsk.fusion.ExtentDirections.NegativeExtentDirection
    )

    ext_feats = comp.features.extrudeFeatures
    ext_input = ext_feats.createInput(profs, operation)
    if abs(start_offset_mm) > 1e-6:
        signed_start = start_offset_mm if normal.dotProduct(dir_vec) >= 0.0 else -start_offset_mm
        ext_input.startExtent = adsk.fusion.OffsetStartDefinition.create(
            adsk.core.ValueInput.createByReal(mm(signed_start))
        )
    dist_def = adsk.fusion.DistanceExtentDefinition.create(
        adsk.core.ValueInput.createByReal(mm(distance_mm))
    )
    ext_input.setOneSideExtent(dist_def, ext_dir)

    if operation in (DAZU, WEG) and comp.bRepBodies.count > 0:
        try:
            ext_input.participantBodies = [
                comp.bRepBodies.item(i) for i in range(comp.bRepBodies.count)
            ]
        except Exception:
            pass

    feat = ext_feats.add(ext_input)
    if operation == NEU and body_name and feat.bodies.count > 0:
        feat.bodies.item(0).name = body_name
    return feat


def extrude_sketch_symmetric(comp, sketch, full_length_mm, operation):
    """Extrudiert alle geschlossenen Profile symmetrisch nach beiden Seiten."""
    profs = adsk.core.ObjectCollection.create()
    for i in range(sketch.profiles.count):
        profs.add(sketch.profiles.item(i))
    if profs.count == 0:
        raise RuntimeError("Skizze '{}' enthält kein geschlossenes Profil.".format(sketch.name))

    ext_feats = comp.features.extrudeFeatures
    ext_input = ext_feats.createInput(profs, operation)
    ext_input.setSymmetricExtent(
        adsk.core.ValueInput.createByReal(mm(full_length_mm)),
        True,
    )
    if operation in (DAZU, WEG) and comp.bRepBodies.count > 0:
        try:
            ext_input.participantBodies = [
                comp.bRepBodies.item(i) for i in range(comp.bRepBodies.count)
            ]
        except Exception:
            pass
    return ext_feats.add(ext_input)


def plane_at_coord(comp, base_plane, axis_idx, target_mm):
    """Erzeugt eine Konstruktionsebene exakt bei Koordinate `target_mm` (selbstprüfend)."""
    if abs(target_mm) < 1e-6:
        return base_plane
    planes = comp.constructionPlanes
    pi = planes.createInput()
    pi.setByOffset(base_plane, adsk.core.ValueInput.createByReal(mm(target_mm)))
    pl = planes.add(pi)
    orig = pl.geometry.origin
    ist = (orig.x, orig.y, orig.z)[axis_idx]
    if abs(ist - mm(target_mm)) > 1e-4:
        pl.deleteMe()
        pi2 = planes.createInput()
        pi2.setByOffset(base_plane, adsk.core.ValueInput.createByReal(mm(-target_mm)))
        pl = planes.add(pi2)
    return pl


def make_cs_matrix(ox_mm, oy_mm, oz_mm, x_axis, y_axis, z_axis):
    """Erzeugt eine orthonormale Matrix3D aus Ursprung (mm) und Einheitsachsen."""
    mat = adsk.core.Matrix3D.create()
    mat.setWithCoordinateSystem(
        adsk.core.Point3D.create(mm(ox_mm), mm(oy_mm), mm(oz_mm)),
        adsk.core.Vector3D.create(*x_axis),
        adsk.core.Vector3D.create(*y_axis),
        adsk.core.Vector3D.create(*z_axis),
    )
    return mat


def make_z_rot_matrix(deg, z_offset_mm=0.0):
    """Erzeugt eine Z-Rotationsmatrix (Grad) mit optionalem Z-Versatz (mm)."""
    rad = math.radians(deg)
    c, s = math.cos(rad), math.sin(rad)
    return make_cs_matrix(0.0, 0.0, z_offset_mm, (c, s, 0.0), (-s, c, 0.0), (0.0, 0.0, 1.0))


def roof_hole_pts_xz(x_center, width, z_bot, h_rect, y_val=0.0):
    """Rechteckloch mit 45°-Dachspitze parallel zur XZ-Ebene."""
    hw = width / 2.0
    return [
        (x_center - hw, y_val, z_bot),
        (x_center + hw, y_val, z_bot),
        (x_center + hw, y_val, z_bot + h_rect),
        (x_center, y_val, z_bot + h_rect + hw),
        (x_center - hw, y_val, z_bot + h_rect),
    ]


def roof_hole_pts_yz(y_center, width, z_bot, h_rect, x_val=0.0):
    """Rechteckloch mit 45°-Dachspitze parallel zur YZ-Ebene."""
    hw = width / 2.0
    return [
        (x_val, y_center - hw, z_bot),
        (x_val, y_center + hw, z_bot),
        (x_val, y_center + hw, z_bot + h_rect),
        (x_val, y_center, z_bot + h_rect + hw),
        (x_val, y_center - hw, z_bot + h_rect),
    ]


def build_rahmen_segment(comp, p, is_male_a):
    """
    Baut `Rahmen_A` (`is_male_a=True`, +X/+Y, Zapfen an beiden Enden) bzw.
    `Rahmen_B` (`is_male_a=False`, -X/+Y, Taschen an beiden Enden).
    """
    sx = 1.0 if is_male_a else -1.0
    bname = 'Rahmen_A' if is_male_a else 'Rahmen_B'
    vec_z = adsk.core.Vector3D.create(0, 0, 1)
    vec_x_out = adsk.core.Vector3D.create(sx, 0, 0)
    vec_y_out = adsk.core.Vector3D.create(0, 1, 0)

    # 1. Schlanker Grundkörper (11,3 mm schmal!)
    sk_outer = draw_rect_l_band(comp, '01_Grundprofil', sx, p['cx'], p['cy'], p['r_frame_in'], p['r_frame_out'])
    extrude_sketch(comp, sk_outer, vec_z, p['H_total'], NEU, bname)

    # 2. Spulennut ausschneiden (lässt 2,0 mm Boden und 2,4 mm Seitenwände stehen)
    sk_slot = draw_rect_l_band(
        comp, '02_Spulennut', sx, p['cx'], p['cy'], p['r_slot_in'], p['r_slot_out'], end_overhang=0.6
    )
    extrude_sketch(
        comp, sk_slot, vec_z, p['H_total'] - p['floor_thick'] + 1.0, WEG, start_offset_mm=p['floor_thick']
    )

    # 3. Bündige Deckel-Auflagestufe oben ausschneiden
    sk_shelf = draw_rect_l_band(
        comp, '03_Deckelfalz', sx, p['cx'], p['cy'], p['r_lid_in'], p['r_lid_out'], end_overhang=0.6
    )
    extrude_sketch(
        comp, sk_shelf, vec_z, p['lid_thick'] + 1.0, WEG, start_offset_mm=p['H_total'] - p['lid_thick']
    )

    # 4. Lokale Außenmuffen an beiden Stößen + Standfuß-/Aufhängelasche (mit 45°-Übergängen)
    sk_boss = comp.sketches.add(comp.xYConstructionPlane)
    sk_boss.name = '04_Verbindermuffen_und_Lasche'
    sk_boss.isComputeDeferred = True

    hy_o = p['hy_out']
    hx_o = p['hx_out']
    be = p['boss_extra']
    bf = p['boss_flat']

    # Muffe am oberen Stoß (X = 0)
    add_closed_polygon(
        sk_boss,
        [
            (0.0, hy_o - 0.8, 0.0),
            (sx * (bf + be), hy_o - 0.8, 0.0),
            (sx * (bf + be), hy_o, 0.0),
            (sx * bf, hy_o + be, 0.0),
            (0.0, hy_o + be, 0.0),
        ],
    )
    # Muffe am seitlichen Stoß (Y = 0)
    add_closed_polygon(
        sk_boss,
        [
            (sx * (hx_o - 0.8), 0.0, 0.0),
            (sx * (hx_o - 0.8), bf + be, 0.0),
            (sx * hx_o, bf + be, 0.0),
            (sx * (hx_o + be), bf, 0.0),
            (sx * (hx_o + be), 0.0, 0.0),
        ],
    )
    # Standfuß-/Aufhängelasche am horizontalen Schenkel
    sfx = p['s_foot_x']
    le = p['lug_extra']
    hlf = p['lug_flat'] / 2.0
    add_closed_polygon(
        sk_boss,
        [
            (sx * (sfx - hlf - le), hy_o - 0.8, 0.0),
            (sx * (sfx + hlf + le), hy_o - 0.8, 0.0),
            (sx * (sfx + hlf + le), hy_o, 0.0),
            (sx * (sfx + hlf), hy_o + le, 0.0),
            (sx * (sfx - hlf), hy_o + le, 0.0),
            (sx * (sfx - hlf - le), hy_o, 0.0),
        ],
    )
    sk_boss.isComputeDeferred = False
    extrude_sketch(comp, sk_boss, vec_z, p['H_total'], DAZU)

    # Riegelschlitz in der Außenlasche (außerhalb der geschlossenen Spulenkammer!)
    sk_fslot = comp.sketches.add(comp.xYConstructionPlane)
    sk_fslot.name = '05_Standfuss_Laschenschlitz'
    sk_fslot.isComputeDeferred = True
    hfw = p['w_foot_slot'] / 2.0
    hfh = p['h_foot_slot'] / 2.0
    y_fslot = hy_o + le * 0.52
    add_closed_polygon(
        sk_fslot,
        [
            (sx * (sfx - hfw), y_fslot - hfh, 0.0),
            (sx * (sfx + hfw), y_fslot - hfh, 0.0),
            (sx * (sfx + hfw), y_fslot + hfh, 0.0),
            (sx * (sfx - hfw), y_fslot + hfh, 0.0),
        ],
    )
    sk_fslot.isComputeDeferred = False
    extrude_sketch(comp, sk_fslot, vec_z, p['H_total'] + 1.0, WEG)

    # 5. Schwalbenschwänze + Boden-Puzzlenasen + Verriegelungslöcher
    y_dove = hy_o + be * 0.50
    x_dove = hx_o + be * 0.50
    y_smid = (p['hy_slot_in'] + p['hy_slot_out']) / 2.0
    x_smid = (p['hx_slot_in'] + p['hx_slot_out']) / 2.0
    hn = p['w_neck_dove'] / 2.0
    hh = p['w_head_dove'] / 2.0
    Ld = p['L_dove']

    if is_male_a:
        # Rahmen_A (+X, +Y): Zapfen an X=0 (nach -X) und an Y=0 (nach -Y)
        sk_m = comp.sketches.add(comp.xYConstructionPlane)
        sk_m.name = '06_Schwalbenschwanz_Zapfen'
        sk_m.isComputeDeferred = True
        add_closed_polygon(
            sk_m,
            [
                (2.0, y_dove - hn, 0.0), (0.0, y_dove - hn, 0.0), (-Ld, y_dove - hh, 0.0),
                (-Ld, y_dove + hh, 0.0), (0.0, y_dove + hn, 0.0), (2.0, y_dove + hn, 0.0),
            ],
        )
        add_closed_polygon(
            sk_m,
            [
                (x_dove - hn, 2.0, 0.0), (x_dove - hn, 0.0, 0.0), (x_dove - hh, -Ld, 0.0),
                (x_dove + hh, -Ld, 0.0), (x_dove + hn, 0.0, 0.0), (x_dove + hn, 2.0, 0.0),
            ],
        )
        sk_m.isComputeDeferred = False
        extrude_sketch(comp, sk_m, vec_z, p['H_total'] - p['clearance'], DAZU)

        # Boden-Puzzlenasen (halten auch die Innenwand an beiden Stößen bündig!)
        sk_ftab = comp.sketches.add(comp.xYConstructionPlane)
        sk_ftab.name = '07_Boden_Puzzlenasen'
        sk_ftab.isComputeDeferred = True
        fhn = p['w_neck_floor'] / 2.0
        fhh = p['w_head_floor'] / 2.0
        Lf = p['L_floor_tab']
        add_closed_polygon(
            sk_ftab,
            [
                (2.0, y_smid - fhn, 0.0), (0.0, y_smid - fhn, 0.0), (-Lf, y_smid - fhh, 0.0),
                (-Lf, y_smid + fhh, 0.0), (0.0, y_smid + fhn, 0.0), (2.0, y_smid + fhn, 0.0),
            ],
        )
        add_closed_polygon(
            sk_ftab,
            [
                (x_smid - fhn, 2.0, 0.0), (x_smid - fhn, 0.0, 0.0), (x_smid - fhh, -Lf, 0.0),
                (x_smid + fhh, -Lf, 0.0), (x_smid + fhn, 0.0, 0.0), (x_smid + fhn, 2.0, 0.0),
            ],
        )
        sk_ftab.isComputeDeferred = False
        extrude_sketch(comp, sk_ftab, vec_z, p['floor_thick'] - 0.15, DAZU)

        # Querlöcher durch beide Zapfen (im freien Außenraum bei X = -d_pin bzw. Y = -d_pin)
        pl_y = plane_at_coord(comp, comp.xZConstructionPlane, 1, hy_o - 0.2)
        sk_pa = comp.sketches.add(pl_y)
        sk_pa.name = '08_Querloch_Zapfen_Oben'
        sk_pa.isComputeDeferred = True
        add_closed_polygon(sk_pa, roof_hole_pts_xz(-p['d_pin'], p['w_pin_hole'], p['z_pin_bot'], p['h_pin_rect'], hy_o - 0.2))
        sk_pa.isComputeDeferred = False
        extrude_sketch(comp, sk_pa, vec_y_out, be + 1.5, WEG)

        pl_x = plane_at_coord(comp, comp.yZConstructionPlane, 0, hx_o - 0.2)
        sk_pb = comp.sketches.add(pl_x)
        sk_pb.name = '09_Querloch_Zapfen_Rechts'
        sk_pb.isComputeDeferred = True
        add_closed_polygon(sk_pb, roof_hole_pts_yz(-p['d_pin'], p['w_pin_hole'], p['z_pin_bot'], p['h_pin_rect'], hx_o - 0.2))
        sk_pb.isComputeDeferred = False
        extrude_sketch(comp, sk_pb, vec_x_out, be + 1.5, WEG)

        # Geschützter Zuleitungs-Auslass mit 0,45-mm-Ausbrechmembran in der Außenwand von Rahmen_A
        pl_ko = plane_at_coord(comp, comp.xZConstructionPlane, 1, p['hy_slot_out'] - 0.5)
        sk_ko = comp.sketches.add(pl_ko)
        sk_ko.name = '10_Zuleitung_Ausbrechmembran'
        sk_ko.isComputeDeferred = True
        add_closed_polygon(
            sk_ko,
            roof_hole_pts_xz(p['s_cable_x'], 4.2, p['floor_thick'] + 1.0, 4.0, p['hy_slot_out'] - 0.5),
        )
        sk_ko.isComputeDeferred = False
        extrude_sketch(comp, sk_ko, vec_y_out, 0.5 + p['wall_thick'] - p['knockout_wall'], WEG)

    else:
        # Rahmen_B (-X, +Y): Taschen an X=0 (nach -X) und an Y=0 (nach +Y)
        c_p = p['clearance'] * 1.05
        slope = (p['w_head_dove'] - p['w_neck_dove']) / (2.0 * Ld)
        depth = Ld + 1.5 * p['clearance']
        hn_f = hn + c_p
        hh_f = hn_f + slope * depth

        sk_f = comp.sketches.add(comp.xYConstructionPlane)
        sk_f.name = '06_Schwalbenschwanz_Taschen'
        sk_f.isComputeDeferred = True
        add_closed_polygon(
            sk_f,
            [
                (1.0, y_dove - hn_f, 0.0), (0.0, y_dove - hn_f, 0.0), (-depth, y_dove - hh_f, 0.0),
                (-depth, y_dove + hh_f, 0.0), (0.0, y_dove + hn_f, 0.0), (1.0, y_dove + hn_f, 0.0),
            ],
        )
        add_closed_polygon(
            sk_f,
            [
                (-x_dove - hn_f, -1.0, 0.0), (-x_dove - hn_f, 0.0, 0.0), (-x_dove - hh_f, depth, 0.0),
                (-x_dove + hh_f, depth, 0.0), (-x_dove + hn_f, 0.0, 0.0), (-x_dove + hn_f, -1.0, 0.0),
            ],
        )
        sk_f.isComputeDeferred = False
        extrude_sketch(comp, sk_f, vec_z, p['H_total'] + 1.0, WEG)

        # Boden-Puzzletaschen (nur durch den 2,0-mm-Boden)
        Lf = p['L_floor_tab']
        fslope = (p['w_head_floor'] - p['w_neck_floor']) / (2.0 * Lf)
        fdepth = Lf + 1.5 * p['clearance']
        fhn_f = (p['w_neck_floor'] / 2.0) + c_p
        fhh_f = fhn_f + fslope * fdepth

        sk_fc = comp.sketches.add(comp.xYConstructionPlane)
        sk_fc.name = '07_Boden_Puzzletaschen'
        sk_fc.isComputeDeferred = True
        add_closed_polygon(
            sk_fc,
            [
                (1.0, y_smid - fhn_f, 0.0), (0.0, y_smid - fhn_f, 0.0), (-fdepth, y_smid - fhh_f, 0.0),
                (-fdepth, y_smid + fhh_f, 0.0), (0.0, y_smid + fhn_f, 0.0), (1.0, y_smid + fhn_f, 0.0),
            ],
        )
        add_closed_polygon(
            sk_fc,
            [
                (-x_smid - fhn_f, -1.0, 0.0), (-x_smid - fhn_f, 0.0, 0.0), (-x_smid - fhh_f, fdepth, 0.0),
                (-x_smid + fhh_f, fdepth, 0.0), (-x_smid + fhn_f, 0.0, 0.0), (-x_smid + fhn_f, -1.0, 0.0),
            ],
        )
        sk_fc.isComputeDeferred = False
        extrude_sketch(comp, sk_fc, vec_z, p['floor_thick'] + 0.3, WEG)

        # Querlöcher in beiden Taschen (enden vor der Spulenwand -> Kammer bleibt geschlossen!)
        pl_y = plane_at_coord(comp, comp.xZConstructionPlane, 1, hy_o - 0.2)
        sk_pa = comp.sketches.add(pl_y)
        sk_pa.name = '08_Querloch_Tasche_Oben'
        sk_pa.isComputeDeferred = True
        add_closed_polygon(sk_pa, roof_hole_pts_xz(-p['d_pin'], p['w_pin_hole'], p['z_pin_bot'], p['h_pin_rect'], hy_o - 0.2))
        sk_pa.isComputeDeferred = False
        extrude_sketch(comp, sk_pa, vec_y_out, be + 1.5, WEG)

        pl_x = plane_at_coord(comp, comp.yZConstructionPlane, 0, -(hx_o - 0.2))
        sk_pb = comp.sketches.add(pl_x)
        sk_pb.name = '09_Querloch_Tasche_Links'
        sk_pb.isComputeDeferred = True
        add_closed_polygon(sk_pb, roof_hole_pts_yz(p['d_pin'], p['w_pin_hole'], p['z_pin_bot'], p['h_pin_rect'], -(hx_o - 0.2)))
        sk_pb.isComputeDeferred = False
        extrude_sketch(comp, sk_pb, vec_x_out, be + 1.5, WEG)


def build_deckel_segment(comp, p, for_rahmen_a):
    """
    Baut `Deckel_A` (für Rahmen_A; lokal in -X/+Y auf z=0 gebaut -> Y-Flip legt ihn in +X/+Y!)
    bzw. `Deckel_B` (für Rahmen_B; lokal in +X/+Y auf z=0 gebaut -> Y-Flip legt ihn in -X/+Y!).
    Mit integrierten Klemmrippen (0,15 mm Pressung) und kleiner Schraubendreher-Hebelkerbe.
    """
    sx_local = -1.0 if for_rahmen_a else 1.0
    bname = 'Deckel_A' if for_rahmen_a else 'Deckel_B'
    vec_z = adsk.core.Vector3D.create(0, 0, 1)

    # 1. Bündige 2,0-mm-Deckplatte (liegt beim Drucken glatt auf z = 0)
    r_top_in = p['r_lid_in'] + DECKEL_SPIEL
    r_top_out = p['r_lid_out'] - DECKEL_SPIEL
    sk_top = draw_rect_l_band(comp, '01_Deckel_Platte', sx_local, p['cx'], p['cy'], r_top_in, r_top_out)
    extrude_sketch(comp, sk_top, vec_z, p['lid_thick'], NEU, bname)

    # 2. Innerer Zentriersteg in die Spulennut
    r_tng_in = p['r_slot_in'] + DECKEL_SPIEL
    r_tng_out = p['r_slot_out'] - DECKEL_SPIEL
    sk_tng = draw_rect_l_band(comp, '02_Deckel_Steg', sx_local, p['cx'], p['cy'], r_tng_in, r_tng_out)
    extrude_sketch(comp, sk_tng, vec_z, p['lid_thick'] + p['lid_tongue_h'], DAZU)

    # 3. Klemmrippen am Zentriersteg (drücken je DECKEL_PRESS = 0,15 mm gegen die Nutwand)
    sk_ribs = comp.sketches.add(comp.xYConstructionPlane)
    sk_ribs.name = '03_Klemmrippen'
    sk_ribs.isComputeDeferred = True
    circles = sk_ribs.sketchCurves.sketchCircles
    rippe_r = 0.6
    # Mittelpunkt so legen, dass der Kreis (DECKEL_SPIEL + DECKEL_PRESS) über den Steg vorsteht:
    einzug = rippe_r - (DECKEL_SPIEL + DECKEL_PRESS)
    y_rib_out = p['cy'] + r_tng_out - einzug
    y_rib_in = p['cy'] + r_tng_in + einzug
    x_rib_out = p['cx'] + r_tng_out - einzug
    x_rib_in = p['cx'] + r_tng_in + einzug

    for f in (0.28, 0.72):
        xp = sx_local * (p['cx'] * f)
        circles.addByCenterRadius(pt_sketch(sk_ribs, xp, y_rib_out, 0.0), mm(rippe_r))
        circles.addByCenterRadius(pt_sketch(sk_ribs, xp, y_rib_in, 0.0), mm(rippe_r))
        yp = p['cy'] * f
        circles.addByCenterRadius(pt_sketch(sk_ribs, sx_local * x_rib_out, yp, 0.0), mm(rippe_r))
        circles.addByCenterRadius(pt_sketch(sk_ribs, sx_local * x_rib_in, yp, 0.0), mm(rippe_r))
    sk_ribs.isComputeDeferred = False
    extrude_sketch(comp, sk_ribs, vec_z, p['lid_thick'] + p['lid_tongue_h'], DAZU)

    # 4. Feine Hebelkerbe am Stoß (nur 1,0 mm tief für kleinen Schraubendreher, nicht für Krallen)
    sk_pry = comp.sketches.add(comp.xYConstructionPlane)
    sk_pry.name = '04_Hebelkerbe'
    sk_pry.isComputeDeferred = True
    yr_o = p['cy'] + r_top_out
    add_closed_polygon(
        sk_pry,
        [
            (sx_local * (-0.5), yr_o - 1.2, 0.0),
            (sx_local * 4.0, yr_o - 1.2, 0.0),
            (sx_local * 4.0, yr_o + 0.5, 0.0),
            (sx_local * (-0.5), yr_o + 0.5, 0.0),
        ],
    )
    sk_pry.isComputeDeferred = False
    extrude_sketch(comp, sk_pry, vec_z, 1.0, WEG)


def build_standfuss(comp, p):
    """Komponente 5: Gewichtsoptimierter Fachwerk-Standfuß (flach auf z = 0, ~18 g PETG)."""
    vec_z = adsk.core.Vector3D.create(0, 0, 1)
    half_open = (p['H_total'] / 2.0) + p['clearance']
    jaw_out = half_open + p['jaw_wall']

    sk_foot = comp.sketches.add(comp.xYConstructionPlane)
    sk_foot.name = '01_Standfuss_Profil'
    sk_foot.isComputeDeferred = True
    add_closed_polygon(sk_foot, standfuss_profil_pts(p))
    sk_foot.isComputeDeferred = False
    extrude_sketch(comp, sk_foot, vec_z, p['foot_thick'], NEU, 'Standfuss')

    # Zwei Dreiecks-Fachwerkfenster ausschneiden (spart Material & Druckzeit)
    sk_truss = comp.sketches.add(comp.xYConstructionPlane)
    sk_truss.name = '02_Fachwerk_Fenster'
    sk_truss.isComputeDeferred = True
    for tri in standfuss_truss_windows(p):
        add_closed_polygon(sk_truss, tri)
    sk_truss.isComputeDeferred = False
    extrude_sketch(comp, sk_truss, vec_z, p['foot_thick'] + 1.0, WEG)

    # Riegelöffnung durch beide Backen
    sk_hole = comp.sketches.add(comp.yZConstructionPlane)
    sk_hole.name = '03_Standfuss_Riegelloch'
    sk_hole.isComputeDeferred = True
    y_slot_local = p['lug_extra'] * 0.52
    hy = p['h_foot_slot'] / 2.0
    hz = p['w_foot_slot'] / 2.0
    zc = p['foot_thick'] / 2.0
    add_closed_polygon(
        sk_hole,
        [
            (0.0, y_slot_local - hy, zc - hz),
            (0.0, y_slot_local + hy, zc - hz),
            (0.0, y_slot_local + hy, zc + hz),
            (0.0, y_slot_local - hy, zc + hz),
        ],
    )
    sk_hole.isComputeDeferred = False
    extrude_sketch_symmetric(comp, sk_hole, (jaw_out + 3.0) * 2.0, WEG)


def build_verbindungskeil(comp, p):
    """Komponente 6: Bündiger Keil/Stift für die 4 äußeren Schwalbenschwanz-Muffen."""
    vec_z = adsk.core.Vector3D.create(0, 0, 1)
    w0 = p['w_pin_hole'] - 0.6 * p['clearance']
    w1 = w0 - 0.45
    L_pin = p['boss_extra'] - 0.3
    thick = p['h_pin_rect'] - 1.4 * p['clearance']

    sk = comp.sketches.add(comp.xYConstructionPlane)
    sk.name = '01_Verbindungskeil'
    sk.isComputeDeferred = True
    add_closed_polygon(
        sk,
        [
            (-w0 / 2.0, 0.0, 0.0),
            (w0 / 2.0, 0.0, 0.0),
            (w1 / 2.0, L_pin, 0.0),
            (-w1 / 2.0, L_pin, 0.0),
        ],
    )
    sk.isComputeDeferred = False
    extrude_sketch(comp, sk, vec_z, thick, NEU, 'Verbindungskeil')


def build_riegel_standfuss(comp, p):
    """Komponente 7: Werkzeugloser Snap-Fit-Steckriegel für die beiden Standfüße."""
    vec_z = adsk.core.Vector3D.create(0, 0, 1)
    L_span = p['H_total'] + 2.0 * p['clearance'] + 2.0 * p['jaw_wall']
    hw = (p['w_foot_slot'] - 1.5 * p['clearance']) / 2.0
    hw_head = hw + 2.6
    barb = 0.42
    hw_nose = max(1.6, hw - 1.0)
    bar_thick = p['h_foot_slot'] - 1.5 * p['clearance']

    sk_bar = comp.sketches.add(comp.xYConstructionPlane)
    sk_bar.name = '01_Riegel_Aussenkontur'
    sk_bar.isComputeDeferred = True
    add_closed_polygon(
        sk_bar,
        [
            (-6.0, hw_head, 0.0),
            (0.0, hw_head, 0.0),
            (0.0, hw, 0.0),
            (L_span + 0.3, hw, 0.0),
            (L_span + 0.9, hw + barb, 0.0),
            (L_span + 5.8, hw_nose, 0.0),
            (L_span + 5.8, -hw_nose, 0.0),
            (L_span + 0.9, -(hw + barb), 0.0),
            (L_span + 0.3, -hw, 0.0),
            (0.0, -hw, 0.0),
            (0.0, -hw_head, 0.0),
            (-6.0, -hw_head, 0.0),
        ],
    )
    sk_bar.isComputeDeferred = False
    extrude_sketch(comp, sk_bar, vec_z, bar_thick, NEU, 'Riegel_Standfuss')

    sk_slot = comp.sketches.add(comp.xYConstructionPlane)
    sk_slot.name = '02_Federschlitz'
    sk_slot.isComputeDeferred = True
    add_closed_polygon(
        sk_slot,
        [
            (L_span - 10.0, -0.95, 0.0),
            (L_span + 7.0, -0.95, 0.0),
            (L_span + 7.0, 0.95, 0.0),
            (L_span - 10.0, 0.95, 0.0),
        ],
    )
    sk_slot.isComputeDeferred = False
    extrude_sketch(comp, sk_slot, vec_z, bar_thick + 1.0, WEG)


def rund_rechteck_pts(hx, hy, radius, z_mm=0.0, y0=0.0):
    """Geschlossenes gerundetes Rechteck (als Polygon, Mitte bei y = y0) für den Platzhalter REF_Spule."""
    ecken = [
        ((-hx, -hy), (1, 1), 180.0),
        ((hx, -hy), (-1, 1), 270.0),
        ((hx, hy), (-1, -1), 0.0),
        ((-hx, hy), (1, -1), 90.0),
    ]
    pts = []
    n = 10
    for (ex, ey), (dx, dy), a0 in ecken:
        cx, cy = ex + dx * radius, ey + dy * radius
        for i in range(n + 1):
            a = math.radians(a0 + 90.0 * i / n)
            pts.append((cx + radius * math.cos(a), y0 + cy + radius * math.sin(a), z_mm))
    return pts


def build_ref_spule(root_comp, p):
    """Erzeugt `REF_Spule` (Ansichtskörper der eingelegten Spule in der Nut, 2 mm dick). Ab Rev. 5 ist sie
    top_extra höher und sitzt top_extra / 2 über der Mitte, weil nur die obere Hälfte länger wurde."""
    hx_out = p['coil_width'] / 2.0
    hy_out = (p['coil_height'] + p['top_extra']) / 2.0
    y0 = p['top_extra'] / 2.0
    hx_in = hx_out - SPULE_DICKE
    hy_in = hy_out - SPULE_DICKE
    r_out = max(4.0, p['corner_radius'] - p['outer_play'])
    r_in = max(2.0, r_out - SPULE_DICKE)

    sk = root_comp.sketches.add(root_comp.xYConstructionPlane)
    sk.name = 'REF_Spule_Skizze'
    sk.isComputeDeferred = True
    add_closed_polygon(sk, rund_rechteck_pts(hx_out, hy_out, r_out, 0.0, y0))
    add_closed_polygon(sk, rund_rechteck_pts(hx_in, hy_in, r_in, 0.0, y0))
    sk.isComputeDeferred = False

    ring_prof = min(
        (sk.profiles.item(i) for i in range(sk.profiles.count)),
        key=lambda pr: pr.areaProperties().area,
    )
    coil_h = max(2.0, p['slot_depth'] - 2.0)
    ei = root_comp.features.extrudeFeatures.createInput(ring_prof, NEU)
    ei.startExtent = adsk.fusion.OffsetStartDefinition.create(
        adsk.core.ValueInput.createByReal(mm(p['floor_thick'] + 0.5))
    )
    ei.setDistanceExtent(False, adsk.core.ValueInput.createByReal(mm(coil_h)))
    feat = root_comp.features.extrudeFeatures.add(ei)
    feat.bodies.item(0).name = 'REF_Spule'
    return feat.bodies.item(0)


# --- Elektronikbox (Rev. 4): Aufbau in Fusion ------------------------------------
# Alle Skizzen liegen in der Komponente der Box, Koordinaten im System der Box (box_masse).
# Startversätze der Extrusionen sind immer positiv; was unter z = 0 reicht, entsteht als
# Querschnitt (y, z), der symmetrisch entlang x extrudiert wird.

def skizze_polygon_yz(comp, name, x_mm, punkte_yz):
    """Skizze auf einer Ebene parallel zu YZ bei x = x_mm mit einem geschlossenen Polygon (y, z)."""
    sk = comp.sketches.add(plane_at_coord(comp, comp.yZConstructionPlane, 0, x_mm))
    sk.name = name
    sk.isComputeDeferred = True
    add_closed_polygon(sk, [(x_mm, y, z) for y, z in punkte_yz])
    sk.isComputeDeferred = False
    return sk


def quader(comp, name, x0, x1, y0, y1, z0, z1, operation, body_name=None):
    """Achsparalleler Quader (mm) über einem Rechteck auf der XY-Ebene, z0 >= 0."""
    sk = comp.sketches.add(comp.xYConstructionPlane)
    sk.name = name
    sk.isComputeDeferred = True
    add_closed_polygon(sk, [(x0, y0, 0.0), (x1, y0, 0.0), (x1, y1, 0.0), (x0, y1, 0.0)])
    sk.isComputeDeferred = False
    return extrude_sketch(comp, sk, adsk.core.Vector3D.create(0, 0, 1), z1 - z0, operation, body_name,
                          start_offset_mm=z0)


def zylinder(comp, name, cx, cy, d_mm, z0, z1, operation):
    """Senkrechter Zylinder (mm) von z0 bis z1, z0 >= 0."""
    sk = comp.sketches.add(comp.xYConstructionPlane)
    sk.name = name
    sk.sketchCurves.sketchCircles.addByCenterRadius(pt_sketch(sk, cx, cy, 0.0), mm(d_mm / 2.0))
    return extrude_sketch(comp, sk, adsk.core.Vector3D.create(0, 0, 1), z1 - z0, operation,
                          start_offset_mm=z0)


def _ecke_senkrecht(x_mm, y_mm, tol=0.005):
    """Auswahl für kanten_runden: senkrechte Kante bei |x| = x_mm und |y| = y_mm (Koordinaten in cm)."""
    def auswahl(kante):
        a, b = kante.startVertex.geometry, kante.endVertex.geometry
        return (abs(a.x - b.x) < tol and abs(a.y - b.y) < tol and abs(a.z - b.z) > tol
                and abs(abs(a.x) - mm(x_mm)) < tol and abs(abs(a.y) - mm(y_mm)) < tol)
    return auswahl


def kanten_runden(comp, koerper, auswahl, radius_mm, name, warnungen):
    """Rundet die ausgewählten Kanten; gelingt es nicht, bleibt die Kante scharf (Warnung im Bericht)."""
    try:
        kanten = adsk.core.ObjectCollection.create()
        for i in range(koerper.edges.count):
            k = koerper.edges.item(i)
            if auswahl(k):
                kanten.add(k)
        if kanten.count == 0:
            warnungen.append('! Verrundung "{}": keine Kanten gefunden, Ecken bleiben scharf'.format(name))
            return
        fi = comp.features.filletFeatures.createInput()
        fi.edgeSetInputs.addConstantRadiusEdgeSet(
            kanten, adsk.core.ValueInput.createByReal(mm(radius_mm)), True)
        comp.features.filletFeatures.add(fi)
    except Exception:
        warnungen.append('! Verrundung "{}" nicht gelungen, Ecken bleiben scharf (Kanten von Hand brechen)'.format(name))


def build_elektronikbox(comp, p, warnungen):
    """Elektronikbox: Körper mit Tunnel, Klauen, Auflagen, Riegellöchern, Kabeldurchlässen, Domen, Akkustützen."""
    g = box_masse(p)

    # 1. Außenkörper als Querschnitt entlang des Schenkels, 2. Innenraum, 3. Tunnel über dem Rahmen
    sk = skizze_polygon_yz(comp, '01_Aussenkontur', 0.0, box_profil_aussen(g))
    feat = extrude_sketch_symmetric(comp, sk, BOX_L, NEU)
    box = feat.bodies.item(0)
    box.name = 'Elektronikbox'
    sk = skizze_polygon_yz(comp, '02_Innenraum', 0.0, box_profil_innen(g))
    extrude_sketch_symmetric(comp, sk, BOX_L - 2.0 * BOX_WAND, WEG)
    sk = skizze_polygon_yz(comp, '03_Tunnel', 0.0, box_profil_tunnel(g))
    extrude_sketch_symmetric(comp, sk, BOX_L + 2.0, WEG)

    # 4. Klauen an beiden Laschen (wie die Backen des Standfußes), oben in die Schräge übergehend
    for sx in (1.0, -1.0):
        xl = sx * g['x_lasche']
        sk = comp.sketches.add(plane_at_coord(comp, comp.yZConstructionPlane, 0, xl))
        sk.name = '04_Klauen'
        sk.isComputeDeferred = True
        for s in (1.0, -1.0):
            add_closed_polygon(sk, [(xl, y, z) for y, z in box_profil_klaue(g, s)])
        sk.isComputeDeferred = False
        extrude_sketch_symmetric(comp, sk, KLAUE_B, DAZU)

    # 5. Auflagen: Die Box liegt auf den beiden Laschen (Brücke zwischen den Tunnelwänden)
    for sx in (1.0, -1.0):
        xl = sx * g['x_lasche']
        quader(comp, '05_Auflage', xl - KLAUE_B / 2.0, xl + KLAUE_B / 2.0, -g['t_in'] - 0.01, g['t_in'] + 0.01,
               g['z_auflage'], g['z_tc'] + 0.01, DAZU)

    # 6. Riegellöcher quer durch beide Klauen, auf Höhe des Laschenschlitzes (unten etwas länger)
    sk = comp.sketches.add(comp.xZConstructionPlane)
    sk.name = '06_Riegelloecher'
    sk.isComputeDeferred = True
    hw = p['w_foot_slot'] / 2.0
    lo, hi = g['z_loch']
    for sx in (1.0, -1.0):
        xl = sx * g['x_lasche']
        add_closed_polygon(sk, [(xl - hw, 0.0, lo), (xl + hw, 0.0, lo), (xl + hw, 0.0, hi), (xl - hw, 0.0, hi)])
    sk.isComputeDeferred = False
    extrude_sketch_symmetric(comp, sk, 2.0 * (g['k_out'] + 2.0), WEG)

    # 7. Kabeldurchlässe in der Tunneldecke über der Ausbrechmembran (beide Seiten)
    for sx in (1.0, -1.0):
        xk = sx * g['x_kabel']
        quader(comp, '07_Kabeldurchlass', xk - KABEL_DURCHLASS / 2.0, xk + KABEL_DURCHLASS / 2.0,
               -g['y_kabel'], g['y_kabel'], g['z_tc'] - 1.0, g['z_cf'] + 1.0, WEG)

    # 8. Dome für die Einschmelzgewinde des Deckels, unten 45° zur Wand
    d = box_dome(g)
    for (xa, xb), sy in d['x']:
        sk = skizze_polygon_yz(comp, '08_Dom', (xa + xb) / 2.0, box_profil_dom(g, d, sy))
        extrude_sketch_symmetric(comp, sk, xb - xa, DAZU)
    for xm, ym in d['punkte']:
        zylinder(comp, '09_Einsatzloch', xm, ym, EINSATZ[0], d['z_oben'] - EINSATZ_TIEFE, d['z_oben'] + 1.0, WEG)
        zylinder(comp, '09_Einsatzfase', xm, ym, EINSATZ[0] + 2.0 * EINSATZ_FASE, d['z_oben'] - EINSATZ_FASE,
                 d['z_oben'] + 1.0, WEG)

    # 9. Akkuplatte: zwei Stützen auf der Schräge, Loch für die M6 durch die Längswand
    a = box_akku(g)
    for x0, x1 in a['stuetzen_x']:
        sk = skizze_polygon_yz(comp, '10_Akkustuetze', (x0 + x1) / 2.0, box_profil_stuetze(g, a))
        extrude_sketch_symmetric(comp, sk, x1 - x0, DAZU)
    lx, lz = a['loch']
    y_start = g['di2'] - 1.0
    sk = comp.sketches.add(plane_at_coord(comp, comp.xZConstructionPlane, 1, y_start))
    sk.name = '11_Loch_M6'
    sk.sketchCurves.sketchCircles.addByCenterRadius(pt_sketch(sk, lx, y_start, lz), mm(M6_LOCH / 2.0))
    extrude_sketch(comp, sk, adsk.core.Vector3D.create(0, 1, 0), BOX_WAND + 2.0, WEG)

    # 10. Senkrechte Außenkanten runden (wie die Box der Napfstation)
    kanten_runden(comp, box, _ecke_senkrecht(g['x2'], g['d2']), BOX_ECKE_R, 'Elektronikbox Ecken', warnungen)
    return box


def build_box_deckel(comp, p, warnungen):
    """Deckel der Elektronikbox, flach zum Drucken: Platte auf z = 0, Kragen nach oben, 4 Löcher M3."""
    g = box_masse(p)
    feat = quader(comp, '01_Deckelplatte', -g['x2'], g['x2'], -g['d2'], g['d2'], 0.0, BOX_DECKEL_D, NEU,
                  'Elektronikbox_Deckel')
    deckel = feat.bodies.item(0)
    xa, ya = g['xi2'] - KRAGEN_SPIEL, g['di2'] - KRAGEN_SPIEL
    quader(comp, '02_Kragen', -xa, xa, -ya, ya, BOX_DECKEL_D, BOX_DECKEL_D + KRAGEN_H, DAZU)
    quader(comp, '03_Kragen_innen', -(xa - KRAGEN_B), xa - KRAGEN_B, -(ya - KRAGEN_B), ya - KRAGEN_B,
           BOX_DECKEL_D, BOX_DECKEL_D + KRAGEN_H + 1.0, WEG)
    # Die Löcher liegen symmetrisch in y, deshalb passen sie auch auf den gewendeten Deckel
    for xm, ym in box_dome(g)['punkte']:
        zylinder(comp, '04_Schraubenloch', xm, ym, DECKEL_LOCH, 0.0, BOX_DECKEL_D + KRAGEN_H + 1.0, WEG)
    kanten_runden(comp, deckel, _ecke_senkrecht(g['x2'], g['d2']), BOX_ECKE_R, 'Deckel Ecken', warnungen)
    return deckel


def build_ref_akku(comp, p):
    """Platzhalter von Akkuplatte und NP-F750 (eigene Komponente, wird nicht exportiert)."""
    a = box_akku(box_masse(p))
    for name, key in (('REF_Akkuplatte', 'platte'), ('REF_NPF750', 'npf')):
        (x0, x1), (y0, y1), (z0, z1) = a[key]
        quader(comp, name, x0, x1, y0, y1, z0, z1, NEU, name)


def hinweise_box(p):
    g = box_masse(p)
    s = standsicherheit(p, g)
    return [
        'Elektronikbox aufrecht drucken (Tunnel und Klauen unten, Brim, keine Stützen: Schrägen 45°, die Brücke '
        'über dem Tunnel ist {:.1f} mm lang). Deckel flach, Kragen oben.'.format(2 * g['t_in']),
        'Anbauen: Box von oben auf den oberen Schenkel setzen (Klauen über die beiden Laschen), je einen '
        'Riegel_Standfuss quer durch Klaue, Laschenschlitz und Klaue stecken, bis er einrastet. Zuleitung: Membran '
        'bei x = {:.0f} mm in {} ausbrechen, durch den Durchlass in der Tunneldecke in die Box.'.format(
            g['x_kabel'], rahmen_a_oben(p)),
        'Deckel: 4 Einschmelzgewinde M3 (ruthex RX-M3 x 5,7) mit dem Lötkolben in die Dome, Schrauben {}. '
        'Akkuplatte mit M6 x 10 und Scheibe von außen durch die Längswand (Gewindetiefe vorher messen).'.format(
            SCHRAUBE_DECKEL),
        'Die Box sitzt direkt über der Spule: Lesemodul und Trimmer erst mit aufgesetzter, bestückter Box '
        'abgleichen (Akku und Elektronik verstimmen die Spule etwas).',
        'Standsicherheit (Schätzung): kippt quer ab ca. {:.0f}° statt {:.0f}° ohne Box. Wenn sie zu leicht '
        'umfällt: FUSS_SPANNWEITE vergrößern (für 20° ca. {:.0f} mm) oder die Füße beschweren.'.format(
            s['winkel'], s['winkel_ohne'], s['spannweite_20']),
    ]


def hinweise(p):
    getrennt = p['oben'] is not p
    if getrennt:
        teile = ('je 1x Rahmen_A_oben, Rahmen_B_oben, Deckel_A_oben, Deckel_B_oben (neu, Rev. 5) und je 1x '
                 'Rahmen_A, Rahmen_B, Deckel_A, Deckel_B (unten, wie Rev. 3)')
    else:
        teile = '2x Rahmen_A, 2x Rahmen_B, 2x Deckel_A, 2x Deckel_B'
    teile += ', 2x Standfuss, 4x Verbindungskeil, {}x Riegel_Standfuss'.format(4 if ELEKTRONIKBOX else 2)
    if ELEKTRONIKBOX:
        teile += ', 1x Elektronikbox, 1x Elektronikbox_Deckel'
    anzahl_stl = 7 + (4 if getrennt else 0) + (2 if ELEKTRONIKBOX else 0)
    rev5 = []
    if getrennt:
        rev5 = [
            'Rev. 5 (Nut {:.0f} mm höher): Von den gedruckten Rev.-3-Teilen bleiben die unteren Rahmen_A '
            '(links unten) und Rahmen_B (rechts unten) mit ihren Deckel_A und Deckel_B, die Standfüße, Keile und '
            'Riegel. Neu drucken nur Rahmen_A_oben (rechts oben), Rahmen_B_oben (links oben) und ihre Deckel_A_oben, '
            'Deckel_B_oben: Die alten oberen Deckel sind {:.0f} mm zu kurz und ließen an den Seiten einen Spalt '
            'über der Spule.'.format(p['top_extra'], p['top_extra']),
            'Rahmen_A_oben und Rahmen_B_oben stecken an denselben Stößen in die unteren Teile wie bisher '
            '(Schwalbenschwänze und Bodennasen auf gleicher Höhe), nur ihre senkrechten Schenkel sind {:.0f} mm länger. '
            'Die Ausbrechmembran für die Zuleitung ist im neuen Rahmen_A_oben noch zu.'.format(p['top_extra']),
        ]
    return rev5 + [
        'Schnelldruck auf dem Bambu Lab A1 (PETG, Schicht 0,2 mm, 6 Wandlinien -> 0 % Infill, 0 % Stützen, '
        'Rahmen, Deckel, Füße, Keile und Riegel liegen lokal flach auf z = 0): {}. REF_Spule und REF_Akku '
        'nicht drucken.'.format(teile),
        'Platzsparendes Verschachteln im Slicer: Da das U-Profil nur {:.1f} mm schmal ist, lassen sich je '
        '2–3 L-Rahmensegmente diagonal ineinander verschachtelt gemeinsam auf einer A1-Druckplatte drucken.'.format(
            p['hx_out'] - p['hx_in']
        ),
        'Zusammenbau & Einlegen: Rahmen_A und Rahmen_B an den 4 Schwalbenschwänzen zusammenstecken und von außen '
        'die 4 Verbindungskeil bündig eindrücken. Fertig gewickelte Spule ({:.0f} x {:.0f} mm) in die {:.1f} mm '
        'breite Nut legen, Zuleitung an einem Rahmen_A durch die {:.2f}-mm-Ausbrechmembran nach außen führen und '
        'die 4 Deckel_A / Deckel_B bündig einklipsen (Klemmrippen halten katzensicher ohne Schrauben).'.format(
            p['coil_width'], p['coil_height'] + p['top_extra'], p['slot_width'], p['knockout_wall']
        ),
        'Falls deine Spule in Durchlaufrichtung flacher als {:.0f} mm ist (z. B. dünner Drahtstrang 5 mm statt '
        '30 mm Band), einfach NUT_TIEFE bzw. Parameter slot_depth kleiner stellen – das halbiert die Druckzeit '
        'nochmals.'.format(p['slot_depth'] - 2.0),
        'STL-Export: Oben im Skript STL_EXPORT = True setzen (schreibt alle {} Druckteile nach '
        '~/Desktop/FusionExport/Spulenhalterung).'.format(anzahl_stl),
    ] + (hinweise_box(p) if ELEKTRONIKBOX else [])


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
            doc.name = '{}_r{}'.format(SKRIPT_NAME, REVISION)
        except RuntimeError:
            pass
        design = adsk.fusion.Design.cast(app.activeProduct)
        design.designType = adsk.fusion.DesignTypes.ParametricDesignType
        root = design.rootComponent

        # Benutzerparameter unter 'Ändern -> Parameter ändern' anlegen
        coil_width = ensure_user_param(design, 'coil_width', SPULE_B, 'Spulen-Aussenmass quer (mm)')
        coil_height = ensure_user_param(design, 'coil_height', SPULE_H, 'Spulen-Aussenmass hoch (mm)')
        outer_play = ensure_user_param(design, 'outer_play', NUT_SPIEL_AUSSEN, 'Einlegespiel aussen je Seite (mm)')
        slot_width = ensure_user_param(design, 'slot_width', NUT_BREITE, 'Breite der Spulennut (mm)')
        slot_depth = ensure_user_param(design, 'slot_depth', NUT_TIEFE, 'Tiefe der Spulennut (mm)')
        corner_radius = ensure_user_param(design, 'corner_radius', ECKE_R, 'Eckradius der Spulennut (mm)')
        wall_thick = ensure_user_param(design, 'wall_thick', WAND_D, 'Wandstaerke des U-Profils (mm)')
        floor_thick = ensure_user_param(design, 'floor_thick', BODEN_D, 'Bodendicke der Spulenkammer (mm)')
        lid_thick = ensure_user_param(design, 'lid_thick', DECKEL_D, 'Dicke des buendigen Klemmdeckels (mm)')
        clearance = ensure_user_param(design, 'clearance', STECK_SPIEL, 'Steckspiel der Verbinder (mm)')
        foot_span = ensure_user_param(design, 'foot_span', FUSS_SPANNWEITE, 'Standfuss-Spannweite quer (mm)')
        foot_drop = ensure_user_param(design, 'foot_drop', FUSS_FREI, 'Bodenfreiheit im Stand (mm)')
        top_extra = ensure_user_param(design, 'top_extra', OBEN_LAENGER,
                                      'Obere Rahmenteile: senkrechte Schenkel so viel laenger (mm, Rev. 5)')

        params = abgeleitete_masse(
            coil_width, coil_height, outer_play, slot_width, slot_depth,
            corner_radius, wall_thick, floor_thick, lid_thick, clearance, foot_span, foot_drop, top_extra,
        )
        # Rev. 5: obere Rahmenteile und Deckel mit längeren senkrechten Schenkeln (eigene Komponenten)
        p_oben = params['oben']
        getrennt = p_oben is not params

        H_total = params['H_total']
        hy_out = params['hy_out']            # unten (Standfüße)
        hy_out_oben = p_oben['hy_out']       # oben (Elektronikbox, oberer Verbindungskeil)
        hx_out = params['hx_out']
        s_foot_x = params['s_foot_x']
        foot_thick = params['foot_thick']

        occs = root.occurrences
        initial_occs = []

        def isolate_and_register(new_occ):
            for prev_occ in initial_occs:
                try:
                    prev_occ.isLightBulbOn = False
                except Exception:
                    pass
            initial_occs.append(new_occ)

        # 1. Alle Einzelteil-Komponenten lokal flach auf z = 0 aufbauen.
        #    Oben (0°): Rahmen_A rechts, Rahmen_B links; unten die 180°-Instanzen. Ab Rev. 5 sind die
        #    oberen eigene, längere Komponenten (_oben), die unteren bleiben wie Rev. 3.
        mat_oben = make_z_rot_matrix(0.0, 0.0)
        mat_unten = make_z_rot_matrix(180.0, 0.0)
        # Deckel #1 (180° um Y gedreht -> liegt bündig oben auf dem oberen Rahmen), Deckel #2 (180° um X
        # gedreht -> liegt auf dem unteren Rahmen in -X/-Y bzw. +X/-Y)
        mat_deckel_oben = make_cs_matrix(0.0, 0.0, H_total, (-1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, -1.0))
        mat_deckel_unten = make_cs_matrix(0.0, 0.0, H_total, (1.0, 0.0, 0.0), (0.0, -1.0, 0.0), (0.0, 0.0, -1.0))

        def neues_teil(name, matrix, baue):
            occ = occs.addNewComponent(matrix)
            isolate_and_register(occ)
            occ.component.name = name
            baue(occ.component)
            return occ

        sfx = '_oben' if getrennt else ''
        comp_ra_o = neues_teil('Rahmen_A' + sfx, mat_oben,
                               lambda c: build_rahmen_segment(c, p_oben, is_male_a=True)).component
        comp_rb_o = neues_teil('Rahmen_B' + sfx, mat_oben,
                               lambda c: build_rahmen_segment(c, p_oben, is_male_a=False)).component
        comp_da_o = neues_teil('Deckel_A' + sfx, mat_deckel_oben,
                               lambda c: build_deckel_segment(c, p_oben, for_rahmen_a=True)).component
        comp_db_o = neues_teil('Deckel_B' + sfx, mat_deckel_oben,
                               lambda c: build_deckel_segment(c, p_oben, for_rahmen_a=False)).component
        bauorte_unten = []
        if getrennt:
            # Die unteren Teile entstehen wie in Rev. 3 an derselben Stelle wie die oberen (Rahmen ungedreht,
            # Deckel #1) und werden in Schritt 2 wie bisher als 180°-Instanz nach unten gesetzt; ihr Bauort
            # wird danach entfernt. So entstehen sie genau wie die gedruckten Rev.-3-Teile.
            bauorte_unten = [
                neues_teil('Rahmen_A', mat_oben, lambda c: build_rahmen_segment(c, params, is_male_a=True)),
                neues_teil('Rahmen_B', mat_oben, lambda c: build_rahmen_segment(c, params, is_male_a=False)),
                neues_teil('Deckel_A', mat_deckel_oben, lambda c: build_deckel_segment(c, params, for_rahmen_a=True)),
                neues_teil('Deckel_B', mat_deckel_oben, lambda c: build_deckel_segment(c, params, for_rahmen_a=False)),
            ]
            comp_ra, comp_rb, comp_da, comp_db = (occ.component for occ in bauorte_unten)
        else:
            comp_ra, comp_rb, comp_da, comp_db = comp_ra_o, comp_rb_o, comp_da_o, comp_db_o

        # Standfuss links unten (bei X = -s_foot_x, Y = -hy_out)
        mat_foot_l = make_cs_matrix(
            -s_foot_x + foot_thick / 2.0, -hy_out, H_total / 2.0,
            (0.0, 0.0, 1.0), (0.0, 1.0, 0.0), (-1.0, 0.0, 0.0),
        )
        occ_foot_l = occs.addNewComponent(mat_foot_l)
        isolate_and_register(occ_foot_l)
        comp_foot = occ_foot_l.component
        comp_foot.name = 'Standfuss'
        build_standfuss(comp_foot, params)

        # Verbindungskeil #1 (Stoß oben bei X = -d_pin, von außen nach innen gesteckt)
        z_pin = params['z_pin_bot'] + 0.7 * clearance
        mat_keil_top = make_cs_matrix(
            -params['d_pin'], hy_out_oben + params['boss_extra'], z_pin,
            (-1.0, 0.0, 0.0), (0.0, -1.0, 0.0), (0.0, 0.0, 1.0),
        )
        occ_keil_1 = occs.addNewComponent(mat_keil_top)
        isolate_and_register(occ_keil_1)
        comp_keil = occ_keil_1.component
        comp_keil.name = 'Verbindungskeil'
        build_verbindungskeil(comp_keil, params)

        # Riegel_Standfuss links
        bar_thick = params['h_foot_slot'] - 1.5 * clearance
        y_fslot = hy_out + params['lug_extra'] * 0.52              # untere Laschen (Standfüße)
        y_fslot_oben = hy_out_oben + params['lug_extra'] * 0.52    # obere Laschen (Elektronikbox)
        jaw_outer_z = H_total + clearance + params['jaw_wall']
        mat_fpin_l = make_cs_matrix(
            -s_foot_x, -y_fslot - bar_thick / 2.0, jaw_outer_z,
            (0.0, 0.0, -1.0), (-1.0, 0.0, 0.0), (0.0, 1.0, 0.0),
        )
        occ_fpin_l = occs.addNewComponent(mat_fpin_l)
        isolate_and_register(occ_fpin_l)
        comp_fpin = occ_fpin_l.component
        comp_fpin.name = 'Riegel_Standfuss'
        build_riegel_standfuss(comp_fpin, params)

        # Elektronikbox auf dem oberen Schenkel (Rev. 4): System der Box -> Welt
        # x bleibt x, y der Box = -z der Welt, z der Box = +y der Welt (ab der Rahmenoberseite)
        warnungen = []
        comp_box = comp_deckel = None
        if ELEKTRONIKBOX:
            gb = box_masse(params)
            mat_box = make_cs_matrix(0.0, hy_out_oben, H_total / 2.0, (1.0, 0.0, 0.0), (0.0, 0.0, -1.0),
                                     (0.0, 1.0, 0.0))
            occ_box = occs.addNewComponent(mat_box)
            isolate_and_register(occ_box)
            comp_box = occ_box.component
            comp_box.name = 'Elektronikbox'
            build_elektronikbox(comp_box, params, warnungen)

            # Deckel liegt zum Drucken flach (Kragen oben), im Modell gewendet auf der Box
            mat_deckel = make_cs_matrix(0.0, hy_out_oben + gb['z_top'] + BOX_DECKEL_D, H_total / 2.0,
                                        (1.0, 0.0, 0.0), (0.0, 0.0, 1.0), (0.0, -1.0, 0.0))
            occ_deckel = occs.addNewComponent(mat_deckel)
            isolate_and_register(occ_deckel)
            comp_deckel = occ_deckel.component
            comp_deckel.name = 'Elektronikbox_Deckel'
            build_box_deckel(comp_deckel, params, warnungen)

            occ_akku = occs.addNewComponent(mat_box)
            isolate_and_register(occ_akku)
            comp_akku = occ_akku.component
            comp_akku.name = 'REF_Akku'
            build_ref_akku(comp_akku, params)

        # Referenzkörper der eingelegten Spule in root
        for prev_occ in initial_occs:
            try:
                prev_occ.isLightBulbOn = False
            except Exception:
                pass
        build_ref_spule(root, params)

        for occ_item in initial_occs:
            try:
                occ_item.isLightBulbOn = True
            except Exception:
                pass

        # 2. Gegenüberliegende 180°-Instanzen platzieren (ab Rev. 5 die eigenen unteren Teile)
        occs.addExistingComponent(comp_ra, mat_unten)
        occs.addExistingComponent(comp_rb, mat_unten)
        occs.addExistingComponent(comp_da, mat_deckel_unten)
        occs.addExistingComponent(comp_db, mat_deckel_unten)
        for occ_bau in bauorte_unten:      # Bauort der unteren Teile entfernen (Komponente bleibt unten)
            if occ_bau in initial_occs:
                initial_occs.remove(occ_bau)
            occ_bau.deleteMe()

        # Übrige 3 Verbindungskeile (unten, rechts, links)
        occs.addExistingComponent(
            comp_keil,
            make_cs_matrix(
                params['d_pin'], -(hy_out + params['boss_extra']), z_pin,
                (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0),
            ),
        )
        occs.addExistingComponent(
            comp_keil,
            make_cs_matrix(
                hx_out + params['boss_extra'], -params['d_pin'], z_pin,
                (0.0, 1.0, 0.0), (-1.0, 0.0, 0.0), (0.0, 0.0, 1.0),
            ),
        )
        occs.addExistingComponent(
            comp_keil,
            make_cs_matrix(
                -(hx_out + params['boss_extra']), params['d_pin'], z_pin,
                (0.0, -1.0, 0.0), (1.0, 0.0, 0.0), (0.0, 0.0, 1.0),
            ),
        )

        # Rechter Standfuß + rechter Snap-Fit-Riegel (bei X = +s_foot_x)
        occs.addExistingComponent(
            comp_foot,
            make_cs_matrix(
                s_foot_x + foot_thick / 2.0, -hy_out, H_total / 2.0,
                (0.0, 0.0, 1.0), (0.0, 1.0, 0.0), (-1.0, 0.0, 0.0),
            ),
        )
        occs.addExistingComponent(
            comp_fpin,
            make_cs_matrix(
                s_foot_x, -y_fslot - bar_thick / 2.0, jaw_outer_z,
                (0.0, 0.0, -1.0), (-1.0, 0.0, 0.0), (0.0, 1.0, 0.0),
            ),
        )

        # Zwei weitere Riegel halten die Klauen der Elektronikbox an den oberen Laschen
        if ELEKTRONIKBOX:
            for sx in (1.0, -1.0):
                occs.addExistingComponent(
                    comp_fpin,
                    make_cs_matrix(
                        sx * s_foot_x, y_fslot_oben - bar_thick / 2.0, jaw_outer_z,
                        (0.0, 0.0, -1.0), (-1.0, 0.0, 0.0), (0.0, 1.0, 0.0),
                    ),
                )

        # 3. Materialien über den Standardblock zuweisen
        comps = design.allComponents
        for k in range(comps.count):
            c_it = comps.item(k)
            for i in range(c_it.bRepBodies.count):
                b = c_it.bRepBodies.item(i)
                for praefix, mat in MATERIAL_PRAEFIX:
                    if b.name.startswith(praefix):
                        material_zuweisen(app, design, b, mat)
                        break

        # 4. Optionaler automatischer STL-Export
        export_hinweis = []
        if STL_EXPORT:
            os.makedirs(EXPORT_ORDNER, exist_ok=True)
            export_mgr = design.exportManager
            if getrennt:
                stl_ziele = [
                    (comp_ra_o, '1_Rahmen_A_oben_1x.stl'),
                    (comp_rb_o, '2_Rahmen_B_oben_1x.stl'),
                    (comp_da_o, '3_Deckel_A_oben_1x.stl'),
                    (comp_db_o, '4_Deckel_B_oben_1x.stl'),
                    (comp_ra, '1_Rahmen_A_1x.stl'),
                    (comp_rb, '2_Rahmen_B_1x.stl'),
                    (comp_da, '3_Deckel_A_1x.stl'),
                    (comp_db, '4_Deckel_B_1x.stl'),
                ]
            else:
                stl_ziele = [
                    (comp_ra, '1_Rahmen_A_2x.stl'),
                    (comp_rb, '2_Rahmen_B_2x.stl'),
                    (comp_da, '3_Deckel_A_2x.stl'),
                    (comp_db, '4_Deckel_B_2x.stl'),
                ]
            stl_ziele += [
                (comp_foot, '5_Standfuss_2x.stl'),
                (comp_keil, '6_Verbindungskeil_4x.stl'),
                (comp_fpin, '7_Riegel_Standfuss_{}x.stl'.format(4 if ELEKTRONIKBOX else 2)),
            ]
            if ELEKTRONIKBOX:
                stl_ziele += [(comp_box, '8_Elektronikbox_1x.stl'), (comp_deckel, '9_Elektronikbox_Deckel_1x.stl')]
            for comp_item, dateiname in stl_ziele:
                pfad = os.path.join(EXPORT_ORDNER, dateiname)
                opts = export_mgr.createSTLExportOptions(comp_item, pfad)
                opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
                export_mgr.execute(opts)
            export_hinweis.append('STL-Dateien exportiert nach: {}'.format(EXPORT_ORDNER))

        app.activeViewport.fit()
        validierungs_bericht(app, design, ui, warnungen + zeilen + [''] + hinweise(params) + export_hinweis)

    except:
        if ui:
            ui.messageBox('Skript fehlgeschlagen:\n{}'.format(traceback.format_exc()))


def schnitt_svg(p, pfad):
    """Zeichnet die Elektronikbox ohne Fusion: Schnitt an der Lasche, Schnitt am Akku, Längsschnitt (SVG)."""
    g = box_masse(p)
    a = box_akku(g)
    d = box_dome(g)
    k = 3.0                                     # px pro mm
    teile = []
    farbe = {'rahmen': '#b8b8b8', 'box': '#9cc3e6', 'riegel': '#e07b39', 'akku': '#7fbf7f', 'npf': '#cfe8cf',
             'luft': '#ffffff'}

    def poly(ox, oy, pts, f, rand='#333', strich=0.6, extra=''):
        teile.append('<polygon points="{}" fill="{}" stroke="{}" stroke-width="{}"{}/>'.format(
            ' '.join('{:.1f},{:.1f}'.format(ox + u * k, oy - v * k) for u, v in pts), f, rand, strich, extra))

    def rechteck(ox, oy, u0, u1, v0, v1, f, **kw):
        poly(ox, oy, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], f, **kw)

    def text(ox, oy, u, v, s, gr=11, anker='start'):
        teile.append('<text x="{:.1f}" y="{:.1f}" font-size="{}" text-anchor="{}" font-family="sans-serif">{}</text>'.format(
            ox + u * k, oy - v * k, gr, anker, s))

    hz = g['hz']
    tiefe_rahmen = p['hy_out'] - p['hy_in']
    nut = (-(p['hy_out'] - (p['hy_out'] - p['wall_thick'])), -(tiefe_rahmen - p['wall_thick']))
    so, sh = g['z_schlitz']
    zr = (so + sh) / 2.0

    def querschnitt(ox, oy, an_lasche):
        rechteck(ox, oy, -hz, hz, -tiefe_rahmen, 0.0, farbe['rahmen'])
        rechteck(ox, oy, -hz + p['floor_thick'], hz - p['lid_thick'], nut[1], nut[0], farbe['luft'], strich=0.3)
        poly(ox, oy, box_profil_aussen(g), farbe['box'])
        poly(ox, oy, box_profil_innen(g, oben=0.0), farbe['luft'])
        poly(ox, oy, [(y, max(z, g['z_nb'])) for y, z in box_profil_tunnel(g)], farbe['luft'])
        rechteck(ox, oy, -hz, hz, -tiefe_rahmen, 0.0, farbe['rahmen'])
        rechteck(ox, oy, -hz + p['floor_thick'], hz - p['lid_thick'], nut[1], nut[0], farbe['luft'], strich=0.3)
        if an_lasche:
            for s in (1, -1):
                poly(ox, oy, box_profil_klaue(g, s), farbe['box'], strich=0.0)
                rechteck(ox, oy, s * g['t_in'], s * g['k_out'], g['z_loch'][0], g['z_loch'][1], farbe['luft'], strich=0.3)
            rechteck(ox, oy, -g['t_in'], g['t_in'], g['z_auflage'], g['z_tc'], farbe['box'], strich=0.3)
            rechteck(ox, oy, -hz, hz, 0.0, p['lug_extra'], farbe['rahmen'])
            rechteck(ox, oy, -hz, hz, so, sh, farbe['luft'], strich=0.3)
            rd = g['riegel_d'] / 2.0
            rechteck(ox, oy, -g['k_out'] - 6.0, g['k_out'] + 5.8, zr - rd, zr + rd, farbe['riegel'])
            text(ox, oy, g['k_out'] + 7.0, zr - 1.0, 'Riegel_Standfuss', 10)
            text(ox, oy, -g['k_out'] - 1.0, g['z_nb'] - 4.0, 'Klaue', 10, 'end')
            text(ox, oy, 0.0, 16.0, 'Auflage auf der Lasche', 10, 'middle')
        else:
            (x0, x1), (y0, y1), (z0, z1) = a['platte']
            rechteck(ox, oy, y0, y1, z0, z1, farbe['akku'])
            (_, _), (n0, n1), (m0, m1) = a['npf']
            rechteck(ox, oy, n0, n1, m0, m1, farbe['npf'])
            poly(ox, oy, box_profil_stuetze(g, a), farbe['box'], strich=0.3)
            lx, lz = a['loch']
            rechteck(ox, oy, g['di2'], g['d2'], lz - M6_LOCH / 2.0, lz + M6_LOCH / 2.0, farbe['luft'], strich=0.3)
            text(ox, oy, g['d2'] + 2.0, lz - 1.0, 'M6', 10)
            text(ox, oy, (y0 + y1) / 2.0, z1 + 2.0, 'Akkuplatte', 10, 'middle')
            text(ox, oy, (n0 + n1) / 2.0, (m0 + m1) / 2.0, 'NP-F750', 10, 'middle')
        text(ox, oy, 0.0, -tiefe_rahmen / 2.0 - 1.5, 'Rahmen', 10, 'middle')
        text(ox, oy, 0.0, g['z_top'] + 4.0, 'y quer zur Spule, z ab Rahmenoberseite', 10, 'middle')

    oy1 = 40 + (g['z_top'] + 16.0) * k
    querschnitt(30 + (g['d2'] + 40.0) * k, oy1, True)
    text(30 + (g['d2'] + 40.0) * k, oy1, 0.0, g['z_top'] + 10.0,
         'Schnitt an der Lasche (x = ±{:.1f} mm)'.format(g['x_lasche']), 13, 'middle')
    ox2 = 30 + (3.0 * g['d2'] + 110.0) * k
    querschnitt(ox2, oy1, False)
    text(ox2, oy1, 0.0, g['z_top'] + 10.0, 'Schnitt am Akku (x = {:.0f} mm)'.format(AKKU_X), 13, 'middle')

    # Längsschnitt bei y = 0 (Blick quer zur Spulenebene), Rahmen mit Laschen und Verbindermuffe
    oy2 = oy1 + (g['z_top'] + tiefe_rahmen + 40.0) * k
    ox3 = 30 + (p['cx'] + 10.0) * k
    rechteck(ox3, oy2, -p['cx'] - 5.0, p['cx'] + 5.0, -tiefe_rahmen, 0.0, farbe['rahmen'])
    be = p['boss_extra']
    poly(ox3, oy2, [(-p['boss_flat'] - be, 0.0), (p['boss_flat'] + be, 0.0), (p['boss_flat'], be), (-p['boss_flat'], be)],
         farbe['rahmen'])
    for sx in (1, -1):
        xl, lf, le = sx * g['x_lasche'], p['lug_flat'] / 2.0, p['lug_extra']
        poly(ox3, oy2, [(xl - lf - le, 0.0), (xl + lf + le, 0.0), (xl + lf, le), (xl - lf, le)], farbe['rahmen'])
        rechteck(ox3, oy2, xl - p['w_foot_slot'] / 2.0, xl + p['w_foot_slot'] / 2.0, so, sh, farbe['luft'], strich=0.3)
        rd = g['riegel_d'] / 2.0
        rechteck(ox3, oy2, xl - (p['w_foot_slot'] - 1.5 * p['clearance']) / 2.0,
                 xl + (p['w_foot_slot'] - 1.5 * p['clearance']) / 2.0, zr - rd, zr + rd, farbe['riegel'])
    # Box: Wände außen gestrichelt, innen Boden, Tunneldecke, Auflagen, Durchlässe, Dome, Akku
    gestr = ' stroke-dasharray="4 3"'
    rechteck(ox3, oy2, -g['x2'], g['x2'], g['z_nb'], g['z_top'], 'none', rand='#1f5f99', strich=1.0, extra=gestr)
    rechteck(ox3, oy2, -g['x2'], g['x2'], g['z_tc'], g['z_cf'], farbe['box'], strich=0.3)
    rechteck(ox3, oy2, -g['x2'], -g['xi2'], g['z_cf'], g['z_top'], farbe['box'], strich=0.3)
    rechteck(ox3, oy2, g['xi2'], g['x2'], g['z_cf'], g['z_top'], farbe['box'], strich=0.3)
    for sx in (1, -1):
        xl = sx * g['x_lasche']
        rechteck(ox3, oy2, xl - KLAUE_B / 2.0, xl + KLAUE_B / 2.0, g['z_auflage'], g['z_tc'], farbe['box'], strich=0.3)
        rechteck(ox3, oy2, xl - KLAUE_B / 2.0, xl + KLAUE_B / 2.0, g['z_nb'], 0.0, 'none', rand='#1f5f99', extra=gestr)
        xk = sx * g['x_kabel']
        rechteck(ox3, oy2, xk - KABEL_DURCHLASS / 2.0, xk + KABEL_DURCHLASS / 2.0, g['z_tc'], g['z_cf'], farbe['luft'],
                 strich=0.3)
    for (xa, xb), sy in d['x']:
        if sy > 0:
            rechteck(ox3, oy2, xa, xb, d['z_gerade'], d['z_oben'], farbe['box'], strich=0.3)
    (x0, x1), _, (z0, z1) = a['platte']
    rechteck(ox3, oy2, x0, x1, z0, z1, farbe['akku'])
    for s0, s1 in a['stuetzen_x']:
        rechteck(ox3, oy2, s0, s1, g['z_cf'], z0, farbe['box'], strich=0.3)
    rechteck(ox3, oy2, -g['x2'], g['x2'], g['z_top'], g['z_top'] + BOX_DECKEL_D, farbe['box'])
    text(ox3, oy2, 0.0, g['z_top'] + 12.0, 'Längsschnitt bei y = 0 (gestrichelt: Box außen und Klauen)', 13, 'middle')
    text(ox3, oy2, g['x_kabel'], g['z_cf'] + 3.0, 'Kabeldurchlass', 10, 'middle')
    text(ox3, oy2, -g['x_kabel'], g['z_cf'] + 3.0, 'Kabeldurchlass', 10, 'middle')
    text(ox3, oy2, 0.0, be + 3.0, 'Verbindermuffe', 10, 'middle')
    text(ox3, oy2, (x0 + x1) / 2.0, (z0 + z1) / 2.0, 'Akkuplatte', 10, 'middle')
    text(ox3, oy2, g['x_lasche'], -tiefe_rahmen - 5.0, 'Lasche mit Riegel', 10, 'middle')
    text(ox3, oy2, -g['x_lasche'], -tiefe_rahmen - 5.0, 'Lasche mit Riegel', 10, 'middle')

    breite = max(ox3 + (p['cx'] + 15.0) * k, ox2 + (g['d2'] + 25.0) * k)
    hoehe = oy2 + (tiefe_rahmen + 12.0) * k
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="{:.0f}" height="{:.0f}" viewBox="0 0 {:.0f} {:.0f}">'.format(
        breite, hoehe, breite, hoehe), '<rect width="100%" height="100%" fill="white"/>']
    svg.append('<text x="10" y="18" font-size="13" font-family="sans-serif">{} Rev. {}: Elektronikbox auf dem oberen '
               'Schenkel ({:.0f} x {:.0f} mm, Maßstab {:.0f} px/mm)</text>'.format(SKRIPT_NAME, REVISION, BOX_L, BOX_D, k))
    with open(pfad, 'w', encoding='utf-8') as f:
        f.write('\n'.join(svg + teile + ['</svg>', '']))


if __name__ == '__main__' and adsk is None:
    z, f = pruefen()
    if '--schnitt' in sys.argv and ELEKTRONIKBOX:
        ziel = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'schnitt_elektronikbox.svg')
        schnitt_svg(abgeleitete_masse(), ziel)
        z.append('Schnitt gezeichnet: {}'.format(ziel))
    print('\n'.join(z))
    print('\n'.join('FEHLER: ' + x for x in f) if f else 'Prüfung bestanden')
    sys.exit(1 if f else 0)
