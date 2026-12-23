"""Anleitung Schritt für Schritt: die Holzteile der Kastenfalle fertigen.

Die Werkstattblätter (holzbearbeitung.py) zeigen jedes Teil als Zeichnung.
Diese Anleitung führt Handgriff für Handgriff vom zugeschnittenen Brett bis
zum geprüften Teil: wie das Teil liegt, wo man steht, in welche Richtung
gefräst wird, welche Einstellung gilt, und nach jedem Schritt Felder für die
Messwerte. Die Reihenfolge folgt den Einstellungen der Oberfräse. Alle Maße
kommen aus Kastenfalle.py (über zuschnitt.py und holzbearbeitung.py), die
Anleitung passt also immer zum Modell.

Ergebnis:  zuschnitt/Holzteile_Schritt_fuer_Schritt.html   (A4 hoch)
           zuschnitt/Holzteile_Schritt_fuer_Schritt.pdf    (mit --pdf, braucht Chrome oder Chromium)

Aufruf:    python3 holz_schritte.py [--pdf]   (nur Python 3, keine Pakete)
"""
import argparse
import html
import math
import os
import re
import shutil
import subprocess

import zuschnitt as zs
import holzbearbeitung as hb
from zuschnitt import z, DUENN, MITTEL, DICK
from holzbearbeitung import (HOLZ, NUT, HILFE, MARKE, GRAU, FRAESER, ANSCHLAGBRETT_RAND, flaeche, langloch,
                             pfeil_linie, mass_h, mass_v, hinweis, text_weiss, nummer, kreuz, bruch_v,
                             zustellungen, zust_text, falz_bahnen, falz_paar)

DATEI = 'Holzteile_Schritt_fuer_Schritt'
R_GP = 75.0               # Radius der Grundplatte in den Bildern (angenommen, Ø 150)
BANK = '#ececec'          # Werkbank
BLAU = '#d6e3f3'          # Füllung für Anschläge, Leisten, Klötze
HILFSBRETT = (400, 120)   # Reste derselben Platte, seitlich als Auflage
ANSCHLAGBRETT_B = 200     # Breite des Anschlagbretts (Rest, eine Kante gerade)
KLOTZ = (60, 40)          # Anschlagklötze
LEISTE_L = 1000           # gerade Leiste
STREIFEN = (600, 60)      # Unterlage je Paar Dachleisten beim Falzen


# --- Bilder ------------------------------------------------------------------------

class Bild(zs.Svg):
    """SVG in eigener Größe (mm) für ein Bild im Fließtext."""
    zaehler = 0

    def __init__(self, b, h):
        super().__init__()
        self.b, self.h = b, h
        Bild.zaehler += 1
        hb.muster(self, 100 + Bild.zaehler)      # eigene Schraffur-id je Bild

    def svg(self):
        return ('<svg xmlns="http://www.w3.org/2000/svg" width="{0:.1f}mm" height="{1:.1f}mm" '
                'viewBox="0 0 {0:.1f} {1:.1f}">\n{2}\n</svg>'.format(self.b, self.h, '\n'.join(self.t)))


def ellipse(cx, cy, rx, ry, n=28):
    return [(cx + rx * math.cos(2 * math.pi * k / n), cy + ry * math.sin(2 * math.pi * k / n))
            for k in range(n + 1)]


def standplatz(svg, x, y, text='Standplatz'):
    """Kopf und Schultern von oben, Blick zum Werkstück (nach oben)."""
    svg.pfad(ellipse(x, y + 1.4, 6.0, 2.3), w=MITTEL, fuellung='#fff')
    svg.kreis(x, y, 2.1, w=MITTEL, fuellung='#fff')
    svg.text(x, y + 7.0, text, groesse=2.0, anker='middle', farbe=GRAU)


def werkbank(svg, x0, x1, y0, y_kante, text=True):
    svg.rechteck(x0, y0, x1 - x0, y_kante - y0, w=0, fuellung=BANK)
    svg.linie(x0, y_kante, x1, y_kante, w=MITTEL, farbe='#999')
    if text:
        svg.text(x1, y_kante + 2.7, 'Werkbankkante', groesse=1.8, anker='end', farbe='#888')


def fraese(svg, cx, cy, m, gestrichelt=False):
    svg.kreis(cx, cy, R_GP * m, w=MITTEL, farbe='#333', strich='1.2 0.6' if gestrichelt else None)
    svg.kreis(cx, cy, max(FRAESER / 2 * m, 0.8), w=DUENN, fuellung='#666', farbe='#333')


def parallelanschlag(svg, cx, cy, kante, m):
    """Parallelanschlag an der Kante bei dir (Papier-y kante, unten), Fräse bei (cx, cy)."""
    lg = 1.15 * R_GP * m
    for dx in (-0.5, 0.5):
        svg.linie(cx + dx * R_GP * m, cy, cx + dx * R_GP * m, kante + 1.3, w=MITTEL, farbe=HILFE)
    svg.rechteck(cx - lg, kante, 2 * lg, 2.6, w=MITTEL, fuellung=BLAU, farbe=HILFE)


def blau(svg, x, y, b, h, strich=None, fuellung=BLAU):
    svg.rechteck(min(x, x + b), min(y, y + h), abs(b), abs(h), w=MITTEL, fuellung=fuellung, farbe=HILFE,
                 strich=strich)


def titel_bild(svg, x, y, text):
    svg.text(x, y, text, groesse=2.3, fett=True)


def bild_beschriften(M):
    """Bild 1: Welche Seite oben liegt und wie die Kanten heißen."""
    m = 1 / 12.0
    b = Bild(176, 86)
    # Boden
    x0, y0 = 14.0, 12.0
    L, B = M.boden_L * m, M.boden_B * m
    titel_bild(b, x0, 6, 'Boden')
    b.rechteck(x0, y0, L, B, w=DICK, fuellung=HOLZ)
    for v in (M.s, M.boden_B - M.s - M.nut_b):
        b.rechteck(x0, y0 + B - (v + M.nut_b) * m, L, M.nut_b * m, w=DUENN, fuellung=NUT)
    b.rechteck(x0 + M.boden_sp0 * m, y0 + M.stop * m, M.bn_b * m, B - 2 * M.stop * m, w=DUENN, fuellung=NUT)
    b.text(x0 - 1.5, y0 + B / 2 + 1, 'V', groesse=2.6, fett=True, anker='end')
    b.text(x0 + L + 1.5, y0 + B / 2 + 0.8, 'hinten', groesse=2.0, farbe=GRAU)
    for y in (y0 - 1.0, y0 + B + 3.2):
        b.text(x0 + L * 0.3, y, 'A', groesse=2.4, fett=True, anker='middle')
    text_weiss(b, x0 + L * 0.3, y0 + B / 2 - 0.6, 'Oberseite', g=2.0, anker='middle')
    text_weiss(b, x0 + L * 0.3, y0 + B / 2 + 2.4, '(schönere Seite)', g=1.8, anker='middle', farbe=GRAU)
    # Stirn- und Heckbrett (Innenseite)
    x1 = 112.0
    Bb, Hb = M.brett_B * m, M.brett_H * m
    titel_bild(b, x1, 6, 'Stirn- und Heckbrett')
    b.rechteck(x1, y0, Bb, Hb, w=DICK, fuellung=HOLZ)
    ox0, ow, oh = M.oeff_x0 * m, M.oeff_b * m, M.oeff_h * m
    b.rechteck(x1 + ox0, y0 + Hb - oh, ow, oh, w=MITTEL, fuellung='#fff', strich='1 0.6')
    b.text(x1 + Bb / 2, y0 + Hb + 3.4, 'U', groesse=2.4, fett=True, anker='middle')
    b.text(x1 - 1.5, y0 + Hb * 0.35, 'A', groesse=2.4, fett=True, anker='end')
    b.text(x1 + Bb + 1.5, y0 + Hb * 0.35, 'A', groesse=2.4, fett=True)
    text_weiss(b, x1 + Bb / 2, y0 + 6, 'I = Innenseite', g=1.9, anker='middle')
    b.text(x1 + Bb + 7, y0 + Hb * 0.62, 'Außenseite =', groesse=1.8, farbe=GRAU)
    b.text(x1 + Bb + 7, y0 + Hb * 0.62 + 2.4, 'schönere Seite', groesse=1.8, farbe=GRAU)
    # Oberholme als Paar, Unterseite oben
    y2 = 69.0
    hl, hb_ = M.holm_L * m, M.holm_B * m
    titel_bild(b, x0, y2 - 6, 'Oberholme (Unterseite oben)')
    for k, t in ((0, 'R'), (1, 'L')):
        b.rechteck(x0, y2 + k * hb_, hl, hb_, w=DICK, fuellung=HOLZ)
        text_weiss(b, x0 + 3, y2 + k * hb_ + hb_ / 2 + 0.8, t, g=2.2)
    b.text(x0 - 1.5, y2 + hb_ + 0.9, 'V', groesse=2.6, fett=True, anker='end')
    b.text(x0 + hl * 0.5, y2 - 1.0, 'A von R', groesse=2.0, anker='middle')
    b.text(x0 + hl * 0.5, y2 + 2 * hb_ + 3.0, 'A von L', groesse=2.0, anker='middle')
    b.text(x0 + hl + 1.5, y2 + hb_ + 0.8, 'Innenkanten aneinander', groesse=1.8, farbe=GRAU)
    # Dachleiste
    x3 = 120.0
    dl, db = M.dl_L * m, M.dl_B * m
    titel_bild(b, x3, y2 - 6, 'Dachleiste (×4)')
    b.rechteck(x3, y2 + 2, dl, db, w=DICK, fuellung=HOLZ)
    b.text(x3 + dl / 2, y2 + 2 + db + 3.0, 'A', groesse=2.4, fett=True, anker='middle')
    b.text(x3 + dl / 2, y2 + 0.8, 'Innenkante', groesse=1.8, anker='middle', farbe=GRAU)
    b.text(x3 + dl + 1.5, y2 + 2 + db / 2 + 0.7, 'unten', groesse=1.8, farbe=GRAU)
    return b.svg()


def bild_s_a(M):
    """Bild 2: s am Parallelanschlag (Schnitt) und a an der Leiste (Draufsicht)."""
    b = Bild(176, 64)
    # links: Schnitt, 1,5:1
    m = 1.5
    xa, ys = 22.0, 22.0
    X = lambda u: xa + u * m             # noqa: E731
    Y = lambda t: ys + t * m             # noqa: E731
    titel_bild(b, 6, 6, 's = Anschlag bis nahe Schneide (Schnitt)')
    um = 44.0
    flaeche(b, [(X(0), Y(0)), (X(M.s), Y(0)), (X(M.s), Y(M.nut_t)), (X(M.s + M.nut_b), Y(M.nut_t)),
                (X(M.s + M.nut_b), Y(0)), (X(um), Y(0)), (X(um), Y(M.span)), (X(0), Y(M.span))])
    bruch_v(b, X(um), Y(0) - 1, Y(M.span) + 1)
    b.rechteck(X(-1), Y(-3), (um - 2) * m, 3 * m, w=MITTEL, fuellung='#eee')
    b.rechteck(X(-5), Y(-5), 5 * m, 17 * m, w=MITTEL, fuellung=BLAU, farbe=HILFE)
    b.rechteck(X(M.s), Y(-9), M.nut_b * m, (9 + M.nut_t) * m, w=MITTEL, fuellung='#bbb')
    hinweis(b, X(-8), Y(-6), X(-3), Y(-3), 'Parallel-\nanschlag', g=1.9, anker='end', farbe=HILFE)
    hinweis(b, X(um - 6), Y(-7), X(um - 9), Y(-1.5), 'Grundplatte', g=1.9)
    hinweis(b, X(M.s - 11), Y(-7), X(M.s + 0.3), Y(-6), 'nahe Schneide', g=1.9, anker='end')
    b.text(X(0) + 1.2, Y(M.span) - 1.2, 'A', groesse=2.4, fett=True)
    mass_h(b, X(0), X(M.s), Y(M.span) + 5, 's = {}'.format(z(M.s)), ya=Y(M.span), yb=Y(M.nut_t), g=2.1)
    # rechts: Draufsicht, unmaßstäblich
    titel_bild(b, 104, 6, 'a = Leiste bis Fräsermitte (Draufsicht)')
    yl, r, cx = 15.0, 17.0, 138.0
    cy = yl + r
    blau(b, 104, yl - 5, 68, 5)
    b.text(170, yl - 1.4, 'Leiste', groesse=1.9, anker='end', farbe=HILFE)
    b.rechteck(106, cy - 2.2, 64, 4.4, w=MITTEL, fuellung=NUT)
    b.text(107, cy + 6.6, 'Probenut', groesse=1.8, farbe=GRAU)
    b.kreis(cx, cy, r, w=MITTEL, farbe='#333')
    b.kreis(cx, cy, 2.2, w=DUENN, fuellung='#666')
    b.rechteck(cx - 2.5, yl, 5, 1.4, w=0, fuellung=MARKE)
    hinweis(b, cx + 9, yl + 8.5, cx + 2.2, yl + 0.8, 'Markierung', g=1.8, farbe=MARKE)
    mass_v(b, 164, yl, cy - 2.2, 'e', g=2.1, rechts=True)
    mass_v(b, 112, yl, cy, 'a', xb=cx, g=2.1)
    b.text(104, cy + r + 6, 'a = e + {} (halber Fräser)'.format(z(FRAESER / 2)), groesse=2.1, fett=True)
    b.text(104, cy + r + 9.5, 'Leiste bis zur nahen Nutkante messen', groesse=1.9, farbe=GRAU)
    return b.svg()


def bild_boden_sw(M):
    """Bild 3: Boden, Seitenwandnut an der Kante bei dir."""
    m = 1 / 8.0
    b = Bild(176, 90)
    x0, yf, yn = 32.0, 14.0, 64.0
    L = M.boden_L * m
    werkbank(b, 8, 168, 6, yn - 40 * m)
    for xr in (x0 - 7.5, x0 + L):
        blau(b, xr, yn - 7.5, 7.5, 7.5, strich='1 0.6', fuellung='#fff')
    b.rechteck(x0, yf, L, yn - yf, w=DICK, fuellung=HOLZ)
    b.rechteck(x0, yn - (M.s + M.nut_b) * m, L, M.nut_b * m, w=DUENN, fuellung=NUT)
    b.rechteck(x0, yf + M.s * m, L, M.nut_b * m, w=DUENN, strich='1 0.6')
    cx, cy = x0 + 0.58 * L, yn - (M.s + M.nut_b / 2) * m
    parallelanschlag(b, cx, cy, yn, m)
    fraese(b, cx, cy, m)
    pfeil_linie(b, x0 + 8, yn + 6.5, x0 + 40, yn + 6.5, farbe=HILFE)
    b.text(x0 + 24, yn + 10, 'Vorschub', groesse=1.9, anker='middle', farbe=HILFE)
    standplatz(b, cx, yn + 13)
    b.text(x0, yf - 1.6, 'V  Vorderkante', groesse=2.1, fett=True)
    b.text(x0 + L, yf - 1.6, 'hinten', groesse=2.0, anker='end')
    text_weiss(b, x0 + 2, yn - 1.2, 'A', g=2.2)
    text_weiss(b, x0 + 2, yf + 2.6, 'A', g=2.2)
    text_weiss(b, x0 + L - 2, yf + 2.6 + M.s * m + 2.5, 'Nut der anderen Kante: danach', g=1.8, anker='end',
               farbe=GRAU)
    hinweis(b, x0 - 11, yn + 6, x0 - 4, yn - 3, 'Rest', g=1.9, anker='end', farbe=HILFE)
    hinweis(b, x0 + L + 12, yn + 6, x0 + L + 4, yn - 3, 'Rest', g=1.9, farbe=HILFE)
    hinweis(b, x0 + 0.25 * L, yf + 20, x0 + 0.25 * L, yn - (M.s + M.nut_b / 2) * m, 'Seitenwandnut',
            g=1.9)
    return b.svg()


def bild_holme_sw(M):
    """Bild 4: Oberholme als Paar, erst L, dann gedreht R."""
    m = 1 / 10.0
    b = Bild(176, 54)
    hl, hw = M.holm_L * m, M.holm_B * m
    for k, (x0, nah, fern, vlinks) in enumerate(((12.0, 'L', 'R', True), (96.0, 'R', 'L', False))):
        yf, yn = 16.0, 16.0 + 2 * hw
        titel_bild(b, x0 - 8, 6, ('a) Nut in L: L zu dir, V links', 'b) Paar drehen: R zu dir, V rechts')[k])
        werkbank(b, x0 - 6, x0 + hl + 4, 9, yn - 40 * m, text=False)
        for j in range(2):
            b.rechteck(x0, yf + j * hw, hl, hw, w=DICK, fuellung=HOLZ)
        b.rechteck(x0, yn - (M.s + M.nut_b) * m, hl, M.nut_b * m, w=DUENN, fuellung=NUT)
        if k == 1:
            b.rechteck(x0, yf + M.s * m, hl, M.nut_b * m, w=DUENN, fuellung=NUT)
        text_weiss(b, x0 + (3 if vlinks else hl - 3), yn - hw / 2 + 0.8, nah, g=2.2,
                   anker='start' if vlinks else 'end')
        text_weiss(b, x0 + (3 if vlinks else hl - 3), yf + hw / 2 + 0.8, fern, g=2.2,
                   anker='start' if vlinks else 'end')
        if vlinks:
            b.text(x0 - 1.5, yf + hw + 0.9, 'V', groesse=2.6, fett=True, anker='end')
        else:
            b.text(x0 + hl + 1.5, yf + hw + 0.9, 'V', groesse=2.6, fett=True)
        cx, cy = x0 + 0.55 * hl, yn - (M.s + M.nut_b / 2) * m
        parallelanschlag(b, cx, cy, yn, m)
        fraese(b, cx, cy, m)
        pfeil_linie(b, x0 + 4, yn + 6, x0 + 30, yn + 6, farbe=HILFE)
        b.text(x0 + 17, yn + 9.3, 'Vorschub', groesse=1.9, anker='middle', farbe=HILFE)
        standplatz(b, cx + 4, yn + 13)
    return b.svg()


def bild_bretter_sw(M):
    """Bild 5: Seitenwandnuten in Stirn- und Heckbrett, Anschlagbrett als Endanschlag."""
    m = 1 / 8.0
    b = Bild(176, 92)
    Bw, Hh = M.brett_B * m, M.brett_H * m
    qa = R_GP                               # a in der Zeichnung
    for k, (xu, vz) in enumerate(((84.0, -1), (94.0, 1))):
        # vz = -1: U rechts, Oberkante links (linke Nut); vz = +1: U links (rechte Nut)
        X = lambda h: xu + vz * h * m      # noqa: E731
        yf, yn = 18.0, 18.0 + Bw
        titel_bild(b, min(X(0), X(M.brett_H)) - (2 if k == 0 else 0), 7,
                   ('a) linke Nut: linke Kante A zu dir', 'b) rechte Nut: Brett um 180° gedreht')[k])
        x_a, x_b = sorted((X(-50), X(M.brett_H + 14)))
        werkbank(b, x_a, x_b, 11, yn - 40 * m, text=(k == 1))
        xs = sorted((X(0), X(M.brett_H)))
        b.rechteck(xs[0], yf, xs[1] - xs[0], Bw, w=DICK, fuellung=HOLZ)
        # Nuten: vorn die, die gefräst wird; hinten die andere (in b schon fertig)
        langloch(b, X(-6), yn - (M.s + M.nut_b / 2) * m, X(M.sw_ende), yn - (M.s + M.nut_b / 2) * m,
                 M.nut_b * m, rund_a=False, fuellung=NUT, w=DUENN)
        langloch(b, X(-6), yf + (M.s + M.nut_b / 2) * m, X(M.sw_ende), yf + (M.s + M.nut_b / 2) * m,
                 M.nut_b * m, rund_a=False, fuellung=NUT if k == 1 else '#fff', w=DUENN)
        # Rest an U
        xr = sorted((X(0), X(-55)))
        blau(b, xr[0], yn - 7.5, xr[1] - xr[0], 7.5, strich='1 0.6', fuellung='#fff')
        # Anschlagbrett: von sw_ende + a bis über die Oberkante, 8 innerhalb von A
        xq = sorted((X(M.sw_ende + qa), X(M.brett_H + 8)))
        blau(b, xq[0], yf + ANSCHLAGBRETT_RAND * m, xq[1] - xq[0], Bw - 2 * ANSCHLAGBRETT_RAND * m,
             fuellung='#eef3fa')
        for f in (0.28, 0.72):
            xz = sorted((X(M.brett_H - 22), X(M.brett_H + 14)))
            blau(b, xz[0], yf + f * Bw - 2.5, xz[1] - xz[0], 5)
        xm = (xq[0] + xq[1]) / 2
        b.text(xm, yf + Bw * 0.5 - 0.6, 'Anschlag-', groesse=1.8, anker='middle', farbe=HILFE)
        b.text(xm, yf + Bw * 0.5 + 1.8, 'brett', groesse=1.8, anker='middle', farbe=HILFE)
        cx, cy = X(M.sw_ende), yn - (M.s + M.nut_b / 2) * m
        parallelanschlag(b, cx, cy, yn, m)
        fraese(b, cx, cy, m)
        kreuz(b, X(M.sw_ende), cy, r=1.2)
        x_p0, x_p1 = (X(200), X(40)) if vz < 0 else (X(40), X(200))
        pfeil_linie(b, x_p0, yn + 6.5, x_p1, yn + 6.5, farbe=HILFE)
        b.text((x_p0 + x_p1) / 2, yn + 10, 'Vorschub', groesse=1.9, anker='middle', farbe=HILFE)
        b.text(X(0) - vz * 1.2, yf - 1.4, 'U', groesse=2.4, fett=True, anker='end' if vz < 0 else 'start')
        b.text(X(M.brett_H) + vz * 1.2, yf - 1.4, 'Oberkante', groesse=1.9,
               anker='start' if vz < 0 else 'end', farbe=GRAU)
        text_weiss(b, X(M.brett_H) + vz * (-1.5), yn - 1.2, 'A', g=2.2, anker='start' if vz < 0 else 'end')
        standplatz(b, X(120), yn + 15)
    return b.svg()


def bild_dachnut(M):
    """Bild 6: Dachnut an der Leiste (Anschlagbrett), Hilfsbretter und Klötze."""
    m = 1 / 7.0
    b = Bild(176, 106)
    xa, yu = 52.0, 84.0
    X = lambda u: xa + u * m             # noqa: E731
    Y = lambda h: yu - h * m             # noqa: E731
    hl, hw = HILFSBRETT
    for u0 in (-hw, M.brett_B):
        blau(b, X(u0), Y(100 + hl), hw * m, hl * m, strich='1.5 0.8', fuellung='#fff')
    b.text(X(-hw / 2), Y(110) - 1.5, 'Hilfs-', groesse=1.8, anker='middle', farbe=HILFE)
    b.text(X(-hw / 2), Y(110) + 0.9, 'brett', groesse=1.8, anker='middle', farbe=HILFE)
    b.rechteck(X(0), Y(M.brett_H), M.brett_B * m, M.brett_H * m, w=DICK, fuellung=HOLZ)
    for u in (M.s + M.nut_b / 2, M.brett_B - M.s - M.nut_b / 2):
        langloch(b, X(u), Y(-4), X(u), Y(M.sw_ende), M.nut_b * m, rund_a=False, fuellung=NUT, w=DUENN)
    langloch(b, X(M.dn_von), Y(M.dn_m), X(M.dn_bis), Y(M.dn_m), M.nut_b * m, fuellung=NUT, w=MITTEL)
    for u in (M.dn_von, M.dn_bis):
        kreuz(b, X(u), Y(M.dn_m), r=1.2)
    # Leiste = Anschlagbrett, Kante bei dn_m + a
    hq = M.dn_m + R_GP
    blau(b, X(ANSCHLAGBRETT_RAND), Y(hq + ANSCHLAGBRETT_B), (M.brett_B - 2 * ANSCHLAGBRETT_RAND) * m,
         ANSCHLAGBRETT_B * m, fuellung='#eef3fa')
    b.text(X(M.brett_B / 2), Y(hq + 60), 'Anschlagbrett als Leiste', groesse=1.9, anker='middle', farbe=HILFE)
    b.text(X(M.brett_B / 2), Y(hq + 60) + 2.6, 'Kante bei {} + a über U'.format(z(M.dn_m)), groesse=1.9,
           anker='middle', farbe=HILFE)
    for u in (M.brett_B * 0.25, M.brett_B * 0.75):
        blau(b, X(u - 20), Y(M.brett_H + 40), 40 * m, 80 * m)
    # Klötze auf den Hilfsbrettern
    kl, kb = KLOTZ
    blau(b, X(M.dn_von - R_GP - kb), Y(M.dn_m + kl / 2), kb * m, kl * m)
    blau(b, X(M.dn_bis + R_GP), Y(M.dn_m + kl / 2), kb * m, kl * m)
    hinweis(b, X(-hw) - 3, Y(M.dn_m + 70), X(M.dn_von - R_GP - kb / 2), Y(M.dn_m + kl / 2) + 0.3,
            'Klotz auf dem\nHilfsbrett', g=1.8, anker='end', farbe=HILFE)
    fraese(b, X(M.dn_von), Y(M.dn_m), m)
    pfeil_linie(b, X(140), Y(200), X(280), Y(200), farbe=HILFE)
    b.text(X(210), Y(200) + 3.4, 'Vorschub', groesse=1.9, anker='middle', farbe=HILFE)
    b.text(X(M.brett_B / 2), Y(0) + 3.6, 'U  Unterkante (zu dir)', groesse=2.0, anker='middle', fett=True)
    b.text(X(0) + 1, Y(30), 'A', groesse=2.2, fett=True)
    b.text(X(M.brett_B) - 1, Y(30), 'A', groesse=2.2, fett=True, anker='end')
    hinweis(b, X(M.brett_B + hw) + 4, Y(M.dn_m) + 9, X(M.dn_bis) + 0.6, Y(M.dn_m) + 0.4,
            'Endmarke {} ab A\n(Fräsermitte)'.format(z(M.dn_bis)), g=1.8, farbe=MARKE)
    hinweis(b, X(M.brett_B + hw) + 4, Y(M.sw_ende) + 14, X(M.brett_B - M.s - 3), Y(M.sw_ende - 40),
            'Seitenwandnut (fertig)', g=1.8, farbe=GRAU)
    standplatz(b, X(M.brett_B / 2), Y(0) + 12)
    return b.svg()


def bild_boden_spule(M):
    """Bild 7: Spulennut im Boden an der Leiste, Klötze, Gänge im Schnitt."""
    m = 1 / 8.0
    b = Bild(176, 108)
    x0, yn = 22.0, 74.0
    X = lambda u: x0 + u * m             # noqa: E731
    Y = lambda v: yn - v * m             # noqa: E731
    L, B = M.boden_L, M.boden_B
    hl, hw = HILFSBRETT
    for v0 in (-hw, B):
        blau(b, X(M.boden_spm - hl / 2), Y(v0 + hw), hl * m, hw * m, strich='1.5 0.8', fuellung='#fff')
    b.text(X(M.boden_spm + hl / 2) - 1, Y(-hw / 2) + 0.7, 'Hilfsbrett', groesse=1.8, anker='end', farbe=HILFE)
    b.text(X(M.boden_spm + hl / 2) - 1, Y(B + hw / 2) + 0.7, 'Hilfsbrett', groesse=1.8, anker='end', farbe=HILFE)
    b.rechteck(X(0), Y(B), L * m, B * m, w=DICK, fuellung=HOLZ)
    for v in (M.s, B - M.s - M.nut_b):
        b.rechteck(X(0), Y(v + M.nut_b), L * m, M.nut_b * m, w=DUENN, fuellung=NUT)
    for w_ in (MITTEL, 0):
        for g in M.boden_gang:
            langloch(b, X(g), Y(M.stop), X(g), Y(B - M.stop), FRAESER * m, fuellung=NUT, w=w_)
    # Leiste links der Nut (zu V hin), Kante bei Gang − a
    xl = M.boden_gang[0] - R_GP
    blau(b, X(xl - 40), Y(B + hw + 15), 40 * m, (B + 2 * hw + 30) * m)
    hinweis(b, X(xl - 140), Y(B + hw + 8), X(xl - 20), Y(B + hw + 8), 'Leiste, Kante bei\n{} − a ab V'.format(
        z(M.boden_gang[0])), g=1.8, anker='end', farbe=HILFE)
    # Klötze mittig über allen Gängen
    kl, kb = KLOTZ
    g0, g1 = M.boden_gang[0] - 10, M.boden_gang[-1] + 10
    for v_face, vz in ((M.stop - R_GP, -1), (B - M.stop + R_GP, 1)):
        v_a, v_b = sorted((v_face, v_face + vz * kb))
        blau(b, X(g0), Y(v_b), (g1 - g0) * m, (v_b - v_a) * m)
    hinweis(b, X(g1 + 60), Y(-hw - 10), X(g1), Y(M.stop - R_GP - kb / 2), 'Klotz', g=1.8, farbe=HILFE)
    fraese(b, X(M.boden_gang[0]), Y(M.stop), m)
    pfeil_linie(b, X(M.boden_sp1 + 85), Y(90), X(M.boden_sp1 + 85), Y(300), farbe=HILFE)
    b.text(X(M.boden_sp1 + 85) + 3.2, Y(195), 'Vorschub', groesse=1.9, drehung=-90, anker='middle', farbe=HILFE)
    b.text(X(0), Y(B) - 1.6, 'V  Vorderkante', groesse=2.1, fett=True)
    b.text(X(L) + 1.5, Y(B / 2) + 0.8, 'hinten', groesse=2.0)
    text_weiss(b, X(8), Y(0) - 1.2, 'A (zu dir)', g=2.0)
    text_weiss(b, X(8), Y(B) + 2.6, 'A', g=2.0)
    standplatz(b, X(M.boden_spm), Y(-hw) + 9)
    # Detail: Gänge im Schnitt, 1,4:1
    md = 1.4
    xd, yd = 138.0, 40.0
    XD = lambda u: xd + (u - M.boden_sp0 + 4) * md     # noqa: E731
    titel_bild(b, 132, 14, 'Gänge (Schnitt 1,4:1)')
    u0, u1 = M.boden_sp0 - 4, M.boden_sp1 + 4
    flaeche(b, [(XD(u0), yd), (XD(M.boden_sp0), yd), (XD(M.boden_sp0), yd + M.bn_t * md),
                (XD(M.boden_sp1), yd + M.bn_t * md), (XD(M.boden_sp1), yd), (XD(u1), yd),
                (XD(u1), yd + M.span * md), (XD(u0), yd + M.span * md)])
    for k, g in enumerate(M.boden_gang):
        b.rechteck(XD(g - FRAESER / 2), yd, FRAESER * md, M.bn_t * md, w=MITTEL, farbe=MARKE, strich='1 0.6')
        nummer(b, XD(g), yd + M.bn_t * md / 2, k + 1, farbe=MARKE)
        b.linie(XD(g), yd - 0.8, XD(g), yd - 3, w=DUENN, farbe=MARKE)
        b.text(XD(g), yd - 3.8, z(g), groesse=1.8, anker='middle', farbe=MARKE)
    b.text(XD(M.boden_spm), yd - 7.5, 'Fräsermitte ab V', groesse=1.8, anker='middle', farbe=MARKE)
    for u in (M.boden_sp0, M.boden_sp1):
        b.linie(XD(u), yd + M.span * md + 0.8, XD(u), yd + M.span * md + 3, w=DUENN)
        b.text(XD(u), yd + M.span * md + 5.6, z(u), groesse=1.8, anker='middle')
    b.text(XD(M.boden_spm), yd + M.span * md + 9.2, 'Nutkanten ab V', groesse=1.8, anker='middle')
    return b.svg()


def bild_holme_spule(M):
    """Bild 8: Spulennut quer über beide Oberholme."""
    m = 1 / 6.0
    b = Bild(176, 100)
    x0, yn = 24.0, 58.0
    X = lambda u: x0 + u * m             # noqa: E731
    Y = lambda v: yn - v * m             # noqa: E731   v ab A von L
    L, B2 = M.holm_L, M.paar_B
    hl, hw = HILFSBRETT
    for v0 in (-hw, B2):
        blau(b, X(M.holm_spm - hl / 2), Y(v0 + hw), hl * m, hw * m, strich='1.5 0.8', fuellung='#fff')
    b.text(X(M.holm_spm + hl / 2) - 1, Y(-hw / 2) + 0.7, 'Hilfsbrett', groesse=1.8, anker='end', farbe=HILFE)
    b.text(X(M.holm_spm + hl / 2) - 1, Y(B2 + hw / 2) + 0.7, 'Hilfsbrett', groesse=1.8, anker='end',
           farbe=HILFE)
    for v0 in (0, M.holm_B):
        b.rechteck(X(0), Y(v0 + M.holm_B), L * m, M.holm_B * m, w=DICK, fuellung=HOLZ)
    for v in (M.s, B2 - M.s - M.nut_b):
        b.rechteck(X(0), Y(v + M.nut_b), L * m, M.nut_b * m, w=DUENN, fuellung=NUT)
    for w_ in (MITTEL, 0):
        for g in M.holm_gang:
            langloch(b, X(g), Y(M.stop), X(g), Y(M.paar_stop), FRAESER * m, fuellung=NUT, w=w_)
    text_weiss(b, X(12), Y(M.holm_B / 2) + 0.8, 'L', g=2.2)
    text_weiss(b, X(12), Y(M.holm_B * 1.5) + 0.8, 'R', g=2.2)
    b.text(X(0) - 1.5, Y(M.holm_B) + 0.9, 'V', groesse=2.6, fett=True, anker='end')
    b.text(X(L) + 1.5, Y(M.holm_B) + 0.8, 'hinten', groesse=2.0)
    xl = M.holm_gang[0] - R_GP
    blau(b, X(xl - 40), Y(B2 + hw + 15), 40 * m, (B2 + 2 * hw + 30) * m)
    hinweis(b, X(xl - 140), Y(B2 + hw + 8), X(xl - 20), Y(B2 + hw + 8), 'Leiste, Kante bei\n{} − a ab V'.format(
        z(M.holm_gang[0])), g=1.8, anker='end', farbe=HILFE)
    kl, kb = KLOTZ
    g0, g1 = M.holm_gang[0] - 10, M.holm_gang[-1] + 10
    for v_face, vz in ((M.stop - R_GP, -1), (M.paar_stop + R_GP, 1)):
        v_a, v_b = sorted((v_face, v_face + vz * kb))
        blau(b, X(g0), Y(v_b), (g1 - g0) * m, (v_b - v_a) * m)
    hinweis(b, X(g1 + 50), Y(-hw - 12), X(g1), Y(M.stop - R_GP - kb / 2), 'Klotz', g=1.8, farbe=HILFE)
    fraese(b, X(M.holm_gang[0]), Y(M.stop), m)
    pfeil_linie(b, X(M.holm_sp1 + 95), Y(-60), X(M.holm_sp1 + 95), Y(B2 + 60), farbe=HILFE)
    b.text(X(M.holm_sp1 + 95) + 3.2, Y(B2 / 2), 'Vorschub', groesse=1.9, drehung=-90, anker='middle',
           farbe=HILFE)
    for v, t in ((0, 'A von L'), (B2, 'A von R')):
        b.text(X(L * 0.3), Y(v) + (3.0 if v == 0 else -1.0), t, groesse=1.9, anker='middle')
    hinweis(b, X(L) + 8, Y(M.holm_B) + 14, X(L * 0.97), Y(M.holm_B), 'Innenkanten\naneinander', g=1.8)
    standplatz(b, X(M.holm_spm), Y(-hw) + 9)
    return b.svg()


def bild_falz(M):
    """Bild 9: Falz am Paar im Schnitt, mit den Abständen s."""
    m = 1.4
    b = Bild(176, 62)
    x0 = (176 - 2 * M.dl_B * m) / 2
    ys = 25.0
    U, Z = falz_paar(b, M, x0, ys, m, anschlag_text=False)
    for x, t, a in ((U(0) - 5.5, 'Anschlag 1–{}'.format(len(falz_bahnen(M))), 'end'),
                    (U(2 * M.dl_B) + 5.5, 'Anschlag {}–{}'.format(len(falz_bahnen(M)) + 1, 2 * len(falz_bahnen(M))),
                     'start')):
        b.text(x, Z(-M.span / 2) + 0.7, t, groesse=1.9, anker=a, farbe=HILFE)
    for k, sb in enumerate(falz_bahnen(M)):
        y = ys - 4.5 - k * 5.5
        mass_h(b, U(0), U(sb), y, 's = {}'.format(z(sb)), ya=Z(0) - 4, yb=Z(0), g=2.0)
    b.text(U(0) + 1, Z(-M.span) + 3.3, 'A', groesse=2.2, fett=True)
    b.text(U(2 * M.dl_B) - 1, Z(-M.span) + 3.3, 'A', groesse=2.2, fett=True, anker='end')
    text_weiss(b, U(M.dl_B * 0.4), Z(-M.span * 0.6), 'Leiste 1 (zu dir)', g=1.9, anker='middle')
    text_weiss(b, U(2 * M.dl_B - M.dl_B * 0.4), Z(-M.span * 0.6), 'Leiste 2', g=1.9, anker='middle')
    hinweis(b, U(M.dl_B) + 22, Z(-M.span) + 7, U(M.dl_B), Z(-M.span) + 0.2, 'Innenkanten aneinander', g=1.8)
    b.text(U(0), Z(-M.span) + 7, 'Streifen darunter nicht gezeichnet', groesse=1.7, farbe=GRAU)
    return b.svg()


def bild_streifen(M):
    """Bild 10: Paar Dachleisten auf dem Streifen, Draufsicht."""
    m = 1 / 6.0
    b = Bild(176, 56)
    sl, sb = STREIFEN
    kl = (sl - M.dl_L) / 2 - 20                  # An- und Auslaufklotz, Rest für die Zwingen
    x0 = 88 - sl * m / 2
    yn = 30.0
    B2 = 2 * M.dl_B
    X = lambda u: x0 + u * m             # noqa: E731   u ab Anfang Streifen
    Y = lambda v: yn - v * m             # noqa: E731   v ab A von Leiste 1
    werkbank(b, 6, 170, 6, yn + 14, text=False)
    b.rechteck(X(0), Y((B2 + sb) / 2), sl * m, sb * m, w=MITTEL, fuellung='#fff', strich='1.2 0.6')
    for xz in (X(0), X(sl - 15)):
        blau(b, xz, Y((B2 + sb) / 2) - 2, 15 * m, sb * m + 4)
    u_a = (sl - M.dl_L) / 2
    for u0, ul in ((u_a - kl, kl), (u_a + M.dl_L, kl)):
        blau(b, X(u0), Y(B2), ul * m, B2 * m, fuellung='#eef3fa')
    for v0 in (0, M.dl_B):
        b.rechteck(X(u_a), Y(v0 + M.dl_B), M.dl_L * m, M.dl_B * m, w=DICK, fuellung=HOLZ)
    s0 = falz_bahnen(M)[0]
    b.rechteck(X(u_a), Y(s0 + FRAESER), M.dl_L * m, FRAESER * m, w=DUENN, fuellung=NUT)
    text_weiss(b, X(u_a) + 2, Y(M.dl_B / 2) + 0.8, 'Leiste 1', g=1.9)
    text_weiss(b, X(u_a) + 2, Y(M.dl_B * 1.5) + 0.8, 'Leiste 2', g=1.9)
    b.text(X(u_a - kl / 2), Y(B2) - 1.4, 'Anlauf', groesse=1.8, anker='middle', farbe=HILFE)
    b.text(X(u_a + M.dl_L + kl / 2), Y(B2) - 1.4, 'Auslauf', groesse=1.8, anker='middle', farbe=HILFE)
    cx, cy = X(u_a + M.dl_L * 0.55), Y(s0 + FRAESER / 2)
    parallelanschlag(b, cx, cy, yn, m)
    fraese(b, cx, cy, m)
    pfeil_linie(b, X(u_a + 5), yn + 6, X(u_a + 110), yn + 6, farbe=HILFE)
    b.text(X(u_a + 57), yn + 9.4, 'Vorschub', groesse=1.9, anker='middle', farbe=HILFE)
    hinweis(b, X(sl) + 3, Y(B2 + 6), X(sl - 8), Y((B2 + sb) / 2), 'Zwinge', g=1.8, farbe=HILFE)
    b.text(X(0), 4.5, 'Streifen {} × {} (Unterlage), Teppichklebeband'.format(
        z(sl), z(sb)), groesse=1.8, farbe=GRAU)
    standplatz(b, cx, yn + 13.5)
    return b.svg()


def bild_oeffnung(M):
    """Bild 11: Türöffnung aussägen."""
    m = 1 / 4.0
    b = Bild(176, 92)
    xa, yu = 38.0, 80.0
    X = lambda u: xa + u * m             # noqa: E731
    Y = lambda h: yu - h * m             # noqa: E731
    ho = 275.0
    b.pfad([(X(0), Y(0)), (X(M.oeff_x0), Y(0)), (X(M.oeff_x0), Y(M.oeff_h)), (X(M.oeff_x1), Y(M.oeff_h)),
            (X(M.oeff_x1), Y(0)), (X(M.brett_B), Y(0)), (X(M.brett_B), Y(ho)), (X(0), Y(ho)), (X(0), Y(0))],
           w=0.01, farbe='none', fuellung=HOLZ)
    b.rechteck(X(M.oeff_x0), Y(M.oeff_h), M.oeff_b * m, M.oeff_h * m, w=MITTEL, fuellung='#f7f7f7',
               strich='1.2 0.6')
    b.pfad([(X(0), Y(ho)), (X(0), Y(0)), (X(M.brett_B), Y(0)), (X(M.brett_B), Y(ho))], w=DICK)
    hb.bruch_h(b, Y(ho), X(0) - 1, X(M.brett_B) + 1)
    for u in (M.s + M.nut_b / 2, M.brett_B - M.s - M.nut_b / 2):
        langloch(b, X(u), Y(-4), X(u), Y(M.sw_ende), M.nut_b * m, rund_a=False, fuellung=NUT, w=DUENN)
    r = 5.0
    for u in (M.oeff_x0 + r, M.oeff_x1 - r):
        b.kreis(X(u), Y(M.oeff_h - r), r * m, w=MITTEL, fuellung='#fff')
    # Sägeweg (in der Zeichnung 1,2 mm in den Abfall gerückt)
    d = 1.2
    wx0, wx1, wy = X(M.oeff_x0) + d, X(M.oeff_x1) - d, Y(M.oeff_h) + d
    for (xa_, ya_), (xb_, yb_), n_, (xn, yn_) in (
            ((wx0, Y(0) - 1), (wx0, wy + 3), 1, (wx0 + 4, Y(M.oeff_h * 0.45))),
            ((wx0 + 3, wy), (wx1 - 3, wy), 2, (X(M.brett_B / 2), wy + 4.5)),
            ((wx1, wy + 3), (wx1, Y(0) - 1), 3, (wx1 - 4, Y(M.oeff_h * 0.45)))):
        b.linie(xa_, ya_, xb_, yb_, w=MITTEL, farbe=MARKE, strich='1.5 0.7')
        b.pfeil(xb_, yb_, xb_ - xa_, yb_ - ya_)
        nummer(b, xn, yn_, n_, farbe=MARKE)
    mass_h(b, X(0), X(M.oeff_x0), Y(0) + 6, z(M.oeff_x0), ya=Y(0), yb=Y(0), g=2.0)
    mass_h(b, X(M.oeff_x0), X(M.oeff_x1), Y(0) + 6, z(M.oeff_b), ya=Y(0), yb=Y(0), g=2.0)
    mass_h(b, X(M.oeff_x1), X(M.brett_B), Y(0) + 6, z(M.brett_B - M.oeff_x1), ya=Y(0), yb=Y(0), g=2.0)
    mass_v(b, X(M.brett_B) + 8, Y(0), Y(M.oeff_h), z(M.oeff_h), xa=X(M.oeff_x1) + 1, xb=X(M.oeff_x1) + 1,
           g=2.0, rechts=True)
    hinweis(b, 140, 16, X(M.oeff_x1 - r) + 0.8, Y(M.oeff_h - r) - 0.8,
            'Loch Ø 10, Mitte {} | {}\n(5 innerhalb beider Linien)'.format(z(M.oeff_x1 - r), z(M.oeff_h - r)),
            g=1.8)
    b.text(X(M.brett_B / 2), Y(0) - 1.6, 'U', groesse=2.2, fett=True, anker='middle')
    b.text(X(0) - 1.5, Y(150), 'A', groesse=2.2, fett=True, anker='end')
    b.text(X(M.brett_B) + 1.5, Y(150), 'A', groesse=2.2, fett=True)
    b.text(X(0), Y(ho) - 2, 'Innenseite oben, Kreppband auf der Außenseite (unten)', groesse=1.9, farbe=GRAU)
    return b.svg()


# --- Text ---------------------------------------------------------------------------

def md(t):
    """Kleines Markup: **fett**, sonst Text (HTML-sicher)."""
    t = html.escape(t, quote=False)
    return re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', t)


def abschnitt(titel, text=None):
    return ('abschnitt', titel, text)


def schritt(titel, *bloecke):
    return ('schritt', titel, list(bloecke))


def ol(*e):
    return ('ol', list(e))


def ul(*e):
    return ('ul', list(e))


def bild(svg, text):
    return ('bild', svg, text)


def pruef(*zeilen):
    """Prüffelder: (Merkmal, Soll, Toleranz)."""
    return ('pruef', list(zeilen))


def achtung(t):
    return ('achtung', t)


def tipp(t):
    return ('tipp', t)


def tabelle(kopf, zeilen):
    return ('tabelle', kopf, zeilen)


def inhalt(M):
    """Die ganze Anleitung als Liste aus Abschnitten und Schritten."""
    leim_a = M.s + M.nut_b + 5      # Leim auf der Unterkante des Stirnbretts: 5 neben der Seitenwandnut
    leim_b = M.oeff_x0 - 5          # ... bis 5 vor der Türöffnung
    s_txt = z(M.s)
    zt = zust_text(M.nut_t)
    zs_ = zust_text(M.bn_t)
    zf = zust_text(M.falz_h)
    bahnen = falz_bahnen(M)
    n_b = len(bahnen)
    gaenge_b = ' / '.join(z(g) for g in M.boden_gang)
    gaenge_h = ' / '.join(z(g) for g in M.holm_gang)
    diag = lambda a, b: z(round(math.hypot(a, b)))           # noqa: E731
    hl, hw = HILFSBRETT
    kl, kb = KLOTZ
    sl, sb = STREIFEN
    lo_b = M.boden_loecher
    st_x = sorted({h[0] for h in M.steck})
    st_y = sorted({h[1] for h in M.steck})
    st_d, st_t = M.steck[0][2], M.steck[0][3]
    nut_ende = M.sw_ende + FRAESER / 2

    e = []
    e.append(abschnitt('A  Vorbereiten'))
    e.append(schritt(
        'Material, Werkzeug und Schutz bereitlegen',
        tabelle(['Teil', 'Stück', 'Maß (mm)', 'Aus'], [
            ['Boden', '1', '{} × {}'.format(z(M.boden_L), z(M.boden_B)), 'Zuschnitt'],
            ['Stirnbrett, Heckbrett', 'je 1', '{} × {}'.format(z(M.brett_B), z(M.brett_H)), 'Zuschnitt'],
            ['Oberholm', '2', '{} × {}'.format(z(M.holm_L), z(M.holm_B)), 'Zuschnitt'],
            ['Dachleiste', '4', '{} × {}'.format(z(M.dl_L), z(M.dl_B)), 'Zuschnitt'],
            ['Wickelbrett (Hilfsteil)', '1', '{} × {}'.format(z(M.wb_b), z(M.wb_h)), 'Rest'],
            ['Hilfsbretter (seitliche Auflage)', '2', 'ca. {} × {}'.format(*HILFSBRETT), 'Rest'],
            ['Anschlagbrett, eine Kante gerade', '1', '{} × ca. {}'.format(
                z(M.brett_B - 2 * ANSCHLAGBRETT_RAND), ANSCHLAGBRETT_B), 'Rest'],
            ['Anschlagklötze', '2', 'ca. {} × {}'.format(*KLOTZ), 'Rest'],
            ['Streifen (Unterlage für den Falz)', '2', 'ca. {} × {}'.format(*STREIFEN), 'Rest'],
            ['An- und Auslaufklötze für den Falz', '4', '{} × ca. 60'.format(z(2 * M.dl_B)), 'Rest'],
            ['Probestücke', '3', 'ca. 300 × 150', 'Rest'],
        ]),
        'Alle Reste aus derselben Multiplexplatte ({} mm), damit sie gleich dick sind wie die Teile.'.format(
            z(M.span)),
        ul('**Oberfräse** mit Parallelanschlag und Tiefenanschlag (am besten mit Revolveranschlag), '
           '**Nutfräser Ø {}** (Hartmetall), Schneide mindestens {} lang.'.format(
               z(FRAESER), z(math.ceil(M.bn_t + 0.5))),
           '**Gerade Leiste** ca. 1 m (Alu-Profil oder Plattenkante), 6 Zwingen, Teppichklebeband.',
           '**Stichsäge** mit Laminatblatt (Abwärtszahnung), Bohrmaschine, Bohrer Ø {} und Ø 10, '
           'Kegelsenker, Rest zum Unterlegen.'.format(z(M.loch_d)),
           '**Messen:** Messschieber mit Tiefenmaß, Stahllineal 1 m, Anschlagwinkel, Bleistift, Kreppband.',
           '**Kanten und Lack:** Schleifklotz Körnung 120 und 240, wasserverdünnbarer Klarlack, schmaler Pinsel.',
           'Ein Stück **Polycarbonat {}** (Rest), sobald es da ist.'.format(z(M.pc))),
        achtung('Schutzbrille, Gehörschutz, FFP2-Maske und Absaugung: Holzstaub ist schädlich. '
                'Werkstücke immer festlegen. Fräser, Anschläge und Leisten nur bei gezogenem Netzstecker '
                'einrichten.')))
    e.append(schritt(
        'Plattendicke messen',
        'Mit dem Messschieber an vier Stellen jeder Platte messen, mindestens 20 mm vom Rand (die Kanten '
        'können aufgequollen sein).',
        'Weicht eine Platte mehr als 0,5 mm von {} ab: **hier aufhören.** Erst `span_d` in '
        'Kastenfalle.py ändern, dann pruefen.py, zuschnitt.py, holzbearbeitung.py und holz_schritte.py laufen '
        'lassen. Stirn- und Heckbrett stehen auf dem Boden, viele Höhen hängen an der Dicke.'.format(
            z(M.span)),
        pruef(('Birke-Multiplex, Dicke (kleinster und größter Wert)', z(M.span), '±0,5'),
              ('Polycarbonat, Dicke', z(M.pc), '±0,3'))))
    e.append(schritt(
        'Zuschnitt prüfen',
        'Länge und Breite jedes Teils messen, bei den großen Teilen auch beide Diagonalen: Sind sie gleich, '
        'ist das Teil rechtwinklig. Die zwei Oberholme müssen gleich lang sein, denn sie bestimmen den Abstand '
        'zwischen Stirn- und Heckbrett. Die vier Dachleisten ebenso.',
        pruef(('Boden, Länge × Breite', '{} × {}'.format(z(M.boden_L), z(M.boden_B)), '±0,5'),
              ('Boden, Diagonalen gleich', diag(M.boden_L, M.boden_B), '±1'),
              ('Stirnbrett, Breite × Höhe, Diagonalen', '{} × {}, {}'.format(
                  z(M.brett_B), z(M.brett_H), diag(M.brett_B, M.brett_H)), '±0,5, ±1'),
              ('Heckbrett, Breite × Höhe, Diagonalen', '{} × {}, {}'.format(
                  z(M.brett_B), z(M.brett_H), diag(M.brett_B, M.brett_H)), '±0,5, ±1'),
              ('Oberholme, Länge (L | R, gleich)', z(M.holm_L), '±0,3'),
              ('Oberholme, Breite', z(M.holm_B), '±0,5'),
              ('Dachleisten, Länge × Breite (alle 4 gleich)', '{} × {}'.format(z(M.dl_L), z(M.dl_B)), '±0,5'),
              ('Wickelbrett, Breite × Höhe', '{} × {}'.format(z(M.wb_b), z(M.wb_h)), '−0,5 / 0'))))
    e.append(schritt(
        'Seiten wählen und beschriften',
        'Jetzt festlegen, welche Seite wohin kommt, und es auf **Kreppband** schreiben (Bleistift auf der '
        'Holz verschmiert beim Schleifen). Das Band bleibt bis zum Lack drauf.',
        ul('**Boden:** schönere Seite nach oben („oben“), darauf läuft die Katze. **V** an eine Querkante, '
           '**A** an beide Längskanten. Mehr braucht es nicht, der Boden ist links und rechts gleich.',
           '**Stirn- und Heckbrett:** schönere Seite nach außen. Auf die andere Seite **I** (innen) und '
           '„Stirn“ bzw. „Heck“, **U** an eine kurze Kante (Unterkante), **A** an beide langen Kanten.',
           '**Oberholme:** einen **L**, einen **R**. Auf jedem eine Fläche „unten“, **V** an ein Ende, '
           '**A** an eine Längskante. Legt man beide mit „unten“ nach oben, V links und die Innenkanten '
           'aneinander, liegt L vorn und R hinten (Bild 1).',
           '**Dachleisten:** je eine Fläche „unten“ und eine Längskante **A**.'),
        bild(bild_beschriften(M), 'Bild 1: So liegen die Teile beim Fräsen, mit den Namen der Kanten. '
                                 'Maßstab 1:12.')))

    e.append(abschnitt('B  Oberfräse einrichten'))
    e.append(schritt(
        'Fräser einsetzen und Tiefe einstellen, Probenut',
        ol('Netzstecker ziehen. Nutfräser Ø {} einsetzen, mindestens 20 mm des Schafts in der Spannzange, '
           'festziehen.'.format(z(FRAESER)),
           'Nullpunkt: Fräse auf ein Probestück stellen, Fräser absenken, bis er die Fläche berührt, '
           'Tiefenanschlag auf null. Jede Tiefe immer von diesem Nullpunkt aus einstellen.',
           'Tiefen der Seitenwandnut: **{}**. Hat der Revolveranschlag zu wenige Stufen, die Tiefe vor jedem '
           'Durchgang am Anschlag nachstellen.'.format(zt),
           'Parallelanschlag ungefähr einstellen, in einem Probestück eine Nut ca. 200 lang fräsen, alle '
           'Tiefen nacheinander. Hohe Drehzahl, gleichmäßig schieben.',
           'Messen: Breite und Tiefe (Tiefenmaß des Messschiebers). Ein Stück Polycarbonat muss mit Luft '
           'hineingleiten.'),
        pruef(('Probenut, Breite', z(M.nut_b), '0 / +0,3'),
              ('Probenut, Tiefe', z(M.nut_t), '0 / +0,3'),
              ('Polycarbonat gleitet mit Luft', 'ja', '–'))))
    e.append(schritt(
        'Parallelanschlag auf s = {}'.format(s_txt),
        bild(bild_s_a(M), 'Bild 2: s wird vom Parallelanschlag bis zur nahen Schneide gemessen, a von der '
                          'Leiste bis zur Fräsermitte.'),
        achtung('**Boden schon gefräst (18.12.2026):** s nicht mit dem Lineal einstellen, sondern an der '
                'Bodennut abnehmen. Netzstecker ziehen, Fräse mit dem Anschlag an die Kante A des Bodens, '
                'Fräser in die Seitenwandnut absenken und an ihre äußere Wand (zur Kante A) legen, Anschlag '
                'an die Kante schieben und festziehen. Dann eine Probenut wie unten und mit der Bodennut '
                'vergleichen: Beide müssen gleich weit von der Kante liegen. So fluchten Oberholme, Stirn- und '
                'Heckbrett mit dem Boden (gemessen am Foto ca. 17 bis 23,5 mm von der Kante, das Modell rechnet '
                'mit {} bis {}).'.format(s_txt, z(M.s + M.nut_b))),
        ol('Fräser so drehen, dass eine Schneide zum Anschlag zeigt. Mit dem Stahllineal von der '
           'Anschlagfläche bis zu dieser Schneide **{}** einstellen.'.format(s_txt),
           'Probenut fräsen (Tiefe {} reicht), dann die Kante bis zur nahen Nutkante messen.'.format(
               z(zustellungen(M.nut_t)[1])),
           'Nachstellen, bis es stimmt. Dann den Anschlag fest anziehen und neben die Klemmung einen '
           'Bleistiftstrich auf Kreppband setzen: So sieht man, wenn er rutscht.'),
        achtung('Bis Schritt {} den Parallelanschlag nicht mehr verstellen. Alle Seitenwandnuten liegen '
                'dann gleich weit von der Kante und fluchten im Kasten.'.format(10)),
        pruef(('Probenut, Kante bis Nut', s_txt, '±0,2'))))
    e.append(schritt(
        'Maß a für die Leiste bestimmen',
        'Für die Nuten an der Leiste (Schritte 11 bis 14) braucht man den Abstand **a** von der Fräsermitte '
        'bis zum Rand der Grundplatte.',
        ol('Eine Stelle am Rand der Grundplatte mit Kreppband markieren. Diese Stelle immer an der Leiste '
           'führen: Nicht jede Grundplatte ist genau rund und mittig.',
           'Leiste auf ein Probestück zwingen. Fräse mit der markierten Stelle an der Leiste eine Probenut '
           'ca. 150 lang fräsen (Tiefen {} reichen).'.format(' – '.join(z(t) for t in zustellungen(M.nut_t)[:2])),
           'An beiden Enden der Nut **e** messen: Leiste bis zur nahen Nutkante. Beide Werte gleich (±0,2), '
           'sonst lag die Fräse nicht an.',
           '**a = e + {}** auf ein Stück Kreppband auf die Fräse schreiben.'.format(z(FRAESER / 2))),
        'Die Leiste liegt in dieser Anleitung immer **links in Vorschubrichtung**, der Parallelanschlag '
        '**rechts**. Der Fräser dreht von oben gesehen im Uhrzeigersinn und zieht die Fräse dann an die '
        'Führung.',
        pruef(('e (beide Enden)', '–', '±0,2'),
              ('a = e + {}'.format(z(FRAESER / 2)), '–', '–'))))

    e.append(abschnitt('C  Seitenwandnuten', 'Parallelanschlag s = {}, Nut {} × {}, Tiefen {}. Alle Nuten mit '
                                              'derselben Einstellung.'.format(s_txt, z(M.nut_b), z(M.nut_t), zt)))
    e.append(schritt(
        'Boden: zwei Seitenwandnuten, durchgehend',
        'Am 18.12.2026 schon gefräst: nur die Prüfwerte unten eintragen und weiter mit Schritt 9.',
        bild(bild_boden_sw(M), 'Bild 3: Boden von oben, Maßstab 1:8. Die Kante A bei dir steht ca. 40 mm über '
                               'die Werkbank, damit der Parallelanschlag daran entlang gleiten kann.'),
        ol('Boden mit der Oberseite nach oben auf die Werkbank, V links, eine Kante A zu dir. Sie steht ca. '
           '40 mm über die Werkbankkante. Mit Zwingen an der hinteren Kante oder mit Teppichklebeband '
           'festlegen.',
           'An beiden Enden der Nut je einen Rest bündig an die Querkante zwingen (Ausrissschutz).',
           'Fräse links auf den Rest setzen, Anschlag an die Kante A bei dir. Einschalten, auf Tiefe {} '
           'eintauchen und gleichmäßig nach rechts schieben bis in den Rest am anderen Ende. Hochfahren, '
           'ausschalten, zurück.'.format(z(zustellungen(M.nut_t)[0])),
           'Ebenso mit den Tiefen {}. Zwischendurch die Späne absaugen.'.format(
               ' – '.join(z(t) for t in zustellungen(M.nut_t)[1:])),
           'Boden um 180° drehen: die andere Kante A zu dir, V liegt jetzt rechts. Die zweite Nut genauso, '
           'wieder von links nach rechts.'),
        pruef(('Nut A rechts: Kante A bis Nut', s_txt, '±0,3'),
              ('Nut A links: Kante A bis Nut', s_txt, '±0,3'),
              ('Breite × Tiefe (an beiden Enden)', '{} × {}'.format(z(M.nut_b), z(M.nut_t)), '+0,3 / ±0,3'))))
    e.append(schritt(
        'Oberholme: je eine Seitenwandnut, durchgehend',
        'Die Oberholme werden als Paar gefräst, dann trägt der andere Holm die Grundplatte (ein einzelner Holm '
        'ist mit {} mm zu schmal, die Fräse kippt).'.format(z(M.holm_B)),
        bild(bild_holme_sw(M), 'Bild 4: Oberholme von oben (Unterseiten oben), Maßstab 1:10. Grau die Werkbank, '
                               'die Kante A bei dir steht über.'),
        ol('Beide Holme mit „unten“ nach oben, Innenkanten aneinander, V-Enden mit dem Anschlagwinkel bündig, '
           'V links, **L zu dir**. Mit Teppichklebeband auf die Werkbank kleben, die Kante A von L steht ca. '
           '40 mm über.',
           'Reste an beide Enden zwingen. Nut in L wie beim Boden: von links nach rechts (von V nach hinten), '
           'Tiefen {}.'.format(zt),
           'Paar lösen und um 180° drehen: **R zu dir, V rechts**. Wieder aufkleben, Kante A von R steht über.',
           'Nut in R von links nach rechts (von hinten nach V), Tiefen {}.'.format(zt)),
        pruef(('L: Kante A bis Nut', s_txt, '±0,3'),
              ('R: Kante A bis Nut', s_txt, '±0,3'),
              ('Breite × Tiefe', '{} × {}'.format(z(M.nut_b), z(M.nut_t)), '+0,3 / ±0,3'))))
    e.append(schritt(
        'Stirn- und Heckbrett: je zwei Seitenwandnuten, gestoppt',
        'Die Nuten laufen von der Unterkante U bis zur Fräsermitte **{} über U** und enden dort rund (bis {}). '
        'Das **Anschlagbrett** ist der Endanschlag.'.format(z(M.sw_ende), z(nut_ende)),
        bild(bild_bretter_sw(M), 'Bild 5: Brett mit der Innenseite oben, Maßstab 1:8. Die Kante A, an der der '
                                 'Parallelanschlag läuft, liegt bei dir und steht über.'),
        ol('Auf der Innenseite die Endmarken anreißen: {} über U an beiden Nuten ({} bis {} von jeder Kante '
           'A).'.format(z(M.sw_ende), s_txt, z(M.s + M.nut_b)),
           'Brett mit der Innenseite nach oben so legen, dass die **linke** Kante A (von innen gesehen, U '
           'unten) bei dir liegt und ca. 40 mm übersteht. U liegt dann rechts. Mit Teppichklebeband '
           'festlegen.',
           'Anschlagbrett quer auflegen, an beiden Enden **{} mm innerhalb der Kanten A**, sonst stößt der '
           'Parallelanschlag daran. Fräse stromlos, Anschlag an der Kante A, Fräser genau auf die Endmarke {} setzen, '
           'Anschlagbrett an die Grundplatte schieben und an der Oberkante mit zwei Zwingen festziehen.'.format(
               z(ANSCHLAGBRETT_RAND), z(M.sw_ende)),
           'Rest an U zwingen. Fräse am Anschlagbrett aufsetzen, eintauchen und nach rechts bis in den Rest an U '
           'schieben. Tiefen {}.'.format(zt),
           'Brett um 180° drehen (Anschlagbrett bleibt dran) und wieder festlegen: rechte Kante A zu dir, U links. '
           'Prüfen, ob die '
           'Grundplatte das Anschlagbrett berührt, wenn der Fräser auf der zweiten Endmarke steht.',
           'Fräse links auf den Rest an U setzen, eintauchen und nach rechts schieben, bis die Grundplatte am '
           'Anschlagbrett anliegt. Hochfahren, ausschalten. Tiefen {}.'.format(zt),
           'Zweites Brett genauso. Das Anschlagbrett dafür neu setzen.'),
        pruef(('Stirnbrett: Kante A bis Nut (links | rechts)', '{} | {}'.format(s_txt, s_txt), '±0,3'),
              ('Stirnbrett: Nutende rund, ab U', z(nut_ende), '−2 / +3'),
              ('Heckbrett: Kante A bis Nut (links | rechts)', '{} | {}'.format(s_txt, s_txt), '±0,3'),
              ('Heckbrett: Nutende rund, ab U', z(nut_ende), '−2 / +3'),
              ('Tiefe (alle)', z(M.nut_t), '±0,3'))))

    e.append(abschnitt('D  Dachnut', 'An der Leiste (Anschlagbrett), Nut {} × {}, Tiefen {}. Parallelanschlag '
                                     'abnehmen.'.format(z(M.nut_b), z(M.nut_t), zt)))
    e.append(schritt(
        'Stirn- und Heckbrett: Dachnut, gestoppt',
        'Die Nut liegt waagerecht {} bis {} über U (Mitte {}). Die Fräsermitte läuft von {} bis {} ab der '
        'linken Kante A, die Enden sind rund.'.format(z(M.dn_z0), z(M.dn_z1), z(M.dn_m), z(M.dn_von),
                                                      z(M.dn_bis)),
        bild(bild_dachnut(M), 'Bild 6: Brett mit der Innenseite oben, U bei dir, Maßstab 1:7.'),
        ol('Brett mit der Innenseite nach oben ganz auf die Werkbank, U zu dir. Die Hilfsbretter links und '
           'rechts bündig an die Kanten A legen, auf Höhe der Dachnut. Alles mit Teppichklebeband oder Zwingen '
           'festlegen.',
           'Nutmitte {} über U an beiden Kanten anreißen, Endmarken (Kreuze) bei {} und {} ab der linken Kante '
           'A.'.format(z(M.dn_m), z(M.dn_von), z(M.dn_bis)),
           'Anschlagbrett oberhalb der Nut als Leiste auflegen, die gerade Kante zu U, an beiden Enden **{} + a** '
           'über U. An der Oberkante festzwingen.'.format(z(M.dn_m)),
           'Fräse stromlos an die Leiste, Fräser auf das linke Kreuz. Einen Klotz an die Grundplatte schieben '
           'und auf dem linken Hilfsbrett festzwingen. Rechts ebenso.',
           'Fräse am linken Klotz aufsetzen, eintauchen und an der Leiste entlang nach rechts bis an den '
           'rechten Klotz schieben. Hochfahren, ausschalten. Tiefen {}.'.format(zt),
           'Zweites Brett: Leiste und Klötze neu setzen, genauso fräsen.'),
        pruef(('Stirnbrett: Unterkante | Oberkante der Nut über U', '{} | {}'.format(z(M.dn_z0), z(M.dn_z1)),
               '±0,3'),
              ('Stirnbrett: Nutenden ab A (links | rechts)', '{} | {}'.format(
                  z(M.dn_von - FRAESER / 2), z(M.dn_von - FRAESER / 2)), '±1'),
              ('Heckbrett: Unterkante | Oberkante der Nut über U', '{} | {}'.format(z(M.dn_z0), z(M.dn_z1)),
               '±0,3'),
              ('Heckbrett: Nutenden ab A (links | rechts)', '{} | {}'.format(
                  z(M.dn_von - FRAESER / 2), z(M.dn_von - FRAESER / 2)), '±1'),
              ('Tiefe', z(M.nut_t), '±0,3'))))

    e.append(abschnitt('E  Spulennuten', 'An der Leiste, Nut {} × {} aus {} Gängen nebeneinander, Tiefen {}. '
                                         'Hier sitzt später der Wickelrahmen mit nur {} mm Luft je Seite: '
                                         'genau arbeiten.'.format(z(M.bn_b), z(M.bn_t), M.bn_n, zs_,
                                                                  z(M.sr_spiel))))
    e.append(schritt(
        'Tiefe {} einstellen, Probe mit {} Gängen'.format(z(M.bn_t), M.bn_n),
        ol('Steht der Fräser weit genug heraus? Für {} Tiefe muss die Schneide mindestens {} lang sein und '
           'noch 20 mm Schaft in der Spannzange stecken.'.format(z(M.bn_t), z(math.ceil(M.bn_t + 0.5))),
           'Tiefen einstellen: **{}**.'.format(zs_),
           'In einem Probestück an der Leiste {} Gänge nebeneinander fräsen: ersten Gang mit allen Tiefen, '
           'dann die Leiste um genau {} versetzen (an beiden Enden messen), nächster Gang.'.format(
               M.bn_n, z(FRAESER)),
           'Messen. Bleibt am Grund zwischen zwei Gängen ein dünner Steg stehen, einen Gang dazwischen fahren '
           '(Leiste um {} statt {} versetzt). Ist die Nut breiter als {}, die Leiste beim nächsten Mal etwas '
           'weniger versetzen.'.format(z(FRAESER / 2), z(FRAESER), z(M.bn_b + 0.3))),
        pruef(('Probe: Breite', z(M.bn_b), '0 / +0,3'),
              ('Probe: Tiefe', z(M.bn_t), '0 / +0,3'),
              ('Probe: Grund eben, keine Stege', 'ja', '–'))))
    e.append(schritt(
        'Boden: Spulennut quer, gestoppt',
        'Die Nut liegt **{} bis {} hinter V**. Jeder Gang endet {} vor jeder Kante A (Fräsermitte), das runde '
        'Ende {} vor der Kante. Die Nut läuft unter den Seitenwandnuten durch.'.format(
            z(M.boden_sp0), z(M.boden_sp1), z(M.stop), z(M.ende)),
        bild(bild_boden_spule(M), 'Bild 7: Boden von oben, Maßstab 1:8, rechts die Gänge im Schnitt. Die Klötze '
                                  'liegen mittig über der Nut, nicht an der Leiste: Die Leiste wandert noch '
                                  '{} mm zur Nut hin.'.format(z(M.boden_gang[-1] - M.boden_gang[0]))),
        ol('Boden mit der Oberseite nach oben ganz auf die Werkbank, V links, eine Kante A zu dir. Die '
           'Hilfsbretter bündig an beide Längskanten, mittig auf Höhe der Nut. Alles festlegen.',
           'Mit dem Anschlagwinkel die Nutkanten **{}** und **{}** ab V quer anreißen (zur Kontrolle). '
           'Endmarken: Kreuze {} von jeder Kante A auf der Linie {}.'.format(
               z(M.boden_sp0), z(M.boden_sp1), z(M.stop), z(M.boden_gang[0])),
           'Leiste links der Nut (zu V hin) auflegen, Kante bei **{} − a** ab V, an beiden Enden messen, '
           'festzwingen.'.format(z(M.boden_gang[0])),
           'Fräse stromlos an die Leiste, Fräser auf das Kreuz bei dir. Klotz an die Grundplatte schieben, mittig '
           'über der Nut (er muss alle {} Gänge abdecken, ca. {} breit), auf dem Hilfsbrett festzwingen. Am '
           'anderen Ende ebenso.'.format(M.bn_n, z(M.boden_gang[-1] - M.boden_gang[0] + 20)),
           '**Gang 1:** Fräse am Klotz bei dir aufsetzen, eintauchen, an der Leiste entlang von dir weg bis an '
           'den anderen Klotz schieben, hochfahren, ausschalten, zurück. Tiefen {}.'.format(zs_),
           '**Gang 2:** Leiste auf **{} − a** versetzen (an beiden Enden messen), Klötze bleiben liegen, genauso '
           'fräsen.'.format(z(M.boden_gang[1])),
           '**Gang 3:** Leiste auf **{} − a**, genauso fräsen.'.format(z(M.boden_gang[2])),
           'Späne absaugen, Grund ansehen. Stege zwischen den Gängen: Zwischengang mit der Leiste bei {} − a '
           'bzw. {} − a.'.format(z((M.boden_gang[0] + M.boden_gang[1]) / 2), z((M.boden_gang[1] +
                                                                                M.boden_gang[2]) / 2))),
        achtung('Liegt die Vorderkante der Nut nicht bei {}: kein Problem. Beim Zusammenbau wird das Stirnbrett '
                'nach der Nut gesetzt, Innenseite {} vor der Vorderkante der Nut. Den Messwert hier eintragen.'.format(
                    z(M.boden_sp0), z(M.boden_sp0 - M.stirn_innen))),
        pruef(('V bis Vorderkante der Nut', z(M.boden_sp0), '±0,5'),
              ('Breite (an 3 Stellen)', z(M.bn_b), '0 / +0,3'),
              ('Tiefe (an 3 Stellen)', z(M.bn_t), '0 / +0,3'),
              ('Rundes Ende ab A (rechts | links)', '{} | {}'.format(z(M.ende), z(M.ende)), '±0,5'))))
    e.append(schritt(
        'Oberholme: Spulennut quer über beide, gestoppt',
        'Die Nut liegt **{} bis {} hinter V** und geht in einem Zug über beide Holme. Sie endet {} vor der Kante A '
        'von L und {} vor der Kante A von R (Fräsermitte), dazwischen läuft sie durch.'.format(
            z(M.holm_sp0), z(M.holm_sp1), z(M.stop), z(M.stop)),
        bild(bild_holme_spule(M), 'Bild 8: Oberholme von oben (Unterseiten oben), Maßstab 1:6.'),
        ol('Paar wie in Schritt 9 am Anfang: „unten“ nach oben, Innenkanten aneinander, V-Enden bündig, V links, '
           'L zu dir. Diesmal ganz auf die Werkbank kleben, Hilfsbretter bündig an beide Kanten A.',
           'Nutkanten {} und {} ab V auf beiden Holmen anreißen. Endmarken: {} ab der Kante A von L und {} ab der '
           'Kante A von R, auf der Linie {}.'.format(z(M.holm_sp0), z(M.holm_sp1), z(M.stop), z(M.stop),
                                                     z(M.holm_gang[0])),
           'Leiste links der Nut bei **{} − a** ab V, Klötze wie beim Boden mittig über der Nut.'.format(
               z(M.holm_gang[0])),
           'Gänge **{}** (Leiste bei Gang − a), je von L nach R (von dir weg), Tiefen {}.'.format(gaenge_h, zs_),
           'Messen, dann die Holme lösen. „L“ bzw. „R“ und „V“ zusätzlich auf die Oberseite schreiben: Die Holme '
           'sind jetzt spiegelbildlich.'),
        pruef(('L: V bis Vorderkante der Nut', z(M.holm_sp0), '±0,3'),
              ('R: V bis Vorderkante der Nut', z(M.holm_sp0), '±0,3, L = R'),
              ('Breite × Tiefe', '{} × {}'.format(z(M.bn_b), z(M.bn_t)), '0 / +0,3'),
              ('Rundes Ende ab A (L | R)', '{} | {}'.format(z(M.ende), z(M.ende)), '±0,5'))))

    e.append(abschnitt('F  Falz der Dachleisten', 'Parallelanschlag, Falz {} × {} an der Innenkante unten, Tiefen '
                                                  '{}.'.format(z(M.falz_b), z(M.falz_h), zf)))
    e.append(schritt(
        'Paare vorbereiten und Probe',
        'Die Leisten werden als Paar gefräst, **Innenkanten aneinander**: Dann liegen die Falze in der Mitte, und '
        'die Fräse steht immer auf beiden Leisten. Der Falz entsteht in {} Durchgängen nebeneinander.'.format(n_b),
        ol('Je zwei Leisten mit „unten“ nach oben, Innenkanten aneinander, Enden bündig, mit Teppichklebeband auf '
           'einen Streifen ({} × {}) kleben, der Streifen mittig darunter. An beide Enden einen An- bzw. '
           'Auslaufklotz ({} breit) kleben.'.format(z(sl), z(sb), z(2 * M.dl_B)),
           'Tiefen einstellen: **{}**.'.format(zf),
           'Parallelanschlag auf **s = {}** (wie Schritt 6). Probe an einem Rest: Kante bis Nut messen.'.format(
               z(bahnen[0]))),
        bild(bild_streifen(M), 'Bild 9: Ein Paar auf seinem Streifen, von oben, Maßstab 1:6. Der Streifen ist '
                               'schmaler als das Paar, der Parallelanschlag läuft frei an beiden Kanten A.'),
        pruef(('Probe: Kante bis Nut bei s = {}'.format(z(bahnen[0])), z(bahnen[0]), '±0,2'))))
    e.append(schritt(
        'Falz fräsen',
        bild(bild_falz(M), 'Bild 10: Schnitt durch ein Paar, Unterseiten oben, Maßstab 1,4:1. Rot gestrichelt die '
                           'Durchgänge 1–{0} an Leiste 1, {1}–{2} an Leiste 2.'.format(n_b, n_b + 1, 2 * n_b)),
        'Jede Einstellung des Parallelanschlags gilt für alle vier Leisten. Darum der Reihe nach:',
        ol(*(['**s = {0}:** Paar 1 mit Leiste 1 zu dir, Durchgang {1} von links nach rechts, Tiefen {2}. Streifen '
              'um 180° drehen, Durchgang {3} an Leiste 2. Dann Paar 2 genauso.{4}'.format(
                  z(sb_), k + 1, zf, n_b + k + 1, ' Dieser Durchgang macht die Schulter.' if k == 0 else
                  (' Er reicht {} über die Fuge in den Falz der anderen Leiste.'.format(z(hb.FALZ_UEBER))
                   if k + 1 == n_b else '')) for k, sb_ in enumerate(bahnen)] +
             ['Paare lösen, Klebereste abziehen, Falz messen.'])),
        tipp('Probe: eine Leiste auf einen Oberholm legen, ein Stück Polycarbonat {} unter die Lippe schieben. '
             'Oben und unten bleibt je ca. 1 mm Luft (dort sitzt später Dichtband).'.format(z(M.pc))),
        tipp('Mit der Tischkreissäge geht es auch (Holzbearbeitung.pdf, Blatt 6).'),
        pruef(('Falz Breite × Höhe (alle 4)', '{} × {}'.format(z(M.falz_b), z(M.falz_h)), '±0,5 / +0,3'),
              ('Polycarbonat unter der Lippe, Luft oben und unten', 'ca. 1', '–'))))

    e.append(abschnitt('G  Bohren'))
    e.append(schritt(
        'Boden: vier Löcher für die Bodenschrauben',
        ol('Auf der Oberseite anreißen: {} und {} ab V, je {} von beiden Kanten A.'.format(
            z(lo_b[0][0]), z(lo_b[-1][0]), z(lo_b[0][1])),
           'Rest unterlegen, Ø {} senkrecht durchbohren.'.format(z(M.loch_d)),
           'Boden umdrehen und **von unten** ansenken, bis der Kopf einer Spax 4 × 50 (Senkkopf) bündig liegt.'),
        pruef(('Lochmitte ab V (vorn | hinten)', '{} | {}'.format(z(lo_b[0][0]), z(M.boden_L - lo_b[-1][0])),
               '±0,5'),
              ('Lochmitte ab A', z(lo_b[0][1]), '±0,5'),
              ('Senkung unten, Kopf bündig', 'ja', '–'))))
    e.append(schritt(
        'Dachleisten: je drei Löcher',
        ol('Auf der Oberseite (ohne Falz) anreißen: {} ab A, bei {} ab einem Ende.'.format(
            z(M.dl_loch_y), ' / '.join(z(x) for x in M.dl_loecher)),
           'Rest unterlegen, Ø {} durchbohren. Die erste Leiste vor dem Ansenken als Bohrlehre für die anderen '
           'nehmen (Enden und Kante A bündig).'.format(z(M.dl_loch_d)),
           '**Von oben** ansenken für Spax 4 × 35 Senkkopf (A2).'),
        pruef(('Lochmitte ab A', z(M.dl_loch_y), '±0,5'),
              ('Lochmitten ab Ende', ' / '.join(z(x) for x in M.dl_loecher), '±0,5'))))

    e.append(abschnitt('H  Türöffnungen', 'Erst jetzt, nach allen Nuten: Bis hierher brauchte die Fräse die '
                                          'volle Fläche.'))
    e.append(schritt(
        'Türöffnung in Stirn- und Heckbrett',
        bild(bild_oeffnung(M), 'Bild 11: Brett mit der Innenseite oben, unterer Teil, Maßstab 1:4. Der Sägeweg '
                               'ist zur Deutlichkeit weiter in den Abfall gerückt, als er wirklich liegt.'),
        ol('Auf der Innenseite anreißen: {} breit ({} bis {} ab der linken Kante A), {} hoch ab U.'.format(
            z(M.oeff_b), z(M.oeff_x0), z(M.oeff_x1), z(M.oeff_h)),
           'In den oberen Ecken je ein Loch Ø 10 bohren, Mitte 5 innerhalb beider Linien ({} | {} und {} | {}). '
           'Das gibt die Rundung R 5.'.format(z(M.oeff_x0 + 5), z(M.oeff_h - 5), z(M.oeff_x1 - 5),
                                               z(M.oeff_h - 5)),
           'Auf die Außenseite Kreppband über den Sägeweg kleben (gegen Ausriss).',
           'Stichsäge mit Laminatblatt, Pendelhub aus, Innenseite oben. Ca. 1 mm neben dem Riss im Abfall sägen: '
           'von U hoch ins linke Loch, oben quer ins rechte Loch, rechts hinunter zu U.',
           'Mit Schleifklotz oder Feile genau auf den Riss schleifen, Kanten senkrecht.'),
        pruef(('Stirnbrett: Öffnung Breite × Höhe', '{} × {}'.format(z(M.oeff_b), z(M.oeff_h)), '±1'),
              ('Stirnbrett: Abstand zu A (links | rechts)', '{} | {}'.format(z(M.oeff_x0), z(M.oeff_x0)), '±1'),
              ('Heckbrett: Öffnung Breite × Höhe', '{} × {}'.format(z(M.oeff_b), z(M.oeff_h)), '±1'),
              ('Heckbrett: Abstand zu A (links | rechts)', '{} | {}'.format(z(M.oeff_x0), z(M.oeff_x0)), '±1'))))

    e.append(abschnitt('I  Wickelbrett'))
    e.append(schritt(
        'Wickelbrett',
        'Hilfsteil für den Wickelrahmen der Napfspule: Der Rahmen wird darauf zusammengesteckt, verklebt und '
        'gewickelt.',
        ol('{} × {} zuschneiden (ein Rechteck), lieber 0,5 kleiner als größer: Es sitzt innen im Rahmen.'.format(
            z(M.wb_b), z(M.wb_h)),
           'Kanten mit Paketband abkleben, daran haftet das Epoxid nicht.'),
        pruef(('Breite × Höhe', '{} × {}'.format(z(M.wb_b), z(M.wb_h)), '−0,5 / 0'),
              ('Diagonalen gleich', diag(M.wb_b, M.wb_h), '±0,5'))))

    e.append(abschnitt('J  Kanten, Trockenaufbau, Versiegeln'))
    e.append(schritt(
        'Kanten brechen',
        ul('**Außenkanten** aller Teile mit dem Schleifklotz (Körnung 120) ca. 1 mm unter 45° brechen. Die '
           'Deckfurnier splittert sonst, Splitter verletzen Pfoten.',
           '**Türöffnungen** auf beiden Seiten R 2–3 runden, ebenso die obere Vorder- und Hinterkante des Bodens: '
           'Darüber läuft die Katze.',
           '**Nutkanten** nur entgraten, nicht runden. Sonst entsteht neben der Platte ein Spalt, in dem sich eine '
           'Kralle verfangen kann. Das gilt auch für die Spulennuten.'),
        pruef(('Alle Kanten gebrochen, Öffnungen gerundet', 'ja', '–'))))
    e.append(schritt(
        'Trockenaufbau (ohne Schrauben, ohne Spule)',
        'Dafür muss das Polycarbonat da sein. Die Reihenfolge ist die des Zusammenbaus (docs/07, Montage).',
        ol('Boden auf die Werkbank, Stirnbrett mit U auf den Boden stellen, Innenseite {} hinter V (bzw. {} vor '
           'der Vorderkante der Spulennut). Mit Zwingen und einem Winkel halten.'.format(
               z(M.stirn_innen), z(M.boden_sp0 - M.stirn_innen)),
           'Seitenwände von hinten in die Nuten von Boden und Stirnbrett schieben.',
           'Oberholme von oben auf die Seitenwände setzen, vorn mit einer Zwinge ans Stirnbrett: Oberseite '
           'bündig mit der Unterkante der Dachnut ({} über dem Boden).'.format(z(M.dn_z0)),
           'Dach von hinten in die Dachnut schieben, dann das Heckbrett ansetzen und die Oberholme hinten genauso '
           'festzwingen.',
           'Prüfen und messen (unten). Danach wieder zerlegen.'),
        tipp('Hier noch **nicht leimen**. Beim Zusammenbau wird das Stirnbrett mit dem Boden verleimt und '
             'verschraubt, das Heckbrett nur verschraubt (Abschnitt K).'),
        pruef(('Seitenwände und Dach gleiten mit Luft', 'ja', '–'),
              ('Innen zwischen Stirn- und Heckbrett', z(M.holm_L), '±0,5'),
              ('Spulennuten von Boden und Oberholmen genau übereinander (Lot oder Winkel)', '0', '±0,3'),
              ('Grund Bodennut bis Grund Oberholmnut (senkrecht)', z(M.hoehe_nutgrund), '−0,3 / +0,5'))))
    e.append(schritt(
        'Versiegeln',
        ul('**Was:** alle Schnittkanten, Nuten, Löcher und Ausschnitte. Multiplex zieht an den Kanten Wasser (Regen, Urin, '
           'Reinigen). Birke-Multiplex ist unbeschichtet: auch die Flächen.',
           '**Womit:** wasserverdünnbarer Klarlack (Acryl- oder Parkettlack). Erste Schicht mit ca. 10 % Wasser '
           'verdünnt, sie zieht ein. Zwischenschliff Körnung 240, dann zwei weitere Schichten.',
           '**In den Nuten** dünn mit einem schmalen Pinsel, keine Pfützen am Grund.',
           '**Leimflächen frei lassen:** Auf Lack hält Leim nicht. Vor dem Lackieren mit Kreppband abkleben: '
           'die Unterkante U des Stirnbretts von {a} bis {b} ab jeder Kante A und auf dem Boden die Streifen '
           'darunter ({v0} bis {v1} ab V, ebenfalls {a} bis {b} ab A). Das Heckbrett wird nur geschraubt und ganz '
           'lackiert.'.format(a=z(leim_a), b=z(leim_b), v0=z(M.stirn_aussen), v1=z(M.stirn_innen)),
           '**Trocknen** nach Angabe auf der Dose. Vor dem ersten Einsatz mindestens eine Woche auslüften, bis '
           'nichts mehr riecht.'),
        pruef(('Nach dem Lack: Polycarbonat gleitet in allen Seitenwand- und Dachnuten', 'ja', '–'),
              ('Nach dem Lack: Spulennuten überall mindestens', z(M.bn_b), '–'),
              ('Leimflächen von Stirnbrett und Boden ohne Lack', 'ja', '–'))))
    e.append(schritt(
        'Messwerte eintragen, dann weiter mit dem Wickelrahmen',
        ol('Die Messwerte der Spulennuten und alle Abweichungen über der Toleranz in docs/06 (Schritt 23) '
           'eintragen.',
           'Weicht etwas ab: im Modell (Kastenfalle.py) anpassen, `python3 cad/Kastenfalle/pruefen.py` laufen '
           'lassen und die Zeichnungen und die Druckdatei des Wickelrahmens neu erzeugen, **bevor** er gedruckt '
           'wird. Er hat in der Spulennut je Seite nur {} Luft und oben {}.'.format(
               z(M.sr_spiel), z(M.hoehe_nutgrund - M.hoehe_rahmen)),
           'Dann die Passprobe des Wickelrahmens drucken (docs/06).'),
        pruef(('Messwerte in docs/06 eingetragen', 'ja', '–'))))

    e.append(abschnitt('K  Erst beim Zusammenbau', 'Diese Bohrungen werden durch die angebauten Teile gebohrt, '
                                                   'damit alles fluchtet, und das Stirnbrett wird geleimt '
                                                   '(docs/07, Montage).'))
    e.append(('liste', [
        '**Stirnbrett mit dem Boden verleimen und verschrauben** (Montage, Schritt 2): Seitenkanten bündig mit '
        'dem Boden (dann fluchten die Nuten), Innenseite {v1} ab V. Durch die Bodenlöcher Ø 2,5 vorbohren, die '
        'Spax 4 × 50 einmal trocken eindrehen und wieder heraus. Wasserfesten Holzleim (D3, bei Dauernässe D4) '
        'dünn auf die Unterkante U, **nur {a} bis {b} ab jeder Kante A**. Kein Leim in die Seitenwandnut: Die '
        'Bodennut läuft unter dem Stirnbrett durch, die Seitenwand steckt dort bis zu {t} tief. Nut mit Kreppband '
        'abkleben, aufsetzen, sofort verschrauben, Winkel prüfen, ausgetretenen Leim gleich abwischen.'.format(
            v1=z(M.stirn_innen), a=z(leim_a), b=z(leim_b), t=z(M.nut_t)),
        '**Heckbrett nur schrauben, nicht leimen:** Es kommt zum Tausch einer Polycarbonatplatte und zum Ausbau '
        'der Napfspule ab. Auch die Oberholme nicht leimen.',
        '**Vorbohrungen Ø 2,5** in die Unterkanten von Stirn- und Heckbrett, durch die Löcher im Boden.',
        '**Riegelbohrung Ø 5,5** im Stirnbrett, {} über U, durch die Stiftführung des Magnethalters.'.format(
            z(M.riegel_z)),
        '**Sacklöcher Ø {} × {}** für die Steckbolzen außen im Heckbrett ({} ab A, {} über U), durch die hintere '
        'Führung.'.format(z(st_d), z(st_t), ' und '.join(z(x) for x in st_x), ' und '.join(z(y) for y in st_y)),
        '**Schraublöcher** der Führungen und Dachleisten in Brett bzw. Oberholm: Ø 2,5 durch die Teile '
        'vorbohren.',
    ]))
    e.append(abschnitt('Wenn etwas nicht passt'))
    e.append(('liste', [
        '**Nut zu flach:** Tiefenanschlag nachstellen und noch einmal durchfahren.',
        '**Seitenwandnut bis 0,5 mm versetzt:** stört nicht, die Platte hat je Seite 1 mm Luft. Mehr: in '
        'docs/06 eintragen.',
        '**Spulennut im Boden verschoben:** Das Stirnbrett wird beim Zusammenbau nach der Nut gesetzt '
        '(Schritt 13).',
        '**Spulennuten der Oberholme verschieden oder nicht über der Bodennut:** Messwerte in docs/06, das '
        'Modell anpassen, bevor der Wickelrahmen gedruckt wird.',
        '**Spulennut tiefer als {}:** darunter bleiben weniger als {} mm Holz. In docs/06 eintragen.'.format(
            z(M.bn_t + 0.5), z(M.span - M.bn_t)),
        '**Ausriss im Deckfurnier:** beim Kantenbrechen glatt schleifen und gut versiegeln.',
    ]))
    return e


# --- HTML ---------------------------------------------------------------------------

CSS = """
@page { size: A4; margin: 14mm 15mm 15mm 15mm;
  @bottom-left { content: "Kastenfalle Rev. %(rev)s · Holzteile Schritt für Schritt"; font: 7.5pt %(font)s; color: #777 }
  @bottom-right { content: "Seite " counter(page) " von " counter(pages); font: 7.5pt %(font)s; color: #777 } }
html { background: #888 }
body { font-family: %(font)s; font-size: 9.6pt; line-height: 1.38; color: #000;
       width: 180mm; margin: 0 auto; padding: 12mm 15mm; background: #fff }
@media print { html { background: #fff } body { width: auto; margin: 0; padding: 0 } }
h1 { font-size: 19pt; margin: 0 0 1mm }
.unter { color: #555; margin: 0 0 4mm }
h2 { font-size: 13pt; margin: 7mm 0 1mm; padding-bottom: 0.8mm; border-bottom: 0.5mm solid #000;
     break-after: avoid }
h2 + p.abs { margin: 0 0 2.5mm; color: #333; break-after: avoid }
section.schritt { margin: 3mm 0 4mm; padding: 2mm 3mm 2.5mm; border-left: 1.4mm solid %(blau)s;
                  background: #f5f7fa; -webkit-box-decoration-break: clone; box-decoration-break: clone }
section.schritt h3 { font-size: 11pt; margin: 0 0 1.5mm; break-after: avoid }
p, li { orphans: 3; widows: 3 }
li, p.achtung, p.tipp { break-inside: avoid }
span.nr { display: inline-block; min-width: 6.5mm; height: 6.5mm; line-height: 6.5mm; margin-right: 2mm;
          text-align: center; border-radius: 3.25mm; background: %(blau)s; color: #fff; font-size: 9.5pt }
p { margin: 0 0 1.5mm }
ol, ul { margin: 0 0 1.8mm; padding-left: 6mm }
li { margin: 0 0 0.9mm }
figure { margin: 2mm 0 2.5mm; break-inside: avoid; background: #fff; border: 0.2mm solid #ccd }
figure svg { display: block; margin: 1mm auto 0 }
figcaption { font-size: 8.3pt; color: #444; padding: 0.8mm 2mm 1.2mm }
p.achtung, p.tipp { padding: 1.2mm 2mm; margin: 1.5mm 0 }
p.achtung { background: #fdecea; border-left: 1mm solid %(rot)s }
p.tipp { background: #eef6ee; border-left: 1mm solid #3b7a3b }
table { border-collapse: collapse; width: 100%%; font-size: 8.6pt; margin: 1.5mm 0 1.5mm; background: #fff;
        break-inside: avoid }
th, td { border: 0.2mm solid #999; padding: 0.7mm 1.4mm; text-align: left; vertical-align: top }
th { background: #e8e8e8 }
table.pruef td.box { width: 4mm; text-align: center; font-size: 10pt }
table.pruef td.soll { width: 30mm } table.pruef td.tol { width: 22mm } table.pruef td.ist { width: 30mm }
table.pruef caption { text-align: left; font-weight: bold; font-size: 8.6pt; padding: 0 0 0.6mm }
dl.begriffe { display: grid; grid-template-columns: 19mm 1fr; gap: 0.6mm 2mm; margin: 0 0 2mm }
dl.begriffe dt { font-weight: bold } dl.begriffe dd { margin: 0 }
.kasten { border: 0.3mm solid #999; padding: 2mm 3mm; margin: 0 0 3mm; break-inside: avoid }
.kasten h4 { margin: 0 0 1.2mm; font-size: 10pt }
table.folge td:first-child { white-space: nowrap }
code { font-family: Menlo, Consolas, monospace; font-size: 8.6pt }
"""


def code(t):
    """`text` -> <code> (nach md)."""
    return re.sub(r'`(.+?)`', r'<code>\1</code>', t)


def text(t):
    return code(md(t))


def bloecke_html(bloecke):
    out = []
    for b in bloecke:
        if isinstance(b, str):
            out.append('<p>{}</p>'.format(text(b)))
        elif b[0] in ('ol', 'ul'):
            out.append('<{0}>{1}</{0}>'.format(b[0], ''.join('<li>{}</li>'.format(text(t)) for t in b[1])))
        elif b[0] == 'bild':
            out.append('<figure>{}<figcaption>{}</figcaption></figure>'.format(b[1], text(b[2])))
        elif b[0] == 'pruef':
            zeilen = ''.join('<tr><td class="box">☐</td><td>{}</td><td class="soll">{}</td><td class="tol">{}</td>'
                             '<td class="ist"></td></tr>'.format(text(mk), text(so), text(to)) for mk, so, to in b[1])
            out.append('<table class="pruef"><caption>Prüfen</caption><tr><th></th><th>Merkmal</th><th>Soll</th>'
                       '<th>Toleranz</th><th>Ist</th></tr>{}</table>'.format(zeilen))
        elif b[0] in ('achtung', 'tipp'):
            out.append('<p class="{0}"><b>{1}:</b> {2}</p>'.format(b[0], 'Achtung' if b[0] == 'achtung' else 'Tipp',
                                                                   text(b[1])))
        elif b[0] == 'tabelle':
            kopf = ''.join('<th>{}</th>'.format(text(k)) for k in b[1])
            zeilen = ''.join('<tr>{}</tr>'.format(''.join('<td>{}</td>'.format(text(c)) for c in r)) for r in b[2])
            out.append('<table><tr>{}</tr>{}</table>'.format(kopf, zeilen))
        else:
            raise ValueError('unbekannter Block {}'.format(b[0]))
    return ''.join(out)


def seite(M, rev):
    eintraege = inhalt(M)
    # Nummern vergeben, Übersicht bauen
    nr, folge, html_ = 0, [], []
    for e in eintraege:
        if e[0] == 'abschnitt':
            folge.append([e[1], []])
        elif e[0] == 'schritt':
            nr += 1
            folge[-1][1].append((nr, e[1]))
    folge = [f for f in folge if f[1]]
    # Die Texte verweisen auf Schrittnummern: prüfen, dass sie noch stimmen
    titel_nr = {n: t for _, st in folge for n, t in st}
    for n, anfang in ((6, 'Parallelanschlag'), (7, 'Maß a'), (9, 'Oberholme: je eine'),
                      (10, 'Stirn- und Heckbrett: je zwei'), (11, 'Stirn- und Heckbrett: Dachnut'),
                      (13, 'Boden: Spulennut'), (14, 'Oberholme: Spulennut')):
        assert titel_nr[n].startswith(anfang), 'Schritt {} ist jetzt „{}“: Verweise anpassen'.format(n, titel_nr[n])
    kopf = (
        '<h1>Holzteile der Kastenfalle, Schritt für Schritt</h1>'
        '<p class="unter">Rev. {rev} · alle Maße in mm, aus dem Modell (Kastenfalle.py) · erzeugt mit '
        'holz_schritte.py</p>'
        '<p>Diese Anleitung führt durch jeden Handgriff vom zugeschnittenen Brett bis zum geprüften Teil. Die '
        'Reihenfolge folgt den Einstellungen der Oberfräse: Was mit derselben Einstellung geht, kommt '
        'nacheinander. Nach jedem Schritt die Messwerte in die Felder „Ist“ schreiben. Dieselben Maße als '
        'Zeichnung: <b>Holzbearbeitung.pdf</b> (Werkstattblätter) und <b>Zuschnitt_Holz.pdf</b> (jedes '
        'Teil einzeln).</p>').format(rev=rev)
    begriffe = [
        ('A', 'Außenkante. Boden: beide Längskanten. Oberholm und Dachleiste: die äußere Längskante. Stirn- und '
              'Heckbrett: beide langen Seitenkanten.'),
        ('V', 'Vorderkante, zur vorderen Tür. Boden und Oberholme sind nicht symmetrisch, die Spulennut liegt '
              'näher am Heck: V nie verwechseln.'),
        ('U', 'Unterkante von Stirn- und Heckbrett (steht auf dem Boden).'),
        ('I', 'Innenseite von Stirn- und Heckbrett (zum Fallenraum).'),
        ('L, R', 'linker und rechter Oberholm, von der vorderen Tür aus gesehen.'),
        ('s', 'Abstand vom Parallelanschlag bis zur nahen Schneide des Fräsers, also von der Kante bis zur nahen '
              'Nutkante.'),
        ('a', 'Abstand von der Leiste bis zur Fräsermitte (Schritt 7).'),
        ('Endmarke', 'Bis hierher fährt die Fräsermitte bei gestoppten Nuten. Das runde Ende liegt {} '
                     'dahinter.'.format(z(FRAESER / 2))),
        ('Gang', 'eine Fräserbreite ({}). Die Spulennut ist {} breit, also {} Gänge nebeneinander.'.format(
            z(FRAESER), z(M.bn_b), M.bn_n)),
        ('Durch­gang', 'eine Fahrt in einer Tiefe. Erst {} tief (saubere Kante im Deckfurnier), dann höchstens '
                       '{} mehr je Durchgang.'.format(z(hb.RITZ), z(hb.ZUSTELLUNG_MAX))),
    ]
    kasten = ('<div class="kasten"><h4>Begriffe</h4><dl class="begriffe">{}</dl></div>'.format(
        ''.join('<dt>{}</dt><dd>{}</dd>'.format(text(a), text(b)) for a, b in begriffe)))
    zeilen = ''.join('<tr><td>{}</td><td>{}</td></tr>'.format(
        text(t), text('; '.join('{} {}'.format(n, s) for n, s in st) if st else ''))
        for t, st in folge)
    uebersicht = ('<div class="kasten"><h4>Reihenfolge auf einen Blick</h4><table class="folge">{}</table>'
                  '</div>'.format(zeilen))
    html_.append(kopf + uebersicht + kasten)
    nr = 0
    for e in eintraege:
        if e[0] == 'abschnitt':
            html_.append('<h2>{}</h2>'.format(text(e[1])))
            if e[2]:
                html_.append('<p class="abs">{}</p>'.format(text(e[2])))
        elif e[0] == 'schritt':
            nr += 1
            html_.append('<section class="schritt"><h3><span class="nr">{}</span>{}</h3>{}</section>'.format(
                nr, text(e[1]), bloecke_html(e[2])))
        elif e[0] == 'liste':
            html_.append('<ul>{}</ul>'.format(''.join('<li>{}</li>'.format(text(t)) for t in e[1])))
    css = CSS % {'rev': rev, 'font': '"DejaVu Sans", Arial, Helvetica, sans-serif', 'blau': HILFE, 'rot': MARKE}
    return ('<!DOCTYPE html><html lang="de"><head><meta charset="utf-8">'
            '<title>Kastenfalle Holzteile Schritt für Schritt</title><style>{}</style></head><body>{}</body>'
            '</html>'.format(css, '\n'.join(html_))), nr


def chrome_finden():
    for p in ('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
              '/Applications/Chromium.app/Contents/MacOS/Chromium',
              shutil.which('chromium'), shutil.which('chromium-browser'), shutil.which('google-chrome')):
        if p and os.path.exists(p):
            return p
    return None


def pdf_drucken(pfad_html, pfad_pdf):
    """HTML mit Chrome/Chromium headless als PDF drucken (Seitengröße aus @page)."""
    chrome = chrome_finden()
    if not chrome:
        raise SystemExit('Kein Chrome/Chromium gefunden: HTML im Browser öffnen und als PDF drucken '
                         '(Ränder: Standard, Kopf- und Fußzeilen aus).')
    subprocess.run([chrome, '--headless=new', '--disable-gpu', '--no-pdf-header-footer',
                    '--print-to-pdf=' + pfad_pdf, 'file://' + os.path.abspath(pfad_html)],
                   check=True, capture_output=True)
    return pfad_pdf


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--pdf', action='store_true', help='zusätzlich als PDF drucken (Chrome/Chromium)')
    args = ap.parse_args()
    kf = zs.skript_laden()
    zs.REVISION = kf.REVISION
    b, ev = zs.modell_aufzeichnen(kf)
    M = hb.masse(kf, b, ev)
    inhalt_html, n = seite(M, kf.REVISION)
    os.makedirs(zs.AUSGABE, exist_ok=True)
    pfad = os.path.join(zs.AUSGABE, DATEI + '.html')
    with open(pfad, 'w', encoding='utf-8') as f:
        f.write(inhalt_html)
    print('Kastenfalle Rev. {} · Holzteile Schritt für Schritt: {} Schritte, {} Bilder'.format(
        kf.REVISION, n, Bild.zaehler))
    print('->', pfad)
    if args.pdf:
        print('->', pdf_drucken(pfad, os.path.join(zs.AUSGABE, DATEI + '.pdf')))


if __name__ == '__main__':
    main()
