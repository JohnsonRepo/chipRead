"""Schaltplan der Eigenbau-Falle als Übersicht (SVG).

Zeichnet alle Teilschaltungen aus docs/10 auf ein Blatt. Verbindungen zum
ESP32 laufen über farbige Fähnchen: Ein Fähnchen „GPIO 8“ ist mit dem
gleichnamigen Pin am ESP32 verbunden. Die drei Highside-Schalter (Q1, Q4, Q6)
sind als Kästchen gezeichnet, ihr Aufbau steht einmal im Kasten darunter.

Aufruf:  python3 schaltplan.py                      -> schaltplan.svg (weißer Grund)
         python3 schaltplan.py --seite fragment.svg  -> zusätzlich Fassung für eine
                                                       HTML-Seite (Farben aus CSS-Variablen)
"""
import argparse
import math
from pathlib import Path

W, H = 2100, 1450
SW = 1.6
FONT = "'Barlow Semi Condensed', 'Arial Narrow', Arial, sans-serif"
MONO = "'JetBrains Mono', Consolas, monospace"

FARBEN = {
    "datei": {"INK": "#1d2329", "ACC": "#0f6b8c", "ACCBG": "#e4f2f7", "GRID": "#eef2f5",
              "MUTED": "#66727e", "PAPER": "#ffffff"},
    "seite": {"INK": "currentColor", "ACC": "var(--acc)", "ACCBG": "var(--acc-bg)",
              "GRID": "var(--grid)", "MUTED": "var(--muted)", "PAPER": "var(--paper)"},
}

E = []


def add(s):
    E.append(s)


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def pts(p):
    return " ".join(f"{x:g},{y:g}" for x, y in p)


# ---------- Grundformen ----------

def line(*p, w=SW, col="§INK§", dash=None):
    st = f"fill:none;stroke:{col};stroke-width:{w};stroke-linejoin:round;stroke-linecap:round"
    if dash:
        st += f";stroke-dasharray:{dash}"
    add(f'<polyline points="{pts(p)}" style="{st}"/>')


def poly(p, fill="§INK§", stroke="none", w=SW):
    add(f'<polygon points="{pts(p)}" style="fill:{fill};stroke:{stroke};stroke-width:{w};stroke-linejoin:round"/>')


def rect(x, y, w, h, fill="§PAPER§", stroke="§INK§", sw=SW, rx=0, dash=None):
    st = f"fill:{fill};stroke:{stroke};stroke-width:{sw}"
    if dash:
        st += f";stroke-dasharray:{dash}"
    add(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" style="{st}"/>')


def circle(x, y, r, fill="§PAPER§", stroke="§INK§", sw=SW):
    add(f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" style="fill:{fill};stroke:{stroke};stroke-width:{sw}"/>')


def text(x, y, s, size=12, anchor="start", weight=400, col="§INK§", font=None):
    f = f";font-family:{font}" if font else ""
    add(f'<text x="{x:g}" y="{y:g}" text-anchor="{anchor}" '
        f'style="font-size:{size}px;font-weight:{weight};fill:{col}{f}">{esc(s)}</text>')


def dot(x, y):
    add(f'<circle cx="{x:g}" cy="{y:g}" r="3.3" style="fill:§INK§"/>')


def pfeil(x1, y1, x2, y2, w=1.3):
    line((x1, y1), (x2, y2), w=w)
    a = math.atan2(y2 - y1, x2 - x1)
    l, b = 6.5, 0.45
    poly([(x2, y2), (x2 - l * math.cos(a - b), y2 - l * math.sin(a - b)),
          (x2 - l * math.cos(a + b), y2 - l * math.sin(a + b))])


def tw(s, size=11.5):
    return len(s) * size * 0.53


def beschriftung(x, y, name, wert, seite, abstand=12):
    zeilen = [(s, i == 0 and bool(name)) for i, s in enumerate(z for z in (name, wert) if z)]
    if not zeilen:
        return
    if seite in ("right", "left"):
        ax = x + abstand if seite == "right" else x - abstand
        anchor = "start" if seite == "right" else "end"
        y0 = y - (len(zeilen) - 1) * 7 + 4
        for i, (s, fett) in enumerate(zeilen):
            text(ax, y0 + i * 14, s, 11.5, anchor, 700 if fett else 400)
    elif seite == "above":
        y0 = y - abstand - (len(zeilen) - 1) * 14
        for i, (s, fett) in enumerate(zeilen):
            text(x, y0 + i * 14, s, 11.5, "middle", 700 if fett else 400)
    else:
        for i, (s, fett) in enumerate(zeilen):
            text(x, y + abstand + 10 + i * 14, s, 11.5, "middle", 700 if fett else 400)


# ---------- Schaltzeichen ----------

def gnd(x, y):
    line((x - 10, y), (x + 10, y), w=2)
    line((x - 6, y + 4), (x + 6, y + 4), w=1.8)
    line((x - 2.5, y + 8), (x + 2.5, y + 8), w=1.6)


def pwr(x, y, name):
    """Versorgungsanschluss nach oben: Draht endet bei (x, y)."""
    line((x - 9, y), (x + 9, y), w=2.4)
    text(x, y - 7, name, 11.5, "middle", 700)


def flag(x, y, name, seite, art="netz"):
    """Fähnchen mit Spitze bei (x, y). seite: wohin das Fähnchen zeigt (left/right/up/down)."""
    w, h = tw(name) + 14, 18
    if art == "netz":
        st_fill, st_line, col = "§ACCBG§", "§ACC§", "§ACC§"
    else:
        st_fill, st_line, col = "§PAPER§", "§INK§", "§INK§"
    if seite == "right":
        p = [(x, y), (x + 8, y - h / 2), (x + 8 + w, y - h / 2), (x + 8 + w, y + h / 2), (x + 8, y + h / 2)]
        tx, ty = x + 8 + w / 2, y + 4
    elif seite == "left":
        p = [(x, y), (x - 8, y - h / 2), (x - 8 - w, y - h / 2), (x - 8 - w, y + h / 2), (x - 8, y + h / 2)]
        tx, ty = x - 8 - w / 2, y + 4
    elif seite == "down":
        p = [(x, y), (x + w / 2, y + 8), (x + w / 2, y + 8 + h), (x - w / 2, y + 8 + h), (x - w / 2, y + 8)]
        tx, ty = x, y + 8 + h / 2 + 4
    else:
        p = [(x, y), (x + w / 2, y - 8), (x + w / 2, y - 8 - h), (x - w / 2, y - 8 - h), (x - w / 2, y - 8)]
        tx, ty = x, y - 8 - h / 2 + 4
    poly(p, fill=st_fill, stroke=st_line, w=1.4)
    text(tx, ty, name, 11.5, "middle", 700, col)


def res(x, y, name="", wert="", senkrecht=True, seite="right"):
    if senkrecht:
        line((x, y - 20), (x, y - 14))
        line((x, y + 14), (x, y + 20))
        rect(x - 5, y - 14, 10, 28)
    else:
        line((x - 20, y), (x - 14, y))
        line((x + 14, y), (x + 20, y))
        rect(x - 14, y - 5, 28, 10)
    beschriftung(x, y, name, wert, seite, 12 if senkrecht else 10)


def cap(x, y, name="", wert="", seite="right", elko=False):
    line((x, y - 20), (x, y - 3))
    line((x - 10, y - 3), (x + 10, y - 3), w=2.4)
    if elko:
        rect(x - 10, y + 1.5, 20, 4, fill="§INK§", stroke="none")
        line((x, y + 5.5), (x, y + 20))
        text(x + 15 if seite == "left" else x - 15, y - 6, "+", 11, "middle", 700)
    else:
        line((x - 10, y + 3), (x + 10, y + 3), w=2.4)
        line((x, y + 3), (x, y + 20))
    beschriftung(x, y, name, wert, seite, 16)


def diode(x, y, name="", wert="", richtung="down", led=False, seite="right"):
    line((x, y - 20), (x, y - 7))
    line((x, y + 7), (x, y + 20))
    if richtung == "down":
        poly([(x - 8, y - 7), (x + 8, y - 7), (x, y + 7)], fill="§PAPER§", stroke="§INK§")
        line((x - 8, y + 7), (x + 8, y + 7))
    else:
        poly([(x - 8, y + 7), (x + 8, y + 7), (x, y - 7)], fill="§PAPER§", stroke="§INK§")
        line((x - 8, y - 7), (x + 8, y - 7))
    if led:
        pfeil(x + 9, y - 1, x + 17, y - 9, w=1.2)
        pfeil(x + 9, y + 5, x + 17, y - 3, w=1.2)
    beschriftung(x, y, name, wert, seite, 24 if led else 14)


def spule(x, y, name="", wert="", senkrecht=True, seite="right"):
    if senkrecht:
        line((x, y - 20), (x, y - 16))
        line((x, y + 16), (x, y + 20))
        d = f"M{x:g},{y - 16:g}" + " a4,4 0 0 1 0,8" * 4
    else:
        line((x - 20, y), (x - 16, y))
        line((x + 16, y), (x + 20, y))
        d = f"M{x - 16:g},{y:g}" + " a4,4 0 0 1 8,0" * 4
    add(f'<path d="{d}" style="fill:none;stroke:§INK§;stroke-width:{SW}"/>')
    beschriftung(x, y, name, wert, seite, 14)


def sicherung(x, y, name, wert):
    rect(x - 14, y - 5, 28, 10, fill="none")
    line((x - 20, y), (x + 20, y))
    beschriftung(x, y, name, wert, "above", 12)


def batterie(x, y):
    line((x, y - 20), (x, y - 9))
    line((x - 12, y - 9), (x + 12, y - 9))
    line((x - 6, y - 4), (x + 6, y - 4), w=3.4)
    line((x - 12, y + 3), (x + 12, y + 3))
    line((x - 6, y + 8), (x + 6, y + 8), w=3.4)
    line((x, y + 8), (x, y + 20))
    text(x - 18, y - 9, "+", 12, "middle", 700)


def schalter(x, y, name, wert):
    line((x - 20, y), (x - 10, y))
    circle(x - 10, y, 2.4)
    line((x - 8, y - 1), (x + 11, y - 11))
    circle(x + 10, y, 2.4)
    line((x + 12, y), (x + 20, y))
    beschriftung(x, y, name, wert, "above", 16)


def taster(x, y, name="", wert="", seite="left"):
    line((x, y - 20), (x, y - 9))
    line((x, y + 9), (x, y + 20))
    circle(x, y - 9, 2.4)
    circle(x, y + 9, 2.4)
    line((x - 8, y - 13), (x - 8, y + 13), w=2)
    line((x - 8, y), (x - 18, y))
    line((x - 18, y - 6), (x - 18, y + 6))
    beschriftung(x, y, name, wert, seite, 24)


def reed(x, y, name="", wert="", seite="right"):
    line((x, y - 20), (x, y - 9))
    line((x, y + 9), (x, y + 20))
    line((x, y - 9), (x + 7, y + 7))
    add(f'<ellipse cx="{x + 2:g}" cy="{y:g}" rx="9" ry="15" style="fill:none;stroke:§INK§;stroke-width:1.3"/>')
    beschriftung(x, y, name, wert, seite, 16)


def antenne(x, y):
    line((x, y), (x, y - 22))
    line((x - 9, y - 34), (x, y - 22), (x + 9, y - 34))
    line((x, y - 22), (x, y - 34))


def nmos(cx, cy, name="", typ="", seite="right"):
    circle(cx + 2, cy, 18, sw=1.3)
    line((cx - 24, cy), (cx - 8, cy))
    line((cx - 8, cy - 10), (cx - 8, cy + 10))
    for a, b in ((cy - 11, cy - 6), (cy - 2.5, cy + 2.5), (cy + 6, cy + 11)):
        line((cx - 4, a), (cx - 4, b), w=2.2)
    line((cx - 4, cy - 8.5), (cx + 6, cy - 8.5), (cx + 6, cy - 24))
    line((cx - 4, cy + 8.5), (cx + 6, cy + 8.5), (cx + 6, cy + 24))
    line((cx - 4, cy), (cx + 6, cy), (cx + 6, cy + 8.5))
    poly([(cx - 3.5, cy), (cx + 1.5, cy - 3.2), (cx + 1.5, cy + 3.2)])
    beschriftung(cx + 6, cy, name, typ, seite, 20)


def pmos(cx, cy, name="", typ="", seite="right"):
    circle(cx + 2, cy, 18, sw=1.3)
    line((cx - 24, cy), (cx - 8, cy))
    line((cx - 8, cy - 10), (cx - 8, cy + 10))
    for a, b in ((cy - 11, cy - 6), (cy - 2.5, cy + 2.5), (cy + 6, cy + 11)):
        line((cx - 4, a), (cx - 4, b), w=2.2)
    line((cx - 4, cy - 8.5), (cx + 6, cy - 8.5), (cx + 6, cy - 24))
    line((cx - 4, cy + 8.5), (cx + 6, cy + 8.5), (cx + 6, cy + 24))
    line((cx - 4, cy), (cx + 6, cy), (cx + 6, cy - 8.5))
    poly([(cx + 2, cy), (cx - 3, cy - 3.2), (cx - 3, cy + 3.2)])
    beschriftung(cx + 6, cy, name, typ, seite, 20)


def foto(cx, cy, name="", typ="", seite="right"):
    circle(cx, cy, 16, sw=1.3)
    line((cx - 5, cy - 9), (cx - 5, cy + 9), w=2.2)
    line((cx - 5, cy - 4), (cx + 6, cy - 11), (cx + 6, cy - 24))
    line((cx - 5, cy + 4), (cx + 6, cy + 11), (cx + 6, cy + 24))
    a = math.atan2(7, 11)
    poly([(cx + 6, cy + 11), (cx + 6 - 6 * math.cos(a - 0.45), cy + 11 - 6 * math.sin(a - 0.45)),
          (cx + 6 - 6 * math.cos(a + 0.45), cy + 11 - 6 * math.sin(a + 0.45))])
    pfeil(cx - 32, cy - 16, cx - 18, cy - 7, w=1.2)
    pfeil(cx - 32, cy - 5, cx - 18, cy + 4, w=1.2)
    beschriftung(cx + 6, cy, name, typ, seite, 18)


def kasten(x, y, w, h, titel, zeilen=(), titel_y=20):
    rect(x, y, w, h, rx=3)
    text(x + w / 2, y + titel_y, titel, 13, "middle", 700)
    for i, z in enumerate(zeilen):
        text(x + w / 2, y + titel_y + 16 + i * 14, z, 11, "middle", 400, "§MUTED§")


def rahmen(x1, y1, x2, y2, titel):
    rect(x1, y1, x2 - x1, y2 - y1, fill="none", stroke="§MUTED§", sw=1.2, rx=6, dash="7 5")
    text(x1 + 14, y1 + 24, titel, 15, "start", 700)


def notiz(x, y, *zeilen, anchor="start"):
    for i, z in enumerate(zeilen):
        text(x, y + i * 15, z, 11.5, anchor, 400, "§MUTED§")


# ---------- Blöcke ----------

def versorgung():
    rahmen(20, 50, 860, 430, "Versorgung")
    batterie(80, 210)
    text(100, 206, "NP-F-Akku", 11.5, weight=700)
    text(100, 221, "7,2 V (6,0–8,4 V)", 11.5)
    text(100, 236, "auf Akkuplatte", 11.5, col="§MUTED§")
    line((80, 190), (80, 120), (130, 120))
    sicherung(150, 120, "F1", "5 A")
    line((170, 120), (740, 120))
    dot(240, 120)
    line((240, 120), (240, 98))
    pwr(240, 98, "VBAT")
    line((240, 120), (240, 160))
    cap(240, 180, "C1", "470 µF", seite="left", elko=True)
    line((240, 200), (240, 214))
    gnd(240, 214)
    line((80, 230), (80, 250))
    gnd(80, 250)
    # LDO für das Board
    dot(300, 120)
    line((300, 120), (300, 200), (330, 200))
    dot(300, 200)
    line((300, 200), (300, 220))
    cap(300, 240, "", "1 µF")
    line((300, 260), (300, 272))
    gnd(300, 272)
    kasten(330, 175, 100, 50, "U1", ["MCP1703A-4002"])
    line((380, 225), (380, 272))
    gnd(380, 272)
    line((430, 200), (520, 200))
    dot(470, 200)
    line((470, 200), (470, 220))
    cap(470, 240, "", "1 µF")
    line((470, 260), (470, 272))
    gnd(470, 272)
    flag(520, 200, "Board VBAT", "right", "versorgung")
    # Akkuspannung
    text(740, 106, "Akkuspannung", 11.5, "middle", 400, "§MUTED§")
    dot(740, 120)
    line((740, 120), (740, 140))
    res(740, 160, "", "1 MΩ")
    line((740, 180), (740, 220))
    dot(740, 200)
    res(740, 240, "", "330 kΩ")
    line((740, 260), (740, 272))
    gnd(740, 272)
    line((740, 200), (690, 200), (690, 220))
    cap(690, 240, "", "100 nF", seite="left")
    line((690, 260), (690, 272))
    gnd(690, 272)
    line((740, 200), (780, 200))
    flag(780, 200, "GPIO 7", "right")
    # 5-V-Schiene für Modem und Pi
    dot(270, 120)
    line((270, 120), (270, 350), (330, 350))
    kasten(330, 325, 130, 50, "Q4 Highside", ["AO4407A + 2N7000"])
    line((395, 375), (395, 390))
    flag(395, 390, "GPIO 10", "down")
    line((460, 350), (520, 350))
    kasten(520, 325, 170, 50, "U2 Step-down 5 V / 3,2 A", ["Pololu D36V28F5, EN offen"])
    line((605, 375), (605, 392))
    gnd(605, 392)
    line((690, 350), (720, 350))
    flag(720, 350, "5 V Funk", "right", "versorgung")


def lesemodul():
    rahmen(20, 450, 860, 740, "Lesemodul")
    line((60, 515), (60, 540), (100, 540))
    pwr(60, 515, "VBAT")
    kasten(100, 515, 130, 50, "Q1 Highside", ["AO3401A + 2N7000"])
    line((165, 565), (165, 580))
    flag(165, 580, "GPIO 9", "down")
    line((230, 540), (310, 540), (310, 600), (340, 600))
    dot(285, 540)
    line((285, 540), (285, 560))
    cap(285, 580, "", "100 µF", seite="left", elko=True)
    line((285, 600), (285, 612))
    gnd(285, 612)
    kasten(340, 510, 180, 140, "U4 WL-134", ["Lesemodul 134,2 kHz", "5–9 V, UART 9600 Baud"])
    text(346, 604, "VCC", 11)
    text(514, 544, "ANT", 11, "end")
    text(514, 584, "ANT", 11, "end")
    text(514, 624, "TX", 11, "end")
    text(430, 644, "GND", 11, "middle")
    line((430, 650), (430, 664))
    gnd(430, 664)
    line((520, 540), (580, 540))
    line((520, 580), (580, 580))
    spule(580, 560, "L2 Zylinderspule", "ca. 580 µH, Zuleitung verdrillt")
    line((520, 620), (540, 620))
    res(560, 620, "", "1 kΩ", senkrecht=False, seite="above")
    line((580, 620), (650, 620))
    dot(620, 620)
    flag(650, 620, "GPIO 18", "right")
    line((620, 620), (620, 640))
    res(620, 660, "", "1,8 kΩ (nur bei 5-V-TX)")
    line((620, 680), (620, 692))
    gnd(620, 692)
    notiz(40, 722, "5-V-Module (z. B. DONGKER) bekommen zusätzlich einen MCP1703A-5002 hinter Q1. "
                   "Den RX-Eingang des Moduls bei Bedarf an GPIO 40.")


def hubmagnet():
    rahmen(20, 760, 420, 1090, "Hubmagnet")
    pwr(200, 815, "VBAT")
    line((200, 815), (200, 860))
    dot(200, 840)
    line((200, 840), (80, 840), (80, 860))
    cap(80, 880, elko=True)
    line((80, 900), (80, 912))
    gnd(80, 912)
    text(80, 944, "C2 1000 µF", 11.5, "middle", 700)
    spule(200, 880, "L1", "Hubmagnet 6 V", seite="left")
    line((200, 840), (270, 840), (270, 860))
    diode(270, 880, "D1", "SB540", richtung="up")
    line((270, 900), (270, 940), (200, 940))
    line((200, 900), (200, 956))
    dot(200, 940)
    nmos(194, 980, "Q2", "IRLB8721")
    line((200, 1004), (200, 1018))
    gnd(200, 1018)
    line((170, 980), (150, 980))
    res(130, 980, "", "100 Ω", senkrecht=False, seite="above")
    flag(110, 980, "GPIO 8", "left")
    dot(158, 980)
    line((158, 980), (158, 995))
    res(158, 1015, "", "100 kΩ", seite="left")
    line((158, 1035), (158, 1048))
    gnd(158, 1048)


def bedienung():
    rahmen(440, 760, 860, 1090, "Bedienung")
    # Taster
    pwr(520, 815, "3V3")
    line((520, 815), (520, 830))
    taster(520, 850, "S1", "„Scharf“")
    line((520, 870), (520, 920))
    dot(520, 900)
    line((520, 900), (540, 900))
    flag(540, 900, "GPIO 13", "right")
    res(520, 940, "", "100 kΩ", seite="left")
    line((520, 960), (520, 972))
    gnd(520, 972)
    # Türkontakt
    pwr(650, 815, "3V3")
    line((650, 815), (650, 830))
    res(650, 850, "", "1 MΩ")
    line((650, 870), (650, 920))
    dot(650, 900)
    line((650, 900), (670, 900))
    flag(670, 900, "GPIO 12", "right")
    reed(650, 940, "Reedkontakt", "zu = Tür zu")
    line((650, 960), (650, 972))
    gnd(650, 972)
    # Leuchtring
    flag(780, 832, "GPIO 14", "up")
    line((780, 832), (780, 840))
    res(780, 860, "", "1 kΩ")
    line((780, 880), (780, 900))
    diode(780, 920, "", "Ring", led=True)
    line((780, 940), (780, 958))
    gnd(780, 958)
    notiz(460, 1030, "S1: Taster mit Leuchtring, wasserdicht.",
          "Reedkontakt am Türrahmen, Magnet in der Tür.")


ESP_LINKS = [
    (180, "Board VBAT", "VBAT-Eingang (4,0 V)"),
    (220, "3V3", "3,3-V-Ausgang"),
    (260, "GND", "Masse"),
    (300, "GPIO 7", "Akkuspannung (ADC)"),
    (340, "GPIO 9", "Lesemodul ein (Q1)"),
    (380, "GPIO 18", "Lesemodul TX"),
    (420, "GPIO 8", "Hubmagnet (Q2)"),
    (460, "GPIO 4", "IR-LEDs (Q3, ULP)"),
    (500, "GPIO 5", "Empfänger versorgen (ULP)"),
    (540, "GPIO 6", "Lichtschranke hinten (ADC)"),
    (580, "GPIO 1", "Türschranke (ADC)"),
    (620, "GPIO 13", "Taster „Scharf“"),
    (660, "GPIO 12", "Türkontakt"),
    (700, "GPIO 14", "Leuchtring"),
]
ESP_RECHTS = [
    (200, "GPIO 10", "5-V-Schiene ein (Q4)"),
    (240, "GPIO 16", "Pi ein (Q6)"),
    (280, "GPIO 38", "TX zum Pi"),
    (320, "GPIO 39", "RX vom Pi"),
    (360, "GPIO 11", "„Pi ist aus“"),
    (400, "GPIO 15", "Modem PWR"),
    (440, "GPIO 21", "Modem RI (wecken)"),
    (480, "GPIO 17", "Schalter AUTO/FUNK"),
    (520, "GPIO 2", "Funkempfänger D0"),
    (560, "USB-C", "Flashen (IO19/20)"),
    (600, "GPIO 3", "Lichtschranke A (ADC)"),
]


def steuerung():
    rahmen(880, 50, 1400, 770, "Steuerung")
    kasten(1000, 100, 280, 650, "U3 ESP32-S3", ["Soldered NULA DeepSleep", "Modul ESP32-S3-WROOM-1-N8R8"])
    for y, netz, funktion in ESP_LINKS:
        kurz = netz.replace("GPIO ", "IO") if netz.startswith("GPIO") else ""
        if kurz:
            text(1008, y + 4, kurz, 11.5, weight=700)
            text(1042, y + 4, funktion, 11.5)
        else:
            text(1008, y + 4, funktion, 11.5)
        if netz == "3V3":
            line((1000, y), (962, y))
            line((962, y - 9), (962, y + 9), w=2.4)
            text(955, y + 4, "3V3", 11.5, "end", 700)
        elif netz == "GND":
            line((1000, y), (970, y), (970, y + 10))
            gnd(970, y + 10)
        else:
            line((1000, y), (970, y))
            flag(970, y, netz, "left", "netz" if netz.startswith("GPIO") else "versorgung")
    for y, netz, funktion in ESP_RECHTS:
        if netz.startswith("GPIO"):
            text(1272, y + 4, netz.replace("GPIO ", "IO"), 11.5, "end", 700)
            text(1238, y + 4, funktion, 11.5, "end")
        else:
            text(1272, y + 4, funktion, 11.5, "end")
        line((1280, y), (1310, y))
        flag(1310, y, netz, "right", "netz" if netz.startswith("GPIO") else "versorgung")
    notiz(1272, 726, "Echtzeituhr PCF85063A an Bord", "WLAN und BLE bleiben aus", anchor="end")


def highside():
    x0, y0 = 880, 790
    rahmen(x0, y0, 1400, 1090, "Highside-Schalter Q1, Q4, Q6 (Aufbau)")
    text(900, y0 + 50, "IN: VBAT (Q1, Q4) bzw. 5 V Funk (Q6)", 11.5, weight=700)
    yr = y0 + 66
    line((960, yr), (1160, yr), (1160, yr + 16))
    dot(1060, yr)
    res(1060, yr + 20, "R1", "100 kΩ", seite="left")
    dot(1060, yr + 40)
    line((1060, yr + 40), (1130, yr + 40))
    pmos(1154, yr + 40, "Q1, Q6: AO3401A", "Q4: AO4407A")
    line((1160, yr + 64), (1160, yr + 92))
    text(1160, yr + 108, "OUT zum Verbraucher", 11.5, "middle", 700)
    line((1060, yr + 40), (1060, yr + 64))
    nmos(1054, yr + 88, "2N7000", "")
    line((1060, yr + 112), (1060, yr + 122))
    gnd(1060, yr + 122)
    line((1030, yr + 88), (1005, yr + 88))
    res(985, yr + 88, "R2", "1 kΩ", senkrecht=False, seite="above")
    dot(1015, yr + 88)
    line((1015, yr + 88), (1015, yr + 100))
    res(1015, yr + 120, "R3", "100 kΩ", seite="left")
    line((1015, yr + 140), (1015, yr + 150))
    gnd(1015, yr + 150)
    flag(965, yr + 88, "EN (GPIO)", "left")
    notiz(1110, y0 + 258, "EN High: Ausgang ein.", "R1 hält Q aus, R3 hält im Tiefschlaf aus.")


def lichtschranken():
    rahmen(20, 1110, 1400, 1430,
           "Lichtschranken: hinten (löst in AUTO aus), Eingang A (startet die Aufnahme), Tür (sperrt die Tür)")
    # Sender
    line((100, 1176), (100, 1190), (340, 1190))
    pwr(100, 1176, "VBAT")
    for x, rn, dn, dw in ((140, "R4", "D3", "IR hinten"), (240, "R4b", "D4", "IR Tür"),
                          (340, "R4c", "D5", "IR Eingang A")):
        if x < 340:
            dot(x, 1190)
        line((x, 1190), (x, 1205))
        res(x, 1225, rn, "68 Ω")
        line((x, 1245), (x, 1255))
        diode(x, 1275, dn, dw, led=True)
        line((x, 1295), (x, 1312))
    line((140, 1312), (340, 1312))
    dot(190, 1312)
    dot(240, 1312)
    line((190, 1312), (190, 1326))
    nmos(184, 1350, "Q3", "AO3400A")
    line((190, 1374), (190, 1386))
    gnd(190, 1386)
    line((160, 1350), (140, 1350))
    res(120, 1350, "", "100 Ω", senkrecht=False, seite="above")
    flag(100, 1350, "GPIO 4", "left")
    dot(150, 1350)
    line((150, 1350), (150, 1362))
    res(150, 1382, "", "100 kΩ", seite="left")
    line((150, 1402), (150, 1410))
    gnd(150, 1410)
    notiz(300, 1356, "IR-LEDs TSAL6200, 940 nm, gemeinsam gepulst:",
          "ca. 100 µs alle 100 ms, je ca. 70–100 mA.",
          "Sender außen an der einen Seitenwand,",
          "Empfänger gegenüber.")
    # Empfänger
    flag(600, 1190, "GPIO 5", "left")
    line((600, 1190), (1080, 1190), (1080, 1214))
    text(840, 1180, "nur während der Messung High", 11, "middle", 400, "§MUTED§")
    for x, ft, wo, rn, netz in ((720, "FT1", "hinten", "R5", "GPIO 6"),
                                (900, "FT3", "Eingang A", "R5c", "GPIO 3"),
                                (1080, "FT2", "Tür", "R5b", "GPIO 1")):
        if x < 1080:
            dot(x, 1190)
            line((x, 1190), (x, 1214))
        foto(x - 6, 1238, f"{ft} {wo}", "SFH 300 FA")
        line((x, 1262), (x, 1310))
        dot(x, 1290)
        res(x, 1330, rn, "4,7 kΩ")
        line((x, 1350), (x, 1362))
        gnd(x, 1362)
        line((x, 1290), (x - 30, 1290))
        flag(x - 30, 1290, netz, "left")
    notiz(1180, 1220, "Empfänger je in einem ca. 3 cm",
          "langen schwarzen Röhrchen.",
          "Tür belegt: Tür fällt nicht.",
          "A unterbrochen: Aufnahme startet.",
          "Geblendet: hinten löst nie aus,",
          "Tür gilt als belegt.")


def kamera_funk():
    rahmen(1420, 50, 2080, 1110, "Kamera und Mobilfunk")
    flag(1500, 150, "5 V Funk", "left", "versorgung")
    line((1500, 150), (2025, 150))
    dot(1520, 150)
    line((1520, 150), (1520, 170))
    cap(1520, 190, "C5", "1000 µF", elko=True)
    line((1520, 210), (1520, 222))
    gnd(1520, 222)
    # Modem
    kasten(1620, 190, 240, 230, "U5 SIM7600G-H-4G-HAT", ["neben dem Pi, nicht aufgesteckt"], titel_y=24)
    dot(1640, 150)
    line((1640, 150), (1640, 190))
    text(1640, 206, "5 V", 11, "middle")
    text(1626, 264, "RI", 11)
    text(1626, 314, "DTR", 11)
    text(1626, 364, "PWR (Jumper gezogen)", 11)
    text(1854, 244, "LTE", 11, "end")
    text(1740, 384, "Jumper: Flugmodus offen, UART-Auswahl C", 10.5, "middle", 400, "§MUTED§")
    text(1740, 398, "Power-LED ablöten", 10.5, "middle", 400, "§MUTED§")
    text(1740, 414, "GND", 11, "middle")
    text(1820, 414, "USB", 11, "middle")
    line((1740, 420), (1740, 432))
    gnd(1740, 432)
    line((1860, 240), (1910, 240))
    antenne(1910, 240)
    text(1926, 214, "LTE-Antenne", 11.5, "start", 400, "§MUTED§")
    line((1620, 260), (1600, 260))
    res(1580, 260, "", "1 kΩ", senkrecht=False, seite="above")
    line((1560, 260), (1540, 260))
    flag(1540, 260, "GPIO 21", "left")
    line((1620, 310), (1600, 310))
    res(1580, 310, "", "100 kΩ", senkrecht=False, seite="above")
    line((1560, 310), (1540, 310))
    flag(1540, 310, "3V3", "left", "versorgung")
    line((1620, 360), (1595, 360))
    dot(1605, 360)
    line((1605, 360), (1605, 372))
    res(1605, 392, "", "100 kΩ", seite="left")
    line((1605, 412), (1605, 424))
    gnd(1605, 424)
    res(1575, 360, "", "1 kΩ", senkrecht=False, seite="above")
    line((1555, 360), (1540, 360))
    flag(1540, 360, "GPIO 15", "left")
    line((1820, 420), (1820, 580))
    text(1812, 505, "USB-OTG-Kabel", 11, "end", 400, "§MUTED§")
    # Pi-Schalter
    line((2025, 150), (2025, 480))
    kasten(1950, 480, 120, 56, "Q6 Highside", ["AO3401A + 2N7000"])
    line((1950, 508), (1930, 508))
    flag(1930, 508, "GPIO 16", "left")
    line((2025, 536), (2025, 580))
    text(2032, 562, "5 V Pi", 11.5, "start", 700)
    # Pi
    kasten(1680, 580, 380, 240, "U6 Raspberry Pi Zero 2 W")
    text(1820, 618, "USB (Daten)", 11, "middle")
    text(2054, 618, "5 V Pin 2/4", 11, "end")
    text(1688, 654, "Pin 8 TXD", 11)
    text(1688, 694, "Pin 10 RXD", 11)
    text(1688, 734, "Pin 37 GPIO 26: Pi ist aus", 11)
    text(1688, 784, "Pin 33 GPIO 13: IR", 11)
    text(1760, 812, "Pin 6 GND", 11, "middle")
    text(2030, 812, "CSI", 11, "middle")
    for i, z in enumerate(("config.txt:", "enable_uart=1", "dtoverlay=disable-bt",
                           "dtoverlay=gpio-poweroff,gpiopin=26")):
        text(1846, 660 + i * 14, z, 10, "start", 400, "§MUTED§", font=MONO)
    line((1760, 820), (1760, 834))
    gnd(1760, 834)
    for y, netz in ((650, "GPIO 39"), (690, "GPIO 38")):
        line((1680, y), (1640, y))
        res(1620, y, "", "1 kΩ", senkrecht=False, seite="above")
        line((1600, y), (1580, y))
        flag(1580, y, netz, "left")
    line((1680, 730), (1640, 730))
    res(1620, 730, "", "1 kΩ", senkrecht=False, seite="above")
    line((1600, 730), (1560, 730))
    dot(1580, 730)
    flag(1560, 730, "GPIO 11", "left")
    line((1580, 730), (1580, 745))
    res(1580, 765, "", "100 kΩ", seite="left")
    line((1580, 785), (1580, 797))
    gnd(1580, 797)
    # IR-Strahler
    line((1680, 780), (1660, 780))
    res(1640, 780, "", "100 Ω", senkrecht=False, seite="above")
    line((1620, 780), (1600, 780), (1600, 1020), (1690, 1020))
    for x in (1800, 1880):
        pwr(x, 862, "5 V Pi")
        line((x, 862), (x, 870))
        res(x, 890, "", "27 Ω")
        diode(x, 930, led=True)
        diode(x, 970, led=True)
        line((x, 990), (x, 996))
    line((1720, 996), (1880, 996))
    dot(1800, 996)
    notiz(1915, 940, "IR-Strahler", "4 × 940 nm", "nur bei Aufnahmen")
    nmos(1714, 1020, "Q5", "AO3400A")
    line((1720, 1044), (1720, 1056))
    gnd(1720, 1056)
    dot(1650, 1020)
    line((1650, 1020), (1650, 1032))
    res(1650, 1052, "", "100 kΩ", seite="left")
    line((1650, 1072), (1650, 1084))
    gnd(1650, 1084)
    # Kamera
    line((2030, 820), (2030, 1030))
    kasten(1930, 1030, 140, 60, "Kamera", ["Camera Module 3", "NoIR Wide, Zero-Kabel"], titel_y=18)


def funk():
    rahmen(1420, 1130, 2080, 1430, "Funkfernbedienung")
    flag(1480, 1220, "3V3", "left", "versorgung")
    line((1480, 1220), (1520, 1220))
    schalter(1540, 1220, "S2", "AUTO / FUNK")
    line((1560, 1220), (1720, 1220))
    dot(1620, 1220)
    line((1620, 1220), (1620, 1275))
    dot(1620, 1260)
    line((1620, 1260), (1600, 1260))
    flag(1600, 1260, "GPIO 17", "left")
    res(1620, 1295, "", "100 kΩ")
    line((1620, 1315), (1620, 1327))
    gnd(1620, 1327)
    kasten(1720, 1190, 220, 130, "U7 Funkempfänger",
           ["433 MHz, Lerncode (EV1527)", "z. B. QIACHIP RX480E-4", "3,3–5 V, höchstens ca. 5 mA"])
    text(1726, 1224, "VCC", 11)
    text(1934, 1264, "D0", 11, "end")
    text(1830, 1314, "GND", 11, "middle")
    line((1830, 1320), (1830, 1332))
    gnd(1830, 1332)
    line((1860, 1190), (1860, 1180))
    antenne(1860, 1180)
    text(1874, 1160, "Draht ca. 17 cm", 11, "start", 400, "§MUTED§")
    line((1940, 1260), (1980, 1260))
    dot(1960, 1260)
    flag(1980, 1260, "GPIO 2", "right")
    line((1960, 1260), (1960, 1275))
    res(1960, 1295, "", "100 kΩ")
    line((1960, 1315), (1960, 1327))
    gnd(1960, 1327)
    notiz(1440, 1378, "AUTO: Empfänger aus, die Lichtschranke löst aus.",
          "FUNK: Empfänger an, nur der Handsender löst aus (Taste A ca. 1 s halten, z. B. TX118SA-4).")


def zeichnen(modus):
    E.clear()
    f = FARBEN[modus]
    add(f'<defs><pattern id="raster" width="20" height="20" patternUnits="userSpaceOnUse">'
        f'<path d="M20 0H0V20" style="fill:none;stroke:§GRID§;stroke-width:1"/></pattern></defs>')
    if modus == "datei":
        add(f'<rect width="{W}" height="{H}" style="fill:§PAPER§"/>')
    add(f'<rect width="{W}" height="{H}" style="fill:url(#raster)"/>')
    text(20, 34, "ChipRead · Eigenbau-Falle · Schaltplan (Übersicht)", 20, weight=700)
    text(W - 20, 34, "Stand 05.11.2026 · Fähnchen GPIO n = Verbindung zum gleichnamigen Pin von U3 · "
                     "Pinbelegung vorläufig, an das Board-Pinout anpassen", 12, "end", 400, "§MUTED§")
    versorgung()
    lesemodul()
    hubmagnet()
    bedienung()
    steuerung()
    highside()
    lichtschranken()
    kamera_funk()
    funk()
    body = "\n".join(E)
    for k, v in f.items():
        body = body.replace(f"§{k}§", v)
    return body


def svg(modus):
    kopf = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
            f'font-family="{FONT}" role="img" '
            f'aria-label="Schaltplan der Eigenbau-Falle: Akku, Versorgung, ESP32-S3, Lesemodul, Hubmagnet, '
            f'Lichtschranken, Bedienung, Modem, Raspberry Pi mit Kamera und Funkempfänger">')
    return kopf + "\n" + zeichnen(modus) + "\n</svg>\n"


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--seite", help="zusätzlich eine Fassung für eine HTML-Seite schreiben")
    arg = p.parse_args()
    ziel = Path(__file__).with_name("schaltplan.svg")
    ziel.write_text(svg("datei"), encoding="utf-8")
    print(f"geschrieben: {ziel}")
    if arg.seite:
        Path(arg.seite).write_text(svg("seite"), encoding="utf-8")
        print(f"geschrieben: {arg.seite}")
