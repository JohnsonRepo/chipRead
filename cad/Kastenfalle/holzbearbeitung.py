"""Werkstattblätter für die Holzteile der Kastenfalle: Anleitung und Zeichnungen.

Die Zuschnitt-Zeichnung (zuschnitt.py) sagt, WAS an jedem Holzteil
gefertigt wird. Diese Blätter sagen, WIE: Reihenfolge, Einstellungen der
Oberfräse, Aufspannen, Schnitte durch die Nuten, Kanten, Versiegeln und eine
Prüfliste zum Ausfüllen. Alle Maße kommen wie beim Zuschnitt aus
Kastenfalle.py (ohne Fusion), die Blätter passen also immer zum Modell.

Ergebnis:  zuschnitt/Holzbearbeitung.html   (A4 quer, im Browser als PDF drucken,
                                              Ränder "keine", Maßstab 100 %)

Aufruf:    python3 holzbearbeitung.py   (nur Python 3, keine Pakete)
"""
import math
import os
import types

import zuschnitt as zs
from zuschnitt import (Svg, z, esc, umbrechen, textbreite, W, H_SEITE, RAND, DUENN, MITTEL, DICK,
                       SCHRIFT, SCHRIFTFELD_OBEN, FETT)

DATEI = 'Holzbearbeitung'
HOLZ = '#f4ead8'          # Holz (seit Rev. 42 Birke-Multiplex) in der Ansicht
NUT = '#c8c8c8'           # Nuten
EINBAU = '#dde5f0'        # Teile, die später dazukommen (nur zur Erklärung)
PC = '#e2f1f8'            # Polycarbonat
HILFE = '#1f5fa8'         # Leisten, Klötze, Hilfsbretter, Anschläge
MARKE = '#b3261e'         # Endmarken der Fräsermitte
GRAU = '#555'
G = 2.3                   # Texthöhe Fließtext
ZEILE = 1.4               # Zeilenabstand (× Texthöhe)
FRAESER = 6.0             # Nutfräser Ø (vorhanden 3/4/5/6)
ZUSTELLUNG_MAX = 3.0      # höchstens so tief je Durchgang
RITZ = 1.0                # erster Durchgang: saubere Kante im Deckfurnier (bis Rev. 41 Beschichtung)
ANSCHLAGBRETT_RAND = 8.0  # Anschlagbrett an Stirn- und Heckbrett endet so weit innerhalb von A
SCHRITTE = 'Holzteile_Schritt_fuer_Schritt.pdf'   # Anleitung Schritt für Schritt (holz_schritte.py)


# --- Maße aus dem Modell ---------------------------------------------------------

def masse(kf, b, ev):
    """Alle Maße der Blätter in mm. Prüft gegen die Zuschnitt-Zeichnung
    (platte()), dass Lage und Größe der Nuten so sind, wie die Blätter sie
    beschreiben. Ändert sich das Modell grundsätzlich, bricht das Skript ab,
    statt falsche Blätter zu schreiben."""
    M = types.SimpleNamespace()
    M.span, M.pc = ev('span_d'), ev('pg_d')
    M.nut_b, M.nut_t, M.nut_luft = ev('pg_d + nut_spiel'), ev('nut_t'), ev('nut_luft')
    M.s = ev('aussen_y - nut_y1')                       # Parallelanschlag bis Nutkante
    M.bn_b, M.bn_t = ev('bn_b'), ev('bn_t')
    M.stop = ev('aussen_y - bn_y')                      # Fräsermitte Spulennut ab Außenkante
    M.ende = M.stop - FRAESER / 2                       # rundes Ende
    # Spulennut aus mehreren Gängen nebeneinander (Rev. 36): Fräsermitten ab Vorderkante der Nut
    M.bn_n = int(round(M.bn_b / FRAESER))
    M.bn_gang = [FRAESER / 2 + k * (M.bn_b - FRAESER) / max(M.bn_n - 1, 1) for k in range(M.bn_n)]
    # Boden
    M.boden_L, M.boden_B = ev('x_hinten - x_vorn'), ev('2 * aussen_y')
    M.boden_sp0, M.boden_sp1 = ev('bn_x0 - x_vorn'), ev('bn_x1 - x_vorn')
    M.boden_spm = ev('ns_x - x_vorn')
    M.boden_gang = [M.boden_sp0 + g for g in M.bn_gang]
    M.stirn_innen = ev('-x_vorn')                       # Innenseite Stirnbrett ab Vorderkante Boden
    M.stirn_aussen = ev('-x_vorn - span_d')
    M.heck_innen, M.heck_aussen = ev('innen_l - x_vorn'), ev('innen_l + span_d - x_vorn')
    # Oberholme
    M.holm_L, M.holm_B = ev('innen_l'), ev('aussen_y - holm_y0')
    M.holm_sp0, M.holm_sp1, M.holm_spm = ev('bn_x0'), ev('bn_x1'), ev('ns_x')
    M.holm_gang = [M.holm_sp0 + g for g in M.bn_gang]
    M.paar_B = 2 * M.holm_B
    M.paar_stop = M.paar_B - M.stop
    # Stirn- und Heckbrett
    M.brett_B, M.brett_H = ev('2 * aussen_y'), ev('portal_h')
    M.oeff_b, M.oeff_h = ev('oeffnung_b'), ev('oeffnung_h')
    M.oeff_x0, M.oeff_x1 = ev('aussen_y - oeffnung_b / 2'), ev('aussen_y + oeffnung_b / 2')
    M.sw_ende = ev('sw_z1 + nut_luft')                  # Seitenwandnut bis (Fräsermitte)
    M.sw_oben = ev('sw_z1')                             # Oberkante Seitenwand
    M.dn_z0, M.dn_z1 = ev('dach_z0 - nut_spiel / 2'), ev('dach_nut_z1')
    M.dn_m = (M.dn_z0 + M.dn_z1) / 2
    M.dn_von, M.dn_bis = ev('aussen_y - dl_falz_y'), ev('aussen_y + dl_falz_y')
    M.dach_z0, M.dach_z1 = ev('dach_z0'), ev('dach_oben')
    M.dach_einzug = ev('aussen_y - dach_y')
    M.holm_z0, M.holm_z1 = ev('holm_z0'), ev('innen_h')
    M.riegel_z = ev('stift_z')
    # Dachleisten
    M.dl_L, M.dl_B = ev('dl_l'), ev('aussen_y - dl_y0')
    M.falz_b, M.falz_h = ev('dl_falz_y - dl_y0'), ev('dach_nut_z1 - innen_h')
    M.dl_luecke = ev('dl_luecke')
    # Wickelbrett
    M.wb_b, M.wb_h = kf.wickelbrett(b)          # seit Rev. 37 ein Rechteck
    # Einbau (nur zur Erklärung in den Schnitten), ab Außenkante bzw. Bodenoberseite
    M.sw_u0, M.sw_u1 = ev('aussen_y - pg_aussen'), ev('aussen_y - pg_aussen + pg_d')
    M.sw_unten = ev('-sw_rand')
    M.sr_u0, M.sr_u1 = ev('aussen_y - sr_y'), ev('aussen_y - sr_iy')
    M.sr_fu = ev('aussen_y - sr_fy')                    # Füllstück ab hier (Fallenraum)
    M.sr_z0, M.sr_ui, M.sr_fz0 = ev('sr_z0'), ev('sr_ui'), ev('sr_fz0')
    M.sr_z1, M.sr_fz1 = ev('sr_z1'), ev('sr_fz1')
    M.sr_spiel = (M.bn_b - ev('sr_x1 - sr_x0')) / 2     # Rahmen in der Spulennut, je Seite
    M.hoehe_nutgrund = ev('bn_t + holm_z0 + bn_t')
    M.hoehe_rahmen = ev('sr_z1 - sr_z0')

    # Gegen die Zuschnitt-Zeichnung prüfen
    def flaechen(teil, X, Y):
        L, H, d, lo, fl, ka, ri = zs.platte(b, teil, X, Y)
        return L, H, d, lo, {f.name: f for f in fl}

    L, H, d, lo, fl = flaechen('Boden', '+x', '+y')
    f = fl['Spulennut_Boden']
    assert (L, H, d) == (M.boden_L, M.boden_B, M.span)
    assert (f.X0, f.X1, f.Y0, f.Y1, f.tiefe) == (M.boden_sp0, M.boden_sp1, M.stop, M.boden_B - M.stop, M.bn_t)
    for n in ('Nut_Boden_rechts', 'Nut_Boden_links'):
        assert fl[n].tiefe == M.nut_t and fl[n].X0 == 0 and fl[n].X1 == L
    assert (fl['Nut_Boden_rechts'].Y0, fl['Nut_Boden_rechts'].Y1) == (M.s, M.s + M.nut_b)
    assert (fl['Nut_Boden_links'].Y0, fl['Nut_Boden_links'].Y1) == (H - M.s - M.nut_b, H - M.s)
    M.boden_loecher = sorted((h.X, h.Y, h.d) for h in lo if not h.einbau)
    assert len(M.boden_loecher) == 4

    L, H, d, lo, fl = flaechen('Oberholm_links', '+x', '-y')
    assert (L, H) == (M.holm_L, M.holm_B)
    f = fl['Spulennut_Oberholm_links']
    assert (f.X0, f.X1, f.Y0, f.Y1, f.tiefe) == (M.holm_sp0, M.holm_sp1, M.stop, M.holm_B, M.bn_t)
    assert (fl['Nut_Oberholm_links'].Y0, fl['Nut_Oberholm_links'].Y1) == (M.s, M.s + M.nut_b)
    L, H, d, lo, fl = flaechen('Oberholm_rechts', '+x', '+y')        # gespiegelt gegen links
    f = fl['Spulennut_Oberholm_rechts']
    assert (f.X0, f.X1, f.Y0, f.Y1) == (M.holm_sp0, M.holm_sp1, M.stop, M.holm_B)

    for brett in ('Stirnbrett', 'Heckbrett'):
        L, H, d, lo, fl = flaechen(brett, '+y', '+z')
        assert (L, H) == (M.brett_B, M.brett_H)
        o = fl[brett + '_Oeffnung']
        assert (o.X0, o.X1, o.Y0, o.Y1) == (M.oeff_x0, M.oeff_x1, 0, M.oeff_h)
        for seite in ('links', 'rechts'):
            n = fl['Nut_{}_{}'.format(brett, seite)]
            assert n.tiefe == M.nut_t and n.Y0 == 0 and n.Y1 == M.sw_ende
            assert (n.X0, n.X1) in ((M.s, M.s + M.nut_b), (L - M.s - M.nut_b, L - M.s))
        n = fl['Nut_{}_Dach'.format(brett)]
        assert (n.X0, n.X1, n.Y0, n.Y1, n.tiefe) == (M.dn_von, M.dn_bis, M.dn_z0, M.dn_z1, M.nut_t)
        if brett == 'Heckbrett':
            M.steck = sorted((h.X, h.Y, h.d, h.tiefe) for h in lo if not h.einbau)

    L, H, d, lo, fl = flaechen('Dachleiste_links_vorn', '+x', '-y')
    assert (L, H) == (M.dl_L, M.dl_B)
    f = fl['Falz_Dachleiste_links_vorn']
    assert (f.Y0, f.Y1, f.tiefe) == (M.dl_B - M.falz_b, M.dl_B, M.falz_h)
    M.dl_loecher = sorted(h.X for h in lo)
    M.dl_loch_y = lo[0].Y
    M.dl_loch_d = lo[0].d
    assert all(h.Y == M.dl_loch_y for h in lo)
    M.loch_d = M.boden_loecher[0][2]

    # Gestoppte Enden: das runde Ende (Fräsermitte + Radius) darf nichts anderes anschneiden
    r = FRAESER / 2
    assert M.sw_ende + r < M.dn_z0 - 3, 'Seitenwandnut läuft in die Dachnut'
    assert M.dn_von - r > 10, 'Dachnut zu nah an der Seitenkante'
    # Spulennut: seit Rev. 42 (Seitenwandnut wie gefräst 13 mm weiter außen) bleiben 6,5 mm Holz vor der
    # Außenkante, Rev. 41 9 mm, bis Rev. 40 20,5 (Birke-Multiplex hält das)
    assert M.ende >= 6, 'Spulennut zu nah an der Außenkante'
    assert M.nut_b == FRAESER and abs(M.bn_b - M.bn_n * FRAESER) < 1e-6 and M.bn_n >= 1
    assert abs(ev('bn_fraeser') - FRAESER) < 1e-6
    return M


def zustellungen(tiefe):
    """Tiefen der Durchgänge: erst RITZ, dann höchstens ZUSTELLUNG_MAX je Durchgang."""
    t = [RITZ]
    while t[-1] + ZUSTELLUNG_MAX < tiefe - 1e-6:
        t.append(t[-1] + ZUSTELLUNG_MAX)
    t.append(tiefe)
    return t


def zust_text(tiefe):
    return ' – '.join(z(v) for v in zustellungen(tiefe))


FALZ_UEBER = 0.5          # Falz: letzter Durchgang reicht so weit über die Fuge


def falz_bahnen(M):
    """Falz der Dachleisten: zwei Leisten liegen mit den Innenkanten aneinander,
    die Falze in der Mitte des Paars. So steht die Fräse immer auf beiden
    Leisten und kann nicht kippen (bis 14.12.2026 lagen die Außenkanten
    aneinander, der Falz am Rand des Paars, die Fräse hing beim letzten
    Durchgang halb in der Luft). Abstand Parallelanschlag (Außenkante einer
    Leiste) bis zur nahen Schneide je Durchgang: der erste macht die Schulter,
    die weiteren überlappen 0,5 mm, der letzte reicht FALZ_UEBER über die Fuge
    in den Falz der anderen Leiste. Gilt für beide Leisten des Paars."""
    s0 = M.dl_B - M.falz_b
    bahnen = [s0]
    while bahnen[-1] + FRAESER < M.dl_B + FALZ_UEBER - 1e-6:
        bahnen.append(min(bahnen[-1] + FRAESER - 0.5, M.dl_B + FALZ_UEBER - FRAESER))
    assert bahnen[-1] + FRAESER <= M.dl_B + M.falz_b, 'Falz: Durchgang schneidet in die andere Leiste'
    return bahnen


def falz_paar(svg, M, x0, ys, m, nummern=True, anschlag_text=True):
    """Schnitt durch ein Paar Dachleisten beim Falzen: Unterseiten oben,
    Innenkanten aneinander. x0: Außenkante von Leiste 1 (links), ys:
    Unterseite (oben beim Fräsen), m: Maßstab. Durchgänge 1..n mit dem
    Anschlag an Leiste 1, n+1..2n an Leiste 2. Gibt U, Z zurück."""
    B, fb, fh = M.dl_B, M.falz_b, M.falz_h
    U = lambda u: x0 + u * m             # noqa: E731  u ab Außenkante Leiste 1
    Z = lambda zz: ys - zz * m           # noqa: E731
    for u0, vz in ((0.0, 1), (2 * B, -1)):
        pts = [(u0, 0), (u0 + vz * (B - fb), 0), (u0 + vz * (B - fb), -fh), (u0 + vz * B, -fh),
               (u0 + vz * B, -M.span), (u0, -M.span)]
        flaeche(svg, [(U(u), Z(zz)) for u, zz in pts])
    bahnen = falz_bahnen(M)
    n = len(bahnen)
    links = [(sb, sb + FRAESER) for sb in bahnen]
    rechts = [(2 * B - hi, 2 * B - lo) for lo, hi in links]
    for lo, hi in links + rechts:
        svg.rechteck(U(lo), Z(0), FRAESER * m, fh * m, w=MITTEL, farbe=MARKE, strich='1 0.6')
    if nummern:
        for k, (lo, hi) in enumerate(links):
            a = max(lo, links[k - 1][1]) if k else lo          # Bereich, den nur dieser Durchgang fräst
            e = min(hi, links[k + 1][0]) if k + 1 < n else hi
            for u, nr in (((a + e) / 2, k + 1), (2 * B - (a + e) / 2, n + k + 1)):
                nummer(svg, U(u), Z(-fh / 2), nr, farbe=MARKE)
    for x in (U(0) - 4.5, U(2 * B)):                       # Parallelanschlag links bzw. rechts
        svg.rechteck(x, Z(4), 4.5, 17 * m, w=MITTEL, fuellung='#d6e3f3', farbe=HILFE)
    if anschlag_text:
        svg.text(U(0), Z(4) - 1.2, 'Anschlag {}–{}'.format(1, n), groesse=1.9, anker='end', farbe=HILFE)
        svg.text(U(2 * B), Z(4) - 1.2, 'Anschlag {}–{}'.format(n + 1, 2 * n), groesse=1.9, farbe=HILFE)
    return U, Z


# --- Zeichenhilfen ---------------------------------------------------------------

def muster(svg, n):
    """Schraffur für geschnittenes Holz, je Blatt eine eigene id."""
    svg.muster = 'schraffur{}'.format(n)
    svg.t.insert(0, '<defs><pattern id="{}" patternUnits="userSpaceOnUse" width="1.4" height="1.4" '
                    'patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="1.4" stroke="#8a6d3b" '
                    'stroke-width="0.16"/></pattern></defs>'.format(svg.muster))


def flaeche(svg, punkte, fuellung=HOLZ, schraffur=True, w=DICK, farbe='#000'):
    svg.pfad(punkte + [punkte[0]], w=0.01, farbe='none', fuellung=fuellung)
    if schraffur:
        svg.pfad(punkte + [punkte[0]], w=0.01, farbe='none', fuellung='url(#{})'.format(svg.muster))
    if w:
        svg.pfad(punkte + [punkte[0]], w=w, farbe=farbe)


def roh(svg, text):
    svg.t.append(text)


def bogen(cx, cy, r, a0, a1, n=12):
    """Punkte auf einem Kreisbogen, Winkel in Grad (Papier: y nach unten)."""
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


def langloch(svg, xa, ya, xb, yb, breite, rund_a=True, rund_b=True, **kw):
    """Nut mit runden Enden zwischen den Bahnpunkten der Fräsermitte a und b (Papier)."""
    dx, dy = xb - xa, yb - ya
    n = math.hypot(dx, dy)
    ux, uy = dx / n, dy / n
    r = breite / 2
    wa = math.degrees(math.atan2(uy, ux))
    pts = []
    if rund_b:
        pts += bogen(xb, yb, r, wa - 90, wa + 90)
    else:
        pts += [(xb + uy * r, yb - ux * r), (xb - uy * r, yb + ux * r)]
    if rund_a:
        pts += bogen(xa, ya, r, wa + 90, wa + 270)
    else:
        pts += [(xa - uy * r, ya + ux * r), (xa + uy * r, ya - ux * r)]
    flaeche(svg, pts, schraffur=False, **kw)


def pfeil_linie(svg, x0, y0, x1, y1, w=MITTEL, farbe='#000'):
    svg.linie(x0, y0, x1, y1, w=w, farbe=farbe)
    svg.pfeil(x1, y1, x1 - x0, y1 - y0)


def mass_h(svg, xa, xb, y, text, ya=None, yb=None, oben=True, g=2.3):
    """Waagerechtes Maß bei Papier-y; Hilfslinien von ya bzw. yb."""
    for x, y0 in ((xa, ya), (xb, yb)):
        if y0 is not None:
            vz = 1 if y > y0 else -1
            svg.linie(x, y0 + vz * 0.8, x, y + vz * 1.5)
    svg.linie(xa, y, xb, y)
    breite = textbreite(text, g)
    if abs(xb - xa) >= breite + 6:
        svg.pfeil(xa, y, xa - xb, 0)
        svg.pfeil(xb, y, xb - xa, 0)
        svg.text((xa + xb) / 2, y - 0.8 if oben else y + g + 0.4, text, groesse=g, anker='middle')
    else:                                   # eng: Pfeile von außen, Text rechts daneben
        lo, hi = min(xa, xb), max(xa, xb)
        svg.linie(lo - 4, y, lo, y)
        svg.linie(hi, y, hi + 4 + breite + 1, y)
        svg.pfeil(lo, y, 1, 0)
        svg.pfeil(hi, y, -1, 0)
        svg.text(hi + 4.5, y - 0.8, text, groesse=g)


def mass_v(svg, x, ya, yb, text, xa=None, xb=None, g=2.3, rechts=False):
    """Senkrechtes Maß bei Papier-x; Hilfslinien von xa bzw. xb."""
    for y, x0 in ((ya, xa), (yb, xb)):
        if x0 is not None:
            vz = 1 if x > x0 else -1
            svg.linie(x0 + vz * 0.8, y, x + vz * 1.5, y)
    svg.linie(x, ya, x, yb)
    breite = textbreite(text, g)
    if abs(yb - ya) >= breite + 6:
        svg.pfeil(x, ya, 0, ya - yb)
        svg.pfeil(x, yb, 0, yb - ya)
        if rechts:
            svg.text(x + 0.8 + g, (ya + yb) / 2, text, groesse=g, anker='middle', drehung=-90)
        else:
            svg.text(x - 0.8, (ya + yb) / 2, text, groesse=g, anker='middle', drehung=-90)
    else:
        lo, hi = min(ya, yb), max(ya, yb)
        svg.linie(x, lo - 4, x, lo)
        svg.linie(x, hi, x, hi + 4)
        svg.pfeil(x, lo, 0, 1)
        svg.pfeil(x, hi, 0, -1)
        if rechts:
            svg.text(x + 1.2, hi + 3.2, text, groesse=g)
        else:
            svg.text(x - 1.2, hi + 3.2, text, groesse=g, anker='end')


def hinweis(svg, xt, yt, x, y, text, g=2.1, anker='start', farbe='#000'):
    """Bezugslinie vom Text (xt, yt) zum Punkt (x, y), Punkt am Ende."""
    svg.linie(xt, yt, x, y, w=DUENN, farbe=farbe)
    svg.kreis(x, y, 0.35, w=0.01, fuellung=farbe, farbe=farbe)
    zeilen = text.split('\n')
    dy = -0.8 if yt <= y else g + 0.2
    if len(zeilen) > 1 and yt <= y:
        dy -= (len(zeilen) - 1) * g * 1.25
    for k, t in enumerate(zeilen):
        svg.text(xt, yt + dy + k * g * 1.25, t, groesse=g, anker=anker, farbe=farbe)


def text_weiss(svg, x, y, text, g=2.0, farbe='#000', anker='start'):
    """Text mit weißem Hintergrund (über Schraffur)."""
    b = textbreite(text, g)
    x0 = x if anker == 'start' else (x - b if anker == 'end' else x - b / 2)
    svg.rechteck(x0 - 0.4, y - g * 0.85, b + 0.8, g * 1.1, w=0, fuellung='#fff')
    svg.text(x, y, text, groesse=g, anker=anker, farbe=farbe)


def nummer(svg, x, y, n, farbe=HILFE):
    svg.kreis(x, y, 2.3, w=MITTEL, fuellung='#fff', farbe=farbe)
    svg.text(x, y + 1.0, str(n), groesse=2.8, anker='middle', fett=True, farbe=farbe)


def kreuz(svg, x, y, r=1.6, farbe=MARKE, w=MITTEL):
    svg.linie(x - r, y, x + r, y, w=w, farbe=farbe)
    svg.linie(x, y - r, x, y + r, w=w, farbe=farbe)


def mittellinie(svg, x0, y0, x1, y1, farbe='#000'):
    svg.linie(x0, y0, x1, y1, w=DUENN, farbe=farbe, strich='4 0.8 0.8 0.8')


def bruch_v(svg, x, y0, y1):
    """Senkrechte Bruchlinie (Zickzack in der Mitte)."""
    m = (y0 + y1) / 2
    svg.pfad([(x, y0), (x, m - 2), (x + 1.2, m - 1), (x - 1.2, m + 1), (x, m + 2), (x, y1)], w=DUENN)


def bruch_h(svg, y, x0, x1):
    m = (x0 + x1) / 2
    svg.pfad([(x0, y), (m - 2, y), (m - 1, y - 1.2), (m + 1, y + 1.2), (m + 2, y), (x1, y)], w=DUENN)


def titel(svg, x, y, text, g=3.2):
    svg.text(x, y, text, groesse=g, fett=True)
    return y + g * 1.6


def untertitel(svg, x, y, text, g=2.1):
    svg.text(x, y, text, groesse=g, farbe=GRAU, kursiv=True)
    return y + g * 1.5


def text_mit_kopf(svg, x, y, breite, kopf, rest, g=G, farbe='#000'):
    """Absatz mit fettem Anfang, umgebrochen. Gibt das neue y zurück."""
    woerter = [(w, True) for w in (kopf or '').split()] + [(w, False) for w in (rest or '').split()]
    zeilen, akt, b = [], [], 0.0
    for w, f in woerter:
        wb = textbreite(w, g) * (FETT if f else 1.0)
        sp = textbreite(' ', g) if akt else 0.0
        if akt and b + sp + wb > breite:
            zeilen.append(akt)
            akt, b, sp = [], 0.0, 0.0
        akt.append((w, f))
        b += sp + wb
    if akt:
        zeilen.append(akt)
    for zl in zeilen:
        teile, fett_jetzt, puffer = [], None, []
        for w, f in zl:
            if f != fett_jetzt and puffer:
                teile.append((' '.join(puffer), fett_jetzt))
                puffer = []
            fett_jetzt = f
            puffer.append(w)
        teile.append((' '.join(puffer), fett_jetzt))
        inhalt = ''
        for k, (t, f) in enumerate(teile):
            t = (' ' if k else '') + esc(t)
            inhalt += '<tspan font-weight="bold">{}</tspan>'.format(t) if f else t
        roh(svg, '<text x="{:.3f}" y="{:.3f}" font-size="{}" fill="{}" {}>{}</text>'.format(
            x, y, g, farbe, SCHRIFT, inhalt))
        y += g * ZEILE
    return y


def liste(svg, x, y, breite, eintraege, g=G, nummern=False, start=1, abstand=0.8, farbe='#000'):
    """Aufzählung. Eintrag: Text oder (fetter Kopf, Text)."""
    einzug = 4.6 if nummern else 3.0
    for k, e in enumerate(eintraege):
        kopf, rest = e if isinstance(e, tuple) else (None, e)
        marke = '{}.'.format(start + k) if nummern else '–'
        svg.text(x, y, marke, groesse=g, fett=nummern, farbe=farbe)
        y = text_mit_kopf(svg, x + einzug, y, breite - einzug, kopf, rest, g=g, farbe=farbe) + abstand
    return y


def tabelle(svg, x, y, spalten, zeilen, g=2.1, kopf_g=2.1, hoehe_min=0.0, fuellung_kopf='#e8e8e8'):
    """Tabelle mit umgebrochenen Zellen. spalten: [(Titel, Breite)]. Gibt das neue y zurück."""
    xs = [x]
    for _, b_ in spalten:
        xs.append(xs[-1] + b_)
    pad = 1.2

    def zeile(werte, fett, fuellung):
        nonlocal y
        umbr = [umbrechen(str(w), b_ - 2 * pad - (0.6 if fett else 0), g * (FETT if fett else 1))
                for w, (_, b_) in zip(werte, spalten)]
        n = max(len(u) for u in umbr) or 1
        h = max(n * g * 1.32 + 1.6, hoehe_min)
        svg.rechteck(x, y, xs[-1] - x, h, w=DUENN, fuellung=fuellung)
        for xx in xs[1:-1]:
            svg.linie(xx, y, xx, y + h, w=DUENN)
        for u, xx in zip(umbr, xs):
            for k, t in enumerate(u):
                svg.text(xx + pad, y + 1.0 + g * 0.92 + k * g * 1.32, t, groesse=g, fett=fett)
        y += h

    zeile([t for t, _ in spalten], True, fuellung_kopf)
    for werte in zeilen:
        zeile(werte, False, '#fff')
    return y


class Ansicht:
    """Modell-mm -> Papier-mm. (x0, y0) = Papierlage des Nullpunkts, m = Maßstab,
    Y zeigt auf dem Papier nach oben."""

    def __init__(self, x0, y0, m):
        self.x0, self.y0, self.m = x0, y0, m

    def x(self, X):
        return self.x0 + X * self.m

    def y(self, Y):
        return self.y0 - Y * self.m

    def p(self, X, Y):
        return (self.x(X), self.y(Y))

    def rechteck(self, svg, X0, X1, Y0, Y1, **kw):
        svg.rechteck(self.x(min(X0, X1)), self.y(max(Y0, Y1)), abs(X1 - X0) * self.m,
                     abs(Y1 - Y0) * self.m, **kw)

    def poly(self, punkte):
        return [self.p(X, Y) for X, Y in punkte]


def neues_blatt(n):
    svg = Svg()
    muster(svg, n)
    zs.rahmen(svg)
    return svg


def kopf_blatt(svg, titel_, unter):
    x, y = RAND + 4, RAND + 7
    svg.text(x, y, titel_, groesse=4.2, fett=True)
    svg.text(x + textbreite(titel_, 4.2) * FETT + 4, y, unter, groesse=2.4, farbe=GRAU)


def schriftfeld(svg, blatt_titel, zeilen, blatt, n_blatt):
    zs.schriftfeld(svg, [('Kastenfalle · Holzteile bearbeiten', True), (blatt_titel, True)] +
                   [(t, False) for t in zeilen], blatt, n_blatt)


def pruefe_platz(y, grenze, wo):
    if y > grenze + 0.01:
        raise ValueError('{}: Text läuft über ({:.1f} > {:.1f} mm)'.format(wo, y, grenze))


# --- Blatt 1: Übersicht ------------------------------------------------------------

def blatt_uebersicht(M, n, N):
    svg = neues_blatt(n)
    x, y = RAND + 4, RAND + 10
    svg.text(x, y, 'Holzteile der Kastenfalle bearbeiten', groesse=5.2, fett=True)
    y += 6
    svg.text(x, y, 'Werkstattzeichnungen für die Holzteile (Birke-Multiplex). Maße in mm. Was an jedem Teil '
             'gefertigt wird, steht in Zuschnitt_Holz.pdf, hier steht, wie.', groesse=2.5, farbe=GRAU)
    y += 4.2
    svg.text(x, y, 'Jeder Handgriff der Reihe nach, mit Feldern für die Messwerte: {}.'.format(SCHRITTE),
             groesse=2.5, farbe=GRAU)
    y0 = y + 8
    # linke Spalte: Arbeitsfolge
    xl, bl = x, 146
    y = titel(svg, xl, y0, 'Arbeitsfolge')
    folge_ = [
        ('Messen.', 'Dicke der Holzplatten (Soll {}) und des Polycarbonats (Soll {}). Weicht das Holz '
         'mehr als 0,5 mm ab, zuerst das Modell anpassen (span_d) und alle Zeichnungen neu erzeugen: '
         'Stirn- und Heckbrett stehen auf dem Boden, viele Maße hängen an der Dicke.'.format(z(M.span), z(M.pc))),
        ('Zuschneiden', 'nach der Teileliste, rechtwinklig (Diagonalen gleich). Die zwei Oberholme und die '
         'vier Dachleisten jeweils zusammen ablängen, damit sie gleich lang sind. Bezugskanten anzeichnen '
         '(rechts).'),
        ('Oberfräse einrichten', '(Blatt 2): Maß a messen, Probenut in einem Rest, Breite mit einem Stück '
         'Polycarbonat prüfen.'),
        ('Alle Seitenwandnuten', 'mit einer Einstellung, Parallelanschlag s = {}: Boden, Oberholme, '
         'Stirn- und Heckbrett (Blätter 3 bis 5). Ist der Boden schon gefräst (Stand 18.12.2026): s an seiner '
         'Nut abnehmen, nicht neu messen (Blatt 2).'.format(z(M.s))),
        ('Dachnuten', 'in Stirn- und Heckbrett, an einer Leiste (Blatt 5).'),
        ('Spulennuten', 'für die Napfspule: erst im Boden, dann in beiden Oberholmen in einem Zug '
         '(Blätter 3 und 4). Nachmessen und eintragen, bevor der Wickelrahmen gedruckt wird.'),
        ('Türöffnungen', 'in Stirn- und Heckbrett sägen, erst nach den Nuten (Blatt 5).'),
        ('Dachleisten', '(Falz, Löcher), Löcher im Boden, Wickelbrett (Blätter 3 und 6).'),
        ('Kanten brechen, versiegeln, nachmessen', '(Blätter 7 und 8). Messwerte in die Prüfliste, '
         'Abweichungen in docs/06 eintragen.'),
    ]
    y = liste(svg, xl, y, bl, folge_, nummern=True, abstand=1.0)
    y += 1.5
    y = titel(svg, xl, y, 'Erst beim Zusammenbau bohren (docs/07, Montage)', g=2.8)
    y = liste(svg, xl, y, bl, [
        'Vorbohrungen Ø 2,5 in die Unterkante von Stirn- und Heckbrett, durch die Löcher im Boden.',
        'Riegelbohrung Ø 5,5 im Stirnbrett, durch die Stiftführung des Magnethalters.',
        'Sacklöcher Ø 5,5 × 8 für die Steckbolzen im Heckbrett, durch die hintere Führung.',
        'Schraublöcher der Führungen und Dachleisten in Brett bzw. Oberholm: durch die Teile vorbohren.',
    ], g=2.2, abstand=0.4)
    pruefe_platz(y, H_SEITE - RAND - 2, 'Übersicht links')

    # rechte Spalte: Teile, Werkzeug, Sicherheit, Bezugskanten
    xr, br = 166, W - RAND - 4 - 166
    y = titel(svg, xr, y0, 'Teile (Birke-Multiplex {})'.format(z(M.span)))
    teile = [
        ('Boden', '1', '{} × {}'.format(z(M.boden_L), z(M.boden_B)), '3'),
        ('Stirnbrett', '1', '{} × {}'.format(z(M.brett_B), z(M.brett_H)), '5'),
        ('Heckbrett', '1', '{} × {}'.format(z(M.brett_B), z(M.brett_H)), '5'),
        ('Oberholm links und rechts (spiegelbildlich)', '2', '{} × {}'.format(z(M.holm_L), z(M.holm_B)), '4'),
        ('Dachleiste', '4', '{} × {}'.format(z(M.dl_L), z(M.dl_B)), '6'),
        ('Wickelbrett (Hilfsteil, Rest)', '1', '{} × {}'.format(z(M.wb_b), z(M.wb_h)), '6'),
    ]
    y = tabelle(svg, xr, y - 2.5, [('Teil', 58), ('Stück', 11), ('Maß', 26), ('Blatt', 12)], teile, g=2.15)
    y += 5
    y = titel(svg, xr, y, 'Werkzeug', g=2.8)
    y = liste(svg, xr, y, br, [
        ('Oberfräse', 'mit Parallelanschlag und Tiefenanschlag, Nutfräser Ø {} HM, Schneide '
         'mindestens {} lang.'.format(z(FRAESER), z(math.ceil(M.bn_t + 0.5)))),
        ('Gerade Leiste', 'ca. 1 m (Alu-Profil oder Plattenkante), 2 Anschlagklötze, 2 Hilfsbretter '
         '(Reste {}, ca. 400 × 120), Anschlagbrett (Rest {} × ca. 200, eine Kante gerade), 6 Zwingen, '
         'Teppichklebeband.'.format(z(M.span), z(M.brett_B - 2 * ANSCHLAGBRETT_RAND))),
        ('Stichsäge', 'mit Blatt für Laminat (Abwärtszahnung), Bohrmaschine, Bohrer Ø {} und Ø 10, '
         'Kegelsenker.'.format(z(M.loch_d))),
        ('Messschieber', 'mit Tiefenmaß, Stahllineal, Anschlagwinkel, Schleifklotz Körnung 120.'),
        ('Optional', 'Tischkreissäge für die durchgehenden Nuten und den Falz.'),
    ], g=2.15, abstand=0.4)
    y += 1.5
    y = titel(svg, xr, y, 'Sicherheit', g=2.8)
    y = liste(svg, xr, y, br, [
        'Schutzbrille, Gehörschutz, FFP2-Maske und Absaugung: Holzstaub ist schädlich.',
        'Werkstück immer festspannen. Anschläge nur mit gezogenem Netzstecker einrichten.',
    ], g=2.15, abstand=0.4)
    y += 1.5
    y = titel(svg, xr, y, 'Bezugskanten mit Bleistift anzeichnen', g=2.8)
    y = liste(svg, xr, y, br, [
        ('A', 'Außenkante: Boden beide Längskanten, Oberholme, Stirn- und Heckbrett beide Seitenkanten.'),
        ('V', 'Vorderkante (zur Tür vorn): Boden, beide Oberholme. Unsymmetrisch, nie verwechseln.'),
        ('U / I', 'Unterkante und Innenseite: Stirn- und Heckbrett.'),
    ], g=2.15, abstand=0.4)
    pruefe_platz(y, SCHRIFTFELD_OBEN - 2, 'Übersicht rechts')
    schriftfeld(svg, 'Übersicht und Arbeitsfolge',
                ['Birke-Multiplex {} mm'.format(z(M.span)),
                 'Erzeugt mit holzbearbeitung.py aus Kastenfalle.py', 'Maße in mm'], n, N)
    return svg.svg()


# --- Blatt 2: Oberfräse einrichten -----------------------------------------------------

def blatt_fraese(M, n, N):
    svg = neues_blatt(n)
    kopf_blatt(svg, 'Oberfräse einrichten', 'Parallelanschlag, Leiste, Zustellung')

    # Bild A: Parallelanschlag im Schnitt, 2:1
    m = 2.0
    xe, ys = 116.0, 60.0                 # Werkstückkante, Oberfläche
    U = lambda u: xe - u * m             # noqa: E731
    Z = lambda zz: ys - zz * m           # noqa: E731
    svg.text(RAND + 4, 27, 'A  Seitenwandnut mit dem Parallelanschlag (Schnitt 2:1, Blick in Vorschubrichtung)',
             groesse=2.5, fett=True)
    u_max = 44.0
    flaeche(svg, [(U(0), Z(0)), (U(M.s), Z(0)), (U(M.s), Z(-M.nut_t)), (U(M.s + M.nut_b), Z(-M.nut_t)),
                  (U(M.s + M.nut_b), Z(0)), (U(u_max), Z(0)), (U(u_max), Z(-M.span)), (U(0), Z(-M.span))])
    bruch_v(svg, U(u_max), Z(0) - 1, Z(-M.span) + 1)
    # Grundplatte, Anschlag, Fräser
    svg.rechteck(U(u_max - 2), Z(5), (u_max - 2 + 7) * m, 5 * m, w=MITTEL, fuellung='#eee')
    svg.rechteck(U(0), Z(5), 6 * m, (5 + 13) * m, w=MITTEL, fuellung='#d6e3f3', farbe=HILFE)
    svg.rechteck(U(M.s + M.nut_b), Z(10), M.nut_b * m, (10 + M.nut_t) * m, w=MITTEL, fuellung='#bbb')
    for t in zustellungen(M.nut_t)[:-1]:
        svg.linie(U(M.s + M.nut_b), Z(-t), U(M.s), Z(-t), w=MITTEL, farbe=MARKE, strich='1 0.6')
    for t in zustellungen(M.nut_t):
        text_weiss(svg, U(M.s) + 1.2, Z(-t) + 0.75, z(t), g=2.0, farbe=MARKE)
    text_weiss(svg, U(M.s) + 1.2, Z(-M.nut_t) + 4.6, 'Tiefen der Durchgänge, Nut {} tief'.format(z(M.nut_t)),
               g=2.0, farbe=MARKE)
    # Vorschub in die Blattebene
    cx, cy = U(M.s + M.nut_b / 2), Z(10) - 3.5
    svg.kreis(cx, cy, 1.8, w=MITTEL)
    svg.linie(cx - 1.2, cy - 1.2, cx + 1.2, cy + 1.2, w=MITTEL)
    svg.linie(cx - 1.2, cy + 1.2, cx + 1.2, cy - 1.2, w=MITTEL)
    svg.text(cx + 3, cy + 0.8, 'Vorschub in die Blattebene', groesse=2.0)
    hinweis(svg, U(-9), Z(8), U(-3), Z(3), 'Parallelanschlag,\nrechts in Vorschubrichtung',
            anker='end', farbe=HILFE)
    hinweis(svg, U(20), Z(8), U(18), Z(2.5), 'Grundplatte')
    hinweis(svg, U(u_max), Z(8), U(M.s + M.nut_b - 1), Z(6), 'Nutfräser Ø {}'.format(z(FRAESER)))
    svg.text(U(0) + 1.5, Z(-M.span) - 1, 'A', groesse=2.6, fett=True)
    yb = Z(-M.span) + 6
    mass_h(svg, U(0), U(M.s), yb, 's = {}'.format(z(M.s)), ya=Z(-M.span), yb=Z(-M.nut_t))
    mass_h(svg, U(M.s), U(M.s + M.nut_b), yb, z(M.nut_b), yb=Z(-M.nut_t))

    # Bild B: Leiste und Anschlagklötze, Draufsicht, unmaßstäblich
    yB = 112.0
    svg.text(RAND + 4, yB, 'B  Gestoppte Nut an der Leiste (Draufsicht, unmaßstäblich)', groesse=2.5, fett=True)
    wx0, wx1, wy0, wy1 = 40.0, 118.0, yB + 18, yB + 68
    xm, ya_, yb_ = 80.0, wy1 - 8, wy0 + 8      # Nutmitte, Start (unten) und Ende (oben)
    R = 11.0
    svg.rechteck(wx0, wy0, wx1 - wx0, wy1 - wy0, w=DICK, fuellung=HOLZ)
    for yy0, yy1 in ((wy0 - 13, wy0), (wy1, wy1 + 13)):
        svg.rechteck(wx0, yy0, wx1 - wx0, yy1 - yy0, w=DUENN, fuellung='#fff', farbe=HILFE, strich='1.5 0.8')
    svg.text(wx1 - 2, wy0 - 3, 'Hilfsbrett', groesse=2.0, anker='end', farbe=HILFE)
    svg.text(wx1 - 2, wy1 + 11, 'Hilfsbrett', groesse=2.0, anker='end', farbe=HILFE)
    langloch(svg, xm, ya_, xm, yb_, 6, fuellung=NUT, w=MITTEL)
    mittellinie(svg, xm, wy0 - 14, xm, wy1 + 14)
    for yy in (ya_, yb_):
        kreuz(svg, xm, yy)
    xl = xm - R
    svg.rechteck(xl - 5, wy0 - 15, 5, wy1 - wy0 + 30, w=MITTEL, fuellung='#d6e3f3', farbe=HILFE)
    for yy, oben in ((yb_, True), (ya_, False)):
        svg.kreis(xm, yy, R, w=DUENN, strich='1.2 0.8', farbe=GRAU)
        yk = yy - R if oben else yy + R
        svg.rechteck(xl, yk - 5 if oben else yk, R + 6, 5, w=MITTEL, fuellung='#d6e3f3', farbe=HILFE)
    ymid = (ya_ + yb_) / 2
    svg.kreis(xm, ymid, R, w=MITTEL)
    svg.kreis(xm, ymid, 3, w=MITTEL, fuellung='#bbb')
    # Drehrichtung: im Uhrzeigersinn
    pts = bogen(xm, ymid, 6.5, -150, -30)
    svg.pfad(pts, w=MITTEL)
    svg.pfeil(pts[-1][0], pts[-1][1], pts[-1][0] - pts[-2][0], pts[-1][1] - pts[-2][1])
    mass_h(svg, xl, xm, ymid + 6, 'a', oben=False)
    pfeil_linie(svg, wx1 + 5, ya_, wx1 + 5, yb_)
    svg.text(wx1 + 6.5 + 2.1, ymid, 'Vorschub', groesse=2.1, drehung=-90, anker='middle')
    hinweis(svg, 37, wy0 - 6, xl - 2.5, wy0 - 9, 'Leiste, gespannt,\nlinks in\nVorschubrichtung',
            anker='end', farbe=HILFE)
    hinweis(svg, xm + 13, yb_ - R - 6.5, xm + 4, yb_ - R - 2.5, 'Anschlagklotz', farbe=HILFE)
    hinweis(svg, 37, ya_ + 5, xm - 1.6, ya_, 'Endmarke =\nFräsermitte', anker='end', farbe=MARKE)
    hinweis(svg, 37, ymid + 1, xm - R + 0.5, ymid + 1, 'Grundplatte', anker='end')
    hinweis(svg, xm + 12, ymid - 7, xm + 2, ymid - 2, 'Fräser, dreht im\nUhrzeigersinn')

    # rechts: Tabelle aller Nuten
    xr = 140.0
    svg.text(xr, 27, 'Alle Nuten und der Falz', groesse=2.8, fett=True)
    nb = '{} × {}'.format(z(M.nut_b), z(M.nut_t))
    sb = '{} × {}'.format(z(M.bn_b), z(M.bn_t))
    tiefen = lambda t: '–'.join(z(v) for v in zustellungen(t))      # noqa: E731
    zeilen = [
        ['1', 'Boden, oben', 'Seitenwand (2)', nb,
         'Parallelanschlag s = {} an beiden Längskanten'.format(z(M.s)), 'durchgehend', tiefen(M.nut_t)],
        ['2', 'Oberholme als Paar, unten', 'Seitenwand', nb,
         'Parallelanschlag s = {} an der Außenkante'.format(z(M.s)), 'durchgehend', tiefen(M.nut_t)],
        ['3', 'Stirn- und Heckbrett, innen', 'Seitenwand (2)', nb,
         'Parallelanschlag s = {} an den Seitenkanten, Anschlagbrett als Endanschlag'.format(z(M.s)),
         'ab U, Fräsermitte bis {}'.format(z(M.sw_ende)), tiefen(M.nut_t)],
        ['4', 'Stirn- und Heckbrett, innen', 'Dach', nb, 'Anschlagbrett als Leiste, Nutmitte {} über U'.format(
            z(M.dn_m)),
         'Fräsermitte {} bis {} ab A'.format(z(M.dn_von), z(M.dn_bis)), tiefen(M.nut_t)],
        ['5', 'Boden, oben', 'Spule', sb, 'Leiste, {} Gänge: Fräsermitte {} hinter V'.format(
            M.bn_n, ' / '.join(z(g) for g in M.boden_gang)),
         'Fräsermitte {} bis {} ab A'.format(z(M.stop), z(M.boden_B - M.stop)), tiefen(M.bn_t)],
        ['6', 'Oberholme als Paar, unten', 'Spule, quer über beide', sb,
         'Leiste, {} Gänge: Fräsermitte {} hinter V'.format(M.bn_n, ' / '.join(z(g) for g in M.holm_gang)),
         'Fräsermitte {} bis {} ab A von L'.format(z(M.stop), z(M.paar_stop)), tiefen(M.bn_t)],
        ['7', 'Dachleisten als Paar, Innenkanten aneinander, unten', 'Falz', '{} × {}'.format(
            z(M.falz_b), z(M.falz_h)),
         'Parallelanschlag s = {} an jeder Außenkante'.format(' / '.join(z(s) for s in falz_bahnen(M))),
         'durchgehend', tiefen(M.falz_h)],
    ]
    y = tabelle(svg, xr, 30, [('Nr', 6), ('Teil, Seite', 23), ('Nut für', 19), ('B × T', 14), ('Führung', 31),
                               ('Lage', 28), ('Tiefen', 22)], zeilen, g=1.95)
    y += 5
    y = titel(svg, xr, y, 'Regeln', g=2.8)
    y = liste(svg, xr, y, W - RAND - 4 - xr, [
        ('Probenut', 'in einem Rest derselben Platte: Breite {} bis {} (ein Stück Polycarbonat {} gleitet '
         'mit Luft), Tiefe mit dem Tiefenmaß des Messschiebers.'.format(z(M.nut_b), z(M.nut_b + 0.3), z(M.pc))),
        ('s', '= Anschlag bis zur nahen Schneide des Fräsers. Alle Seitenwandnuten mit derselben '
         'Einstellung s = {}, dann fluchten sie an allen Teilen. Ist eine Nut schon gefräst (der Boden, '
         'Rev. 42): Fräse stromlos, Fräser in diese Nut absenken und an ihre äußere Wand legen, Anschlag an '
         'die Außenkante schieben, festziehen. So fluchten die anderen Nuten mit ihr, auch wenn s etwas '
         'abweicht.'.format(z(M.s))),
        ('a', '= Fräsermitte bis Rand der Grundplatte: an einer Probenut entlang der Leiste die Leiste bis zur '
         'nahen Nutkante messen, plus {}. Immer dieselbe (markierte) Stelle der Grundplatte an der Leiste '
         'führen.'.format(z(FRAESER / 2))),
        ('Gestoppte Nuten:', 'Fräsermitte bis zum Maß fahren, das runde Ende liegt {} dahinter. '
         'Anschlagklötze stromlos setzen: Fräsermitte über die Endmarke, Klotz an die Grundplatte.'.format(
             z(FRAESER / 2))),
        ('Zustellung:', 'erst {} (saubere Kante im Deckfurnier), dann höchstens {} je Durchgang. '
         'Hohe Drehzahl, gleichmäßig schieben, Späne absaugen.'.format(z(RITZ), z(ZUSTELLUNG_MAX))),
        ('Richtung:', 'Der Fräser dreht von oben gesehen im Uhrzeigersinn und zieht die Fräse nach links. '
         'Darum Parallelanschlag rechts, Leiste links in Vorschubrichtung: Die Fräse läuft an die Führung.'),
    ], g=2.05, abstand=0.35)
    pruefe_platz(y, SCHRIFTFELD_OBEN - 1.5, 'Blatt Oberfräse')
    schriftfeld(svg, 'Oberfräse einrichten',
                ['Nutfräser Ø {} für alle Nuten'.format(z(FRAESER)), 'A: Schnitt 2:1, B: unmaßstäblich',
                 'Maße in mm'], n, N)
    return svg.svg()


# --- Blatt 3: Boden -------------------------------------------------------------------

def blatt_boden(M, n, N):
    svg = neues_blatt(n)
    kopf_blatt(svg, 'Boden', 'Seitenwandnuten, Spulennut, Löcher')
    a = Ansicht(28.0, 114.0, 1 / 5.0)            # Draufsicht 1:5, V links, A rechts unten
    L, B = M.boden_L, M.boden_B
    HB = 40.0                                     # Hilfsbretter, nur angedeutet
    hx0, hx1 = M.boden_sp0 - 230, M.boden_sp1 + 160
    for Y0, Y1 in ((-HB, 0), (B, B + HB)):
        a.rechteck(svg, hx0, hx1, Y0, Y1, w=DUENN, fuellung='#fff', farbe=HILFE, strich='1.5 0.8')
    a.rechteck(svg, 0, L, 0, B, w=DICK, fuellung=HOLZ)
    for Y0 in (M.s, B - M.s - M.nut_b):
        a.rechteck(svg, 0, L, Y0, Y0 + M.nut_b, w=DUENN, fuellung=NUT)
    for g in M.boden_gang:
        langloch(svg, a.x(g), a.y(M.stop), a.x(g), a.y(B - M.stop), FRAESER * a.m, fuellung=NUT, w=MITTEL)
    for g in M.boden_gang:
        langloch(svg, a.x(g), a.y(M.stop), a.x(g), a.y(B - M.stop), FRAESER * a.m, fuellung=NUT, w=0)
    mittellinie(svg, a.x(M.boden_spm), a.y(-HB + 4), a.x(M.boden_spm), a.y(B + HB - 4))
    for Y in (M.stop, B - M.stop):
        for g in M.boden_gang:
            kreuz(svg, a.x(g), a.y(Y), r=1.0)
    for X, Y, d in M.boden_loecher:
        svg.kreis(a.x(X), a.y(Y), max(d * a.m / 2, 0.6), w=MITTEL, fuellung='#fff')
    # Stirn- und Heckbrett angedeutet
    for X0, X1 in ((M.stirn_aussen, M.stirn_innen), (M.heck_innen, M.heck_aussen)):
        a.rechteck(svg, X0, X1, 0, B, w=DUENN, fuellung='none', farbe=GRAU, strich='1 0.6')
    svg.text(a.x(M.stirn_innen) + 1, a.y(B / 2) + 0.8, 'Stirnbrett', groesse=1.9, farbe=GRAU)
    svg.text(a.x(M.heck_innen) - 1, a.y(B / 2) + 0.8, 'Heckbrett', groesse=1.9, farbe=GRAU, anker='end')
    nummer(svg, a.x(L * 0.33), a.y(M.s + M.nut_b / 2) - 4.5, 1)
    nummer(svg, a.x(L * 0.33), a.y(B - M.s - M.nut_b / 2) + 4.5, 1)
    nummer(svg, a.x(M.boden_sp0) - 4, a.y(B * 0.62), 2)
    nummer(svg, a.x(M.boden_loecher[0][0]) + 6, a.y(0) + 4.2, 3)
    pfeil_linie(svg, a.x(M.boden_sp1) + 4, a.y(B * 0.25), a.x(M.boden_sp1) + 4, a.y(B * 0.75), farbe=HILFE)
    svg.text(a.x(M.boden_sp1) + 7.2, a.y(B * 0.5), 'Vorschub', groesse=2.0, drehung=-90, anker='middle',
             farbe=HILFE)
    svg.text(a.x(hx0) + 1, a.y(-HB / 2) + 0.7, 'Hilfsbrett', groesse=1.9, farbe=HILFE)
    svg.text(a.x(hx0) + 1, a.y(B + HB / 2) + 0.7, 'Hilfsbrett', groesse=1.9, farbe=HILFE)
    svg.text(a.x(0), a.y(B) - 1.8, 'V  Vorderkante', groesse=2.1, fett=True)
    svg.text(a.x(L * 0.27), a.y(0) + 4.0, 'A  rechte Außenkante (von der Tür aus)', groesse=2.0, anker='middle')
    svg.text(a.x(L * 0.27), a.y(B) - 1.8, 'A  linke Außenkante', groesse=2.0, anker='middle')
    # Maße: unten X, links Y (Koordinaten ab V und A rechts)
    zs.ordinaten(svg, [(0, a.y(0)), (M.boden_loecher[0][0], a.y(M.boden_loecher[0][1])),
                       (M.boden_sp0, a.y(M.stop)), (M.boden_sp1, a.y(M.stop)),
                       (M.boden_loecher[-1][0], a.y(M.boden_loecher[0][1])), (L, a.y(0))],
                 'unten', a.y(-HB) + 0.5, a.x)
    zs.ordinaten(svg, [(0, a.x(0)), (M.boden_loecher[0][1], a.x(M.boden_loecher[0][0])),
                       (M.stop, a.x(M.boden_spm)), (M.s, a.x(0)), (M.s + M.nut_b, a.x(0)),
                       (B - M.s - M.nut_b, a.x(0)), (B - M.s, a.x(0)), (B - M.stop, a.x(M.boden_spm)),
                       (B - M.boden_loecher[0][1], a.x(M.boden_loecher[0][0])), (B, a.x(0))],
                 'links', a.x(-10), a.y)
    svg.text(a.x(M.boden_spm) + 2, a.y(B + HB - 4) + 2.6, 'Nutmitte {}, {} Gänge'.format(
        z(M.boden_spm), M.bn_n), groesse=2.0,
             farbe=HILFE)

    # Schnitt A-A, 2:1, rechte Seite, von vorn
    m = 2.0
    xe, ys = 274.0, 66.0
    U = lambda u: xe - u * m             # noqa: E731
    Z = lambda zz: ys - zz * m           # noqa: E731
    u_max = 38.0
    svg.text(U(u_max), 37, 'Schnitt A–A durch die Spulennut, 2:1', groesse=2.5, fett=True)
    svg.text(U(u_max), 40.5, 'rechte Seite, von vorn gesehen; gestrichelt: Seitenwandnut dahinter',
             groesse=1.9, farbe=GRAU)
    zo = 6.0                                       # Einbau nur angedeutet, bis hier
    # Einbau, hell: Seitenwand und Wickelrahmen
    svg.rechteck(U(M.sw_u1), Z(zo), (M.sw_u1 - M.sw_u0) * m, (zo - M.sw_unten) * m, w=DUENN,
                 fuellung=PC, farbe='#7aa')
    flaeche(svg, [(U(M.sr_u0), Z(zo)), (U(M.sr_u0), Z(M.sr_z0)), (U(u_max), Z(M.sr_z0)),
                  (U(u_max), Z(M.sr_fz0)), (U(M.sr_fu), Z(M.sr_fz0)), (U(M.sr_fu), Z(M.sr_ui)),
                  (U(M.sr_u1), Z(M.sr_ui)), (U(M.sr_u1), Z(zo))], fuellung=EINBAU, schraffur=False,
            w=DUENN, farbe='#6b7c99')
    flaeche(svg, [(U(0), Z(0)), (U(M.ende), Z(0)), (U(M.ende), Z(-M.bn_t)), (U(u_max), Z(-M.bn_t)),
                  (U(u_max), Z(-M.span)), (U(0), Z(-M.span))])
    bruch_v(svg, U(u_max), Z(0) - 1, Z(-M.span) + 1)
    # hinter der Schnittebene: Seitenwandnut in der Rückwand der Spulennut
    for (u0, z0), (u1, z1) in (((M.s, 0), (M.s, -M.nut_t)), ((M.s, -M.nut_t), (M.s + M.nut_b, -M.nut_t)),
                               ((M.s + M.nut_b, -M.nut_t), (M.s + M.nut_b, 0))):
        svg.linie(U(u0), Z(z0), U(u1), Z(z1), w=DUENN, strich='1 0.6')
    mittellinie(svg, U(M.stop), Z(zo + 2), U(M.stop), Z(-M.span) - 2, farbe=MARKE)
    hinweis(svg, U(M.sw_u0) - 2, Z(zo) - 4, U((M.sw_u0 + M.sw_u1) / 2), Z(zo) + 0.5, 'Seitenwand', g=1.9,
            farbe='#477', anker='end')
    hinweis(svg, U(M.sr_u0) + 2, Z(zo) - 4, U((M.sr_u0 + M.sr_u1) / 2), Z(zo) + 0.5,
            'Wickelrahmen (später)', g=1.9, farbe='#6b7c99')
    yb = Z(-M.span) + 6
    mass_h(svg, U(0), U(M.ende), yb, z(M.ende), ya=Z(-M.span), yb=Z(-M.bn_t))
    mass_h(svg, U(0), U(M.stop), yb + 5.5, '{} Fräsermitte'.format(z(M.stop)), ya=yb, yb=Z(-M.span) - 2)
    mass_h(svg, U(0), U(M.s), yb + 11, z(M.s), ya=yb + 5.5, yb=Z(-M.nut_t))
    mass_h(svg, U(0), U(M.s + M.nut_b), yb + 16.5, z(M.s + M.nut_b), ya=yb + 11, yb=Z(-M.nut_t))
    mass_v(svg, xe + 4, Z(0), Z(-M.bn_t), z(M.bn_t), xa=U(0), xb=U(M.ende), rechts=True)
    mass_v(svg, xe + 4, Z(-M.bn_t), Z(-M.span), z(M.span - M.bn_t), xa=U(M.ende), xb=U(0), rechts=True)
    svg.text(U(0) + 1.2, Z(-M.span) + 4, 'A', groesse=2.4, fett=True)

    # Schritte
    x, y, br = RAND + 4, 143.0, 158.0
    y = titel(svg, x, y, 'So geht es', g=2.8)
    y = liste(svg, x, y, br, [
        ('Anzeichnen:', 'V an die Vorderkante, A an beide Längskanten. Spulennut {} bis {} hinter V quer '
         'anreißen (Nutmitte {}), Endmarken {} von jeder Längskante.'.format(
             z(M.boden_sp0), z(M.boden_sp1), z(M.boden_spm), z(M.stop))),
        ('① Seitenwandnuten:', 'Parallelanschlag s = {} an A, durchgehend, Tiefen {}. Beide Längskanten. '
         'Gegen Ausriss an beiden Enden einen Rest anklemmen.'.format(z(M.s), zust_text(M.nut_t))),
        ('② Spulennut, {} Gänge nebeneinander:'.format(M.bn_n),
         'Hilfsbretter an beide Längskanten, Leiste {} − a hinter V (zur Vorderkante hin), an beiden Enden '
         'nachmessen. Klötze stromlos auf die Endmarken setzen. An der rechten Endmarke eintauchen, bis zum '
         'Klotz schieben, ausheben. Tiefen {}, nicht flacher als {}. Dann die Leiste je {} nach hinten '
         'versetzen ({} − a), gleich fräsen. Klötze bleiben.'.format(
             z(M.boden_gang[0]), zust_text(M.bn_t), z(M.bn_t), z(FRAESER),
             ', '.join(z(g) for g in M.boden_gang[1:]))),
        ('Messen:', 'Breite {} bis {}, Tiefe {} bis {}, Vorderkante Boden bis Vorderkante Nut {} (Prüfliste). '
         'Weicht das ab, beim Zusammenbau das Stirnbrett nach der Nut setzen: Innenseite {} vor der '
         'Vorderkante der Nut.'.format(z(M.bn_b), z(M.bn_b + 0.3), z(M.bn_t), z(M.bn_t + 0.3),
                                       z(M.boden_sp0), z(M.boden_sp0 - M.stirn_innen))),
        ('③ Löcher:', '4 × Ø {} durch, Rest unterlegen, von unten ansenken, bis der Senkkopf der Spax bündig '
         'liegt.'.format(z(M.loch_d))),
    ], g=2.2, abstand=0.5)
    pruefe_platz(y, H_SEITE - RAND - 2, 'Blatt Boden')
    schriftfeld(svg, 'Boden · 1 Stück',
                ['{} × {} × {}, Multiplex'.format(z(L), z(B), z(M.span)),
                 'Draufsicht 1:5 (Oberseite), Schnitt A–A 2:1', 'Maße in mm, X ab V, Y ab A rechts'], n, N)
    return svg.svg()


# --- Blatt 4: Oberholme ------------------------------------------------------------------

def blatt_oberholme(M, n, N):
    svg = neues_blatt(n)
    kopf_blatt(svg, 'Oberholme', 'als Paar fräsen, Unterseite oben')
    a = Ansicht(40.0, 72.0, 1 / 5.0)        # Paar 1:5, V links; Y = 0 an der Außenkante des linken Holms
    L, B2 = M.holm_L, M.paar_B
    HB = 40.0
    hx0, hx1 = M.holm_sp0 - 230, M.holm_sp1 + 160
    for Y0, Y1 in ((-HB, 0), (B2, B2 + HB)):
        a.rechteck(svg, hx0, hx1, Y0, Y1, w=DUENN, fuellung='#fff', farbe=HILFE, strich='1.5 0.8')
    a.rechteck(svg, -40, -10, -HB, B2 + HB, w=MITTEL, fuellung='#d6e3f3', farbe=HILFE)
    svg.text(a.x(-25) + 0.7, a.y(B2 / 2), 'Anschlag', groesse=1.9, drehung=-90, anker='middle', farbe=HILFE)
    for Y0 in (0, M.holm_B):
        a.rechteck(svg, 0, L, Y0, Y0 + M.holm_B, w=DICK, fuellung=HOLZ)
    svg.text(a.x(L * 0.03), a.y(M.s / 2) + 0.9, 'L  Oberholm links', groesse=2.2, fett=True)
    svg.text(a.x(L * 0.03), a.y(B2 - M.s / 2) + 0.9, 'R  Oberholm rechts', groesse=2.2, fett=True)
    for Y0 in (M.s, B2 - M.s - M.nut_b):
        a.rechteck(svg, 0, L, Y0, Y0 + M.nut_b, w=DUENN, fuellung=NUT)
    for w_ in (MITTEL, 0):
        for g in M.holm_gang:
            langloch(svg, a.x(g), a.y(M.stop), a.x(g), a.y(M.paar_stop), FRAESER * a.m, fuellung=NUT, w=w_)
    mittellinie(svg, a.x(M.holm_spm), a.y(-HB + 4), a.x(M.holm_spm), a.y(B2 + HB - 4))
    for Y in (M.stop, M.paar_stop):
        for g in M.holm_gang:
            kreuz(svg, a.x(g), a.y(Y), r=1.0)
    svg.text(a.x(-48), a.y(B2 / 2) + 0.9, 'V', groesse=2.6, fett=True, anker='middle')
    svg.text(a.x(L) + 2, a.y(B2 * 0.75) + 0.8, 'hinten', groesse=2.0)
    svg.text(a.x(hx0) + 1, a.y(-HB / 2) + 0.7, 'Hilfsbrett', groesse=1.9, farbe=HILFE)
    svg.text(a.x(hx0) + 1, a.y(B2 + HB / 2) + 0.7, 'Hilfsbrett', groesse=1.9, farbe=HILFE)
    # Vorschub der Seitenwandnuten: L von V nach hinten, R von hinten nach V
    xa_, xb_ = a.x(L * 0.08), a.x(L * 0.24)
    pfeil_linie(svg, xa_, a.y(0) + 3.5, xb_, a.y(0) + 3.5, farbe=HILFE)
    pfeil_linie(svg, xb_, a.y(B2) - 3.5, xa_, a.y(B2) - 3.5, farbe=HILFE)
    svg.text((xa_ + xb_) / 2, a.y(0) + 7.2, 'Vorschub ① links', groesse=1.9, farbe=HILFE, anker='middle')
    svg.text((xa_ + xb_) / 2, a.y(B2) - 5.0, 'Vorschub ① rechts', groesse=1.9, farbe=HILFE, anker='middle')
    nummer(svg, a.x(L * 0.40), a.y(0) + 4.0, 1)
    nummer(svg, a.x(L * 0.40), a.y(B2) - 4.0, 1)
    nummer(svg, a.x(M.holm_sp0) - 4, a.y(-HB / 2), 2)
    pfeil_linie(svg, a.x(M.holm_sp1) + 4, a.y(-HB + 6), a.x(M.holm_sp1) + 4, a.y(B2 + HB - 6), farbe=HILFE)
    svg.text(a.x(M.holm_sp1) + 6, a.y(-HB / 2) + 0.7, 'Vorschub ②', groesse=1.9, farbe=HILFE)
    yd = a.y(B2 + HB) - 4
    mass_h(svg, a.x(0), a.x(M.holm_spm), yd, 'Nutmitte {}'.format(z(M.holm_spm)), ya=a.y(B2),
           yb=a.y(B2 + HB - 4))
    mass_h(svg, a.x(0), a.x(L), a.y(-HB) + 6, z(L), ya=a.y(0), yb=a.y(0), oben=False)
    mass_v(svg, a.x(L) + 16, a.y(0), a.y(M.holm_B), z(M.holm_B), xa=a.x(L), xb=a.x(L), rechts=True)
    mass_v(svg, a.x(L) + 16, a.y(M.holm_B), a.y(B2), z(M.holm_B), xa=a.x(L), xb=a.x(L), rechts=True)
    svg.text(a.x(L) + 2, a.y(0) + 3.4, 'A', groesse=2.2, fett=True)
    svg.text(a.x(L) + 2, a.y(B2) - 1.4, 'A', groesse=2.2, fett=True)

    # Schnitt B-B, 2:1, linker Holm, Unterseite oben
    m = 2.0
    xa0, ys = 34.0, 114.0                  # Außenkante, Unterseite (oben beim Fräsen)
    U = lambda u: xa0 + u * m            # noqa: E731
    Z = lambda zz: ys - zz * m           # noqa: E731
    svg.text(RAND + 4, 100, 'Schnitt B–B durch die Spulennut, 2:1', groesse=2.5, fett=True)
    svg.text(RAND + 4, 103.5, 'linker Holm, Unterseite oben wie beim Fräsen; gestrichelt: Seitenwandnut '
             'dahinter', groesse=1.9, farbe=GRAU)
    flaeche(svg, [(U(0), Z(0)), (U(M.ende), Z(0)), (U(M.ende), Z(-M.bn_t)), (U(M.holm_B), Z(-M.bn_t)),
                  (U(M.holm_B), Z(-M.span)), (U(0), Z(-M.span))])
    for (u0, z0), (u1, z1) in (((M.s, 0), (M.s, -M.nut_t)), ((M.s, -M.nut_t), (M.s + M.nut_b, -M.nut_t)),
                               ((M.s + M.nut_b, -M.nut_t), (M.s + M.nut_b, 0))):
        svg.linie(U(u0), Z(z0), U(u1), Z(z1), w=DUENN, strich='1 0.6')
    mittellinie(svg, U(M.stop), Z(4), U(M.stop), Z(-M.span) - 2, farbe=MARKE)
    # rechter Holm angedeutet: Nut läuft durch
    du = 6.0
    svg.linie(U(M.holm_B), Z(-M.bn_t), U(M.holm_B + du), Z(-M.bn_t), w=DUENN, farbe=GRAU)
    svg.linie(U(M.holm_B), Z(-M.span), U(M.holm_B + du), Z(-M.span), w=DUENN, farbe=GRAU)
    svg.linie(U(M.holm_B), Z(0), U(M.holm_B), Z(-M.span), w=MITTEL)
    # Kanten hinter der Schnittebene (Rückwand der Spulennut)
    svg.linie(U(M.ende), Z(0), U(M.holm_B), Z(0), w=DUENN)
    svg.linie(U(M.holm_B), Z(0), U(M.holm_B + du), Z(0), w=DUENN, farbe=GRAU)
    svg.text(U(M.holm_B + du / 2), Z(-M.span) - 1.2, 'R', groesse=2.2, fett=True, farbe=GRAU, anker='middle')
    svg.text(U(M.holm_B + du / 2), Z(-M.bn_t) - 5.0, 'Nut läuft', groesse=1.7, farbe=GRAU, anker='middle')
    svg.text(U(M.holm_B + du / 2), Z(-M.bn_t) - 2.6, 'durch', groesse=1.7, farbe=GRAU, anker='middle')
    svg.text(U(0) - 1.5, Z(-M.span / 2) + 0.9, 'A', groesse=2.4, fett=True, anker='end')
    svg.text(U(M.holm_B) - 1, Z(-M.span) + 3.6, 'Innenkante', groesse=1.9, anker='end', farbe=GRAU)
    yb = Z(-M.span) + 7
    mass_h(svg, U(0), U(M.ende), yb, z(M.ende), ya=Z(-M.span), yb=Z(-M.bn_t))
    mass_h(svg, U(0), U(M.stop), yb + 5.5, '{} Fräsermitte'.format(z(M.stop)), ya=yb, yb=Z(-M.span) - 2)
    mass_h(svg, U(0), U(M.s), yb + 11, z(M.s), ya=yb + 5.5, yb=Z(-M.nut_t))
    mass_h(svg, U(0), U(M.holm_B), yb + 16.5, z(M.holm_B), ya=yb + 11, yb=Z(-M.span))
    mass_v(svg, U(0) - 8, Z(0), Z(-M.bn_t), z(M.bn_t), xb=U(M.ende))
    mass_v(svg, U(0) - 15, Z(-M.bn_t), Z(-M.span), z(M.span - M.bn_t), xa=U(M.ende), xb=U(0))

    # Schritte rechts
    x, y, br = 180.0, 100.0, W - RAND - 4 - 180.0
    y = titel(svg, x, y, 'So geht es', g=2.8)
    y = liste(svg, x, y, br, [
        ('Paar bilden:', 'beide Holme {} lang (zusammen abgelängt), Unterseite oben, Innenkanten aneinander, '
         'Vorderkanten an einem Anschlag. Vorderkanten links: unten L, oben R. Mit Teppichklebeband auf '
         'die Werkbank kleben.'.format(z(L))),
        ('① Seitenwandnuten:', 's = {} an der Außenkante A bei dir, durchgehend, Tiefen {}. L zu dir, A steht '
         'über die Werkbank, von V nach hinten; dann das Paar um 180° drehen (R zu dir), von hinten nach V. '
         'Für ② ganz auf die Werkbank, L zu dir.'.format(z(M.s), zust_text(M.nut_t))),
        ('② Spulennut, {} Gänge:'.format(M.bn_n),
         'Hilfsbretter an beide Außenkanten, Leiste {} − a hinter V, Klötze auf die Endmarken {} und {} (ab A '
         'von L). Quer über beide in einem Zug, Tiefen {}. Dann die Leiste je {} nach hinten versetzen ({} − a), '
         'gleich fräsen.'.format(z(M.holm_gang[0]), z(M.stop), z(M.paar_stop), zust_text(M.bn_t), z(FRAESER),
                                 ', '.join(z(g) for g in M.holm_gang[1:]))),
        ('Beschriften', 'und messen: V und L bzw. R auf die Oberseiten. Spulennut {} bis {} hinter V, bei beiden '
         'gleich.'.format(z(M.holm_sp0), z(M.holm_sp1))),
    ], g=2.1, abstand=0.45)
    pruefe_platz(y, SCHRIFTFELD_OBEN - 1.5, 'Blatt Oberholme')
    schriftfeld(svg, 'Oberholme · 2 Stück, spiegelbildlich',
                ['je {} × {} × {}, Multiplex'.format(z(L), z(M.holm_B), z(M.span)),
                 'Paar von unten 1:5, Schnitt B–B 2:1', 'Maße in mm, X ab V, Y ab A'], n, N)
    return svg.svg()


# --- Blatt 5: Stirn- und Heckbrett -----------------------------------------------------

def blatt_bretter(M, n, N):
    svg = neues_blatt(n)
    kopf_blatt(svg, 'Stirn- und Heckbrett', 'beide gleich, Innenseite oben')
    a = Ansicht(30.0, 121.0, 1 / 5.0)
    B, H = M.brett_B, M.brett_H
    a.rechteck(svg, 0, B, 0, H, w=DICK, fuellung=HOLZ)
    # Öffnung mit Ecken R 5
    r = 5.0
    ox0, ox1, oh = M.oeff_x0, M.oeff_x1, M.oeff_h
    pts = [a.p(ox0, 0), a.p(ox0, oh - r)] + [a.p(ox0 + r + r * math.cos(math.radians(t)), oh - r +
                                                  r * math.sin(math.radians(t))) for t in range(180, 89, -15)]
    pts += [a.p(ox1 - r + r * math.cos(math.radians(t)), oh - r + r * math.sin(math.radians(t)))
            for t in range(90, -1, -15)] + [a.p(ox1, 0)]
    svg.pfad(pts, w=DICK, fuellung='#fff')
    svg.linie(a.x(ox0), a.y(0), a.x(ox1), a.y(0), w=DICK, farbe='#fff')
    for X0 in (M.s, B - M.s - M.nut_b):
        langloch(svg, a.x(X0 + M.nut_b / 2), a.y(-5), a.x(X0 + M.nut_b / 2), a.y(M.sw_ende), M.nut_b * a.m,
                 rund_a=False, fuellung=NUT, w=MITTEL)
        kreuz(svg, a.x(X0 + M.nut_b / 2), a.y(M.sw_ende), r=1.4)
    a.rechteck(svg, 0, B, -1, 0, w=DICK)
    langloch(svg, a.x(M.dn_von), a.y(M.dn_m), a.x(M.dn_bis), a.y(M.dn_m), M.nut_b * a.m, fuellung=NUT, w=MITTEL)
    for X in (M.dn_von, M.dn_bis):
        kreuz(svg, a.x(X), a.y(M.dn_m), r=1.4)
    # Anschlagbrett als Endanschlag für die Seitenwandnuten (angedeutet, a geschätzt). Es endet
    # innerhalb der Kanten A, sonst stößt der Parallelanschlag daran; Zwingen an der Oberkante.
    qa = 95.0
    a.rechteck(svg, ANSCHLAGBRETT_RAND, B - ANSCHLAGBRETT_RAND, M.sw_ende + qa, H + 8, w=DUENN, fuellung='#fff',
               farbe=HILFE, strich='1.5 0.8')
    for X in (B * 0.25, B * 0.75):
        a.rechteck(svg, X - 12, X + 12, H - 25, H + 12, w=MITTEL, fuellung='#d6e3f3', farbe=HILFE)
    svg.text(a.x(B / 2), a.y(M.sw_ende + qa + 30) + 0.7, 'Anschlagbrett, Kante bei {} + a (für ①),'.format(
        z(M.sw_ende)), groesse=1.9, farbe=HILFE, anker='middle')
    svg.text(a.x(B / 2), a.y(M.sw_ende + qa + 30) + 3.2, '{} innerhalb von A, Zwingen oben'.format(
        z(ANSCHLAGBRETT_RAND)), groesse=1.9, farbe=HILFE, anker='middle')
    xl_, xr_ = a.x(M.s + M.nut_b / 2), a.x(B - M.s - M.nut_b / 2)
    nummer(svg, xl_ + 5, a.y(130), 1)
    nummer(svg, xr_ - 5, a.y(130), 1)
    nummer(svg, a.x(B / 2), a.y(M.dn_m) - 4.5, 2)
    nummer(svg, a.x(B / 2), a.y(oh * 0.6), 3)
    for X, Y in ((ox0 + r, oh - r), (ox1 - r, oh - r)):
        svg.kreis(a.x(X), a.y(Y), 10 / 2 * a.m, w=DUENN, farbe=MARKE, strich='0.6 0.4')
    pfeil_linie(svg, xl_ - 3.5, a.y(M.sw_ende - 30), xl_ - 3.5, a.y(40), farbe=HILFE)
    pfeil_linie(svg, xr_ + 3.5, a.y(40), xr_ + 3.5, a.y(M.sw_ende - 30), farbe=HILFE)
    pfeil_linie(svg, a.x(B * 0.3), a.y(M.dn_m) + 3, a.x(B * 0.7), a.y(M.dn_m) + 3, farbe=HILFE)
    svg.text(a.x(B / 2), a.y(0) - 2.2, 'U  Unterkante (auf dem Boden)', groesse=1.9, anker='middle')
    svg.text(a.x(0) - 1.5, a.y(H * 0.75), 'A', groesse=2.4, fett=True, anker='end')
    svg.text(a.x(B) + 1.5, a.y(H * 0.75), 'A', groesse=2.4, fett=True)
    zs.ordinaten(svg, [(0, a.y(0)), (M.dn_von, a.y(M.dn_m)), (M.s, a.y(0)), (M.s + M.nut_b, a.y(0)),
                       (ox0, a.y(0)), (ox1, a.y(0)), (B - M.s - M.nut_b, a.y(0)), (B - M.s, a.y(0)),
                       (M.dn_bis, a.y(M.dn_m)), (B, a.y(0))], 'unten', a.y(0) + 1.5, a.x)
    zs.ordinaten(svg, [(0, a.x(0)), (oh, a.x(ox0)), (M.sw_ende, a.x(M.s)), (M.dn_z0, a.x(M.dn_von)),
                       (M.dn_z1, a.x(M.dn_von)), (H, a.x(0))], 'links', a.x(0), a.y)

    # Schnitt C-C durch die Seitenwandnut, 2:1
    m = 2.0
    z0, z_oben = 222.0, 262.0
    xi, yo = 178.0, 36.0                 # Innenseite des Bretts, Papierhöhe von z_oben
    X = lambda t: xi + t * m             # noqa: E731  t: + in den Fallenraum, − ins Brett
    Zp = lambda zz: yo + (z_oben - zz) * m  # noqa: E731
    tx = 22.0                            # Einbau so weit in den Fallenraum gezeichnet
    svg.text(X(-M.span) - 12, 22, 'Schnitt C–C durch die Seitenwandnut, 2:1', groesse=2.5, fett=True)
    svg.text(X(-M.span) - 12, 25.5, 'Höhen über U; darin später Seitenwand, Oberholm und Dach', groesse=1.9,
             farbe=GRAU)
    # Einbau: Oberholm (über seiner Seitenwandnut), Seitenwand, Dach
    flaeche(svg, [(X(0), Zp(M.holm_z0 + M.nut_t)), (X(tx), Zp(M.holm_z0 + M.nut_t)), (X(tx), Zp(M.holm_z1)),
                  (X(0), Zp(M.holm_z1))], fuellung=EINBAU, schraffur=False, w=DUENN, farbe='#6b7c99')
    svg.rechteck(X(-M.nut_t + M.nut_luft), Zp(M.sw_oben), (tx + M.nut_t - M.nut_luft) * m,
                 (M.sw_oben - z0) * m, w=DUENN, fuellung=PC, farbe='#7aa')
    svg.rechteck(X(-M.nut_t + M.nut_luft), Zp(M.dach_z1), (tx + M.nut_t - M.nut_luft) * m,
                 (M.dach_z1 - M.dach_z0) * m, w=DUENN, fuellung=PC, farbe='#7aa')
    flaeche(svg, [(X(-M.span), Zp(z0)), (X(-M.nut_t), Zp(z0)), (X(-M.nut_t), Zp(M.sw_ende + FRAESER / 2)),
                  (X(0), Zp(M.sw_ende + FRAESER / 2)), (X(0), Zp(M.dn_z0)), (X(-M.nut_t), Zp(M.dn_z0)),
                  (X(-M.nut_t), Zp(M.dn_z1)), (X(0), Zp(M.dn_z1)), (X(0), Zp(z_oben)), (X(-M.span), Zp(z_oben))])
    bruch_h(svg, Zp(z0), X(-M.span) - 1, X(tx) + 1)
    bruch_h(svg, Zp(z_oben), X(-M.span) - 1, X(0) + 1)
    svg.linie(X(-M.nut_t) - 3, Zp(M.sw_ende), X(0) + 2, Zp(M.sw_ende), w=DUENN, farbe=MARKE, strich='4 0.8 0.8 0.8')
    svg.text(X(tx) + 1.5, Zp((M.holm_z0 + M.nut_t + M.holm_z1) / 2) + 0.7, 'Oberholm', groesse=1.9,
             farbe='#6b7c99')
    svg.text(X(tx) + 1.5, Zp(M.sw_oben - 6), 'Seitenwand', groesse=1.9, farbe='#477')
    svg.text(X(tx) + 1.5, Zp((M.dach_z0 + M.dach_z1) / 2) + 0.7, 'Dach', groesse=1.9, farbe='#477')
    svg.text(X(-M.span / 2), Zp(z0) + 5, 'außen', groesse=1.9, farbe=GRAU, anker='middle')
    svg.text(X(tx / 2), Zp(z0) + 5, 'innen (Fallenraum)', groesse=1.9, farbe=GRAU, anker='middle')
    zs.ordinaten(svg, [(M.sw_ende, X(-M.nut_t)), (M.sw_ende + FRAESER / 2, X(-M.nut_t)), (M.dn_z0, X(-M.nut_t)),
                       (M.dn_z1, X(-M.nut_t))], 'links', X(-M.span), Zp)
    mass_h(svg, X(-M.nut_t), X(0), Zp(z_oben) - 4, z(M.nut_t), ya=Zp(M.dn_z1), yb=Zp(z_oben))
    hinweis(svg, X(4), Zp(M.sw_ende) + 9, X(-M.nut_t / 2), Zp(M.sw_ende), 'Fräsermitte {}\nEnde rund bis {}'.format(
        z(M.sw_ende), z(M.sw_ende + FRAESER / 2)), g=1.9, farbe=MARKE)

    # Schritte unten
    x, y, br = RAND + 4, 142.0, 158.0
    y = titel(svg, x, y, 'So geht es (beide Bretter gleich, erst alle Nuten, dann die Öffnung)', g=2.8)
    y = liste(svg, x, y, br, [
        ('Anzeichnen:', 'U an die Unterkante, Innenseite I markieren, A an beide Seitenkanten. Endmarken: '
         'Seitenwandnuten bei {} über U, Dachnut {} bis {} ab A, Nutmitte {} über U.'.format(
             z(M.sw_ende), z(M.dn_von), z(M.dn_bis), z(M.dn_m))),
        ('① Seitenwandnuten:', 's = {0} an A. Endanschlag: Anschlagbrett (Rest, gerade Kante) {1} innerhalb '
         'beider Kanten A, sonst stößt der Parallelanschlag daran, mit Zwingen an der Oberkante; Fräse stromlos '
         'mit dem Fräser auf die Endmarke {2}, Brett an die Grundplatte. Links im Bild am Brett eintauchen und '
         'nach U fräsen, rechts von U bis ans Brett. Rest an U klemmen, Tiefen {3}.'.format(
             z(M.s), z(ANSCHLAGBRETT_RAND), z(M.sw_ende), zust_text(M.nut_t))),
        ('② Dachnut:', 'Hilfsbretter an beide Seitenkanten, das Anschlagbrett als Leiste bei {} + a über U '
         '(oberhalb, {} höher als in ①), Klötze auf {} und {}. Von links nach rechts, Tiefen {}.'.format(
             z(M.dn_m), z(M.dn_m - M.sw_ende), z(M.dn_von), z(M.dn_bis), zust_text(M.nut_t))),
        ('③ Türöffnung:', '{} × {} mittig anreißen. Oben in den Ecken Ø 10 bohren (Mitte 5 innerhalb beider '
         'Linien, gibt R 5; scharfe Ecken gehen auch). Mit der Stichsäge 1 mm neben dem Riss sägen, '
         'Innenseite oben, auf den Riss schleifen. Kanten beidseitig R 2–3 runden, die Katze läuft '
         'hindurch.'.format(z(M.oeff_b), z(M.oeff_h))),
        ('Später:', 'Riegelbohrung Ø 5,5 ({} über U, nur Stirnbrett) und die Sacklöcher für die Steckbolzen '
         '(nur Heckbrett) erst beim Zusammenbau.'.format(z(M.riegel_z))),
    ], g=2.15, abstand=0.4)
    pruefe_platz(y, H_SEITE - RAND - 2, 'Blatt Bretter')
    schriftfeld(svg, 'Stirnbrett und Heckbrett · je 1 Stück',
                ['{} × {} × {}, Multiplex'.format(z(B), z(H), z(M.span)),
                 'Ansicht von innen 1:5, Schnitt C–C 2:1', 'Maße in mm, X ab A links, Y ab U (symmetrisch)'], n, N)
    return svg.svg()


# --- Blatt 6: Dachleisten und Wickelbrett -------------------------------------------------

def blatt_leisten(M, n, N):
    svg = neues_blatt(n)
    kopf_blatt(svg, 'Dachleisten und Wickelbrett', 'Falz, Löcher, Zuschnitt')
    bahnen = falz_bahnen(M)

    # D: Falz-Schnitt durch ein Paar, Unterseiten oben, Innenkanten aneinander
    m = 1.4
    svg.text(RAND + 4, 25, 'D  Falz am Paar (Schnitt 1,4:1, Unterseiten oben, Innenkanten aneinander)',
             groesse=2.5, fett=True)
    U, Z = falz_paar(svg, M, 32.0, 47.0, m)
    B2 = 2 * M.dl_B
    s0 = M.dl_B - M.falz_b
    for u0, u1, t in ((0, s0, z(s0)), (s0, M.dl_B, z(M.falz_b)), (M.dl_B, M.dl_B + M.falz_b, z(M.falz_b)),
                      (M.dl_B + M.falz_b, B2, z(s0))):
        mass_h(svg, U(u0), U(u1), Z(0) - 6, t, ya=Z(0) if u0 in (0, B2) else Z(-M.falz_h),
               yb=Z(0) if u1 in (0, B2) else Z(-M.falz_h), g=2.1)
    svg.text(U(M.dl_B), Z(0) - 11, 'Falz je {} × {}, Fräser Ø {}'.format(z(M.falz_b), z(M.falz_h), z(FRAESER)),
             groesse=2.1, anker='middle')
    for u0, u1 in ((0, M.dl_B), (M.dl_B, B2)):
        mass_h(svg, U(u0), U(u1), Z(-M.span) + 6, z(M.dl_B), ya=Z(-M.span), yb=Z(-M.span), oben=False, g=2.1)
    mass_v(svg, U(0) - 9, Z(0), Z(-M.span), z(M.span), xa=U(0) - 4.5, xb=U(0) - 4.5, g=2.1)
    for u, anker in ((0, 'start'), (B2, 'end')):
        svg.text(U(u) + (1 if anker == 'start' else -1), Z(-M.span) + 3.4, 'A', groesse=2.2, fett=True, anker=anker)
    text_weiss(svg, U(M.dl_B * 0.35), Z(-M.span * 0.65), 'Leiste 1', g=2.0, anker='middle')
    text_weiss(svg, U(B2 - M.dl_B * 0.35), Z(-M.span * 0.65), 'Leiste 2', g=2.0, anker='middle')
    hinweis(svg, U(M.dl_B) + 14, Z(-M.span) + 12, U(M.dl_B), Z(-M.span), 'Innenkanten aneinander', g=1.9)

    # rechte Spalte: Durchgänge und Schritte
    x, br = 180.0, W - RAND - 4 - 180.0
    n_b = len(bahnen)
    y = titel(svg, x, 25, 'Durchgänge, Anschlag an der Außenkante', g=2.6)
    for k, sb in enumerate(bahnen):
        svg.text(x, y, '{} und {}   s = {}: Fräser von {} bis {}{}'.format(
            k + 1, n_b + k + 1, z(sb), z(sb), z(sb + FRAESER), ' (Schulter)' if k == 0 else
            (' (über die Fuge)' if k + 1 == n_b else '')), groesse=2.1, farbe=MARKE)
        y += 3.3
    svg.text(x, y, '1–{} an Leiste 1, {}–{} an Leiste 2, je Tiefen {}'.format(
        n_b, n_b + 1, 2 * n_b, zust_text(M.falz_h)), groesse=2.1)
    y += 7
    y = titel(svg, x, y, 'Dachleisten', g=2.8)
    y = liste(svg, x, y, br, [
        ('Zuschnitt:', '4 × {} × {}, zusammen ablängen.'.format(z(M.dl_L), z(M.dl_B))),
        ('Falz mit der Oberfräse (D):', 'zwei Leisten mit den Innenkanten aneinander, Unterseite oben, Enden '
         'bündig, mit Teppichklebeband auf eine Unterlage, An- und Auslaufklotz an den Enden. Die Falze liegen '
         'in der Mitte, die Fräse steht immer auf beiden Leisten. Anschlag an A von Leiste 1, Vorschub so, dass '
         'er rechts liegt: Durchgänge 1–{0}; dann an Leiste 2: {1}–{2}. Danach das zweite Paar.'.format(
             n_b, n_b + 1, 2 * n_b)),
        ('Oder mit der Tischkreissäge:', 'erst flach, Unterseite unten, Außenkante am Anschlag, {} bis zur '
         'Blattseite, Blatt {} hoch; dann hochkant, Innenkante unten, Oberseite am Anschlag, {} bis zur '
         'Blattseite, Blatt {} hoch. Der Abfall fällt außen, nie zwischen Blatt und Anschlag.'.format(
             z(M.dl_B - M.falz_b), z(M.falz_h), z(M.span - M.falz_h), z(M.falz_b))),
        ('Löcher:', '3 × Ø {} von oben, Rest unterlegen, oben ansenken (Spax 4 × 35 Senkkopf A2). '
         'Symmetrisch, beide Enden gleich.'.format(z(M.dl_loch_d))),
        ('Probe:', 'Leiste auf einen Holm, ein Stück Polycarbonat {} unter die Lippe: oben und unten je '
         'ca. 1 Luft (Dichtband).'.format(z(M.pc))),
    ], g=2.1, abstand=0.4)
    y += 1.5
    b_, h_ = M.wb_b, M.wb_h
    y = titel(svg, x, y, 'Wickelbrett', g=2.8)
    y = liste(svg, x, y, br, [
        '{} × {}, ein Rechteck (seit Rev. 37 ohne Ausklinkung). Lieber 0,5 kleiner als größer, es sitzt '
        'innen im Rahmen.'.format(z(b_), z(h_)),
        'Kanten mit Paketband abkleben, daran haftet Epoxid nicht (docs/07).',
    ], g=2.1, abstand=0.4)
    pruefe_platz(y, SCHRIFTFELD_OBEN - 1.5, 'Blatt Leisten')

    # Draufsicht Leiste 1:2,5 (Oberseite), Löcher
    a = Ansicht(28.0, 117.0, 1 / 2.5)
    svg.text(RAND + 4, 93, 'Dachleiste von oben, 1:2,5 (alle vier gleich)', groesse=2.5, fett=True)
    a.rechteck(svg, 0, M.dl_L, 0, M.dl_B, w=DICK, fuellung=HOLZ)
    a.rechteck(svg, 0, M.dl_L, M.dl_B - M.falz_b, M.dl_B, w=DUENN, fuellung='none', strich='1.2 0.7')
    for X in M.dl_loecher:
        svg.kreis(a.x(X), a.y(M.dl_loch_y), M.dl_loch_d / 2 * a.m, w=MITTEL, fuellung='#fff')
        svg.kreis(a.x(X), a.y(M.dl_loch_y), 8 / 2 * a.m, w=DUENN)
        kreuz(svg, a.x(X), a.y(M.dl_loch_y), r=2.4, farbe='#000', w=DUENN)
    svg.text(a.x(M.dl_L), a.y(M.dl_B) - 1.2, 'Innenkante, Falz unten (gestrichelt)', groesse=1.9,
             anker='end', farbe=GRAU)
    svg.text(a.x(M.dl_L * 0.3), a.y(0) + 3.2, 'Außenkante A', groesse=1.9, anker='middle', farbe=GRAU)
    zs.ordinaten(svg, [(0, a.y(0))] + [(X, a.y(M.dl_loch_y)) for X in M.dl_loecher] + [(M.dl_L, a.y(0))],
                 'unten', a.y(0) + 4.2, a.x)
    zs.ordinaten(svg, [(0, a.x(0)), (M.dl_loch_y, a.x(M.dl_loecher[0])), (M.dl_B - M.falz_b, a.x(0)),
                       (M.dl_B, a.x(0))], 'links', a.x(0), a.y)

    # E: Leiste auf dem Oberholm mit Dach, 1:1
    xa0, yo = 24.0, 166.0                 # Außenkante, Oberseite Holm (z = innen_h)
    U2 = lambda u: xa0 + u               # noqa: E731
    Z2 = lambda zz: yo - (zz - M.holm_z1)  # noqa: E731
    svg.text(RAND + 4, 139, 'E  Eingebaut, Schnitt 1:1', groesse=2.5, fett=True)
    flaeche(svg, [(U2(0), Z2(M.holm_z0)), (U2(M.holm_B), Z2(M.holm_z0)), (U2(M.holm_B), Z2(M.holm_z1)),
                  (U2(0), Z2(M.holm_z1))], fuellung=EINBAU, schraffur=False, w=DUENN, farbe='#6b7c99')
    svg.rechteck(U2(M.dach_einzug), Z2(M.dach_z1), M.holm_B + 4 - M.dach_einzug, M.dach_z1 - M.dach_z0,
                 w=DUENN, fuellung=PC, farbe='#7aa')
    flaeche(svg, [(U2(0), Z2(M.holm_z1)), (U2(M.dl_B - M.falz_b), Z2(M.holm_z1)),
                  (U2(M.dl_B - M.falz_b), Z2(M.holm_z1 + M.falz_h)), (U2(M.dl_B), Z2(M.holm_z1 + M.falz_h)),
                  (U2(M.dl_B), Z2(M.holm_z1 + M.span)), (U2(0), Z2(M.holm_z1 + M.span))])
    xl = U2(M.dl_loch_y)
    svg.linie(xl, Z2(M.holm_z1 + M.span) - 2, xl, Z2(M.holm_z0 + 3) + 2, w=DUENN, strich='3 0.6 0.6 0.6')
    svg.pfad([(xl - 4, Z2(M.holm_z1 + M.span)), (xl - M.dl_loch_d / 2, Z2(M.holm_z1 + M.span - 2)),
              (xl - M.dl_loch_d / 2, Z2(M.holm_z1)), (xl + M.dl_loch_d / 2, Z2(M.holm_z1)),
              (xl + M.dl_loch_d / 2, Z2(M.holm_z1 + M.span - 2)), (xl + 4, Z2(M.holm_z1 + M.span))],
             w=MITTEL, fuellung='#fff')
    svg.text(U2(M.holm_B + 4) + 1.5, Z2(M.dach_z0) + 0.6, 'Dach', groesse=1.9, farbe='#477')
    svg.text(U2(M.holm_B) + 1.5, Z2(M.holm_z0 + 8), 'Oberholm', groesse=1.9, farbe='#6b7c99')
    svg.text(U2(0) - 1.2, Z2(M.holm_z1 + 9), 'A', groesse=2.2, fett=True, anker='end')
    yd = Z2(M.holm_z1 + M.span) - 4
    mass_h(svg, U2(0), U2(M.dl_loch_y), yd, z(M.dl_loch_y), g=2.1,
           ya=Z2(M.holm_z1 + M.span), yb=Z2(M.holm_z1 + M.span))
    hinweis(svg, U2(M.dl_B) + 5, Z2(M.holm_z1 + M.span) - 1.5, U2(M.dl_B - 4), Z2(M.holm_z1 + M.falz_h + 2.5),
            'Lippe greift {} über das Dach'.format(z(M.dl_B - M.dach_einzug)), g=1.9)

    # Wickelbrett 1:10
    a = Ansicht(116.0, 176.0, 1 / 10.0)
    svg.text(112.0, 139, 'Wickelbrett 1:10 (Hilfsteil)', groesse=2.5, fett=True)
    flaeche(svg, a.poly([(0, 0), (b_, 0), (b_, h_), (0, h_)]), schraffur=False)
    zs.ordinaten(svg, [(0, a.y(0)), (b_, a.y(0))], 'unten', a.y(0), a.x)
    zs.ordinaten(svg, [(0, a.x(b_)), (h_, a.x(b_))], 'rechts', a.x(b_), a.y)
    schriftfeld(svg, 'Dachleisten · 4 Stück, Wickelbrett · 1',
                ['Dachleiste {} × {} × {}, Multiplex'.format(z(M.dl_L), z(M.dl_B), z(M.span)),
                 'D 1,4:1, Draufsicht 1:2,5, E 1:1, Brett 1:10', 'Maße in mm'], n, N)
    return svg.svg()


# --- Blatt 7: Kanten, Versiegeln, Trockenaufbau -------------------------------------------------

def blatt_kanten(M, n, N):
    svg = neues_blatt(n)
    kopf_blatt(svg, 'Kanten, Versiegeln, Trockenaufbau', 'vor dem Zusammenbau')
    # Skizzen der Kanten, 4:1
    m = 4.0
    svg.text(RAND + 4, 24, 'Kanten (Schnitt 4:1)', groesse=2.5, fett=True)
    for k, (titel_, art) in enumerate((('Außenkante: brechen, ca. 1 × 45°', 'fase'),
                                       ('Türöffnung: runden R 2–3', 'rund'),
                                       ('Nutkante: nur entgraten', 'nut'))):
        x0, y0 = 22.0 + k * 58, 34.0
        svg.text(x0, y0 + 2, titel_, groesse=2.1, fett=True)
        ox, oy = x0 + 6, y0 + 8                   # Ecke oben rechts der Platte bei (ox + 10 m, oy)
        if art == 'nut':
            pts = [(ox, oy), (ox + 3 * m, oy), (ox + 3 * m + 0.25 * m, oy + 0.25 * m), (ox + 3.25 * m, oy + 4 * m),
                   (ox + 3.25 * m + 1.5 * m, oy + 4 * m), (ox + 4.75 * m, oy + 0.25 * m),
                   (ox + 5 * m, oy), (ox + 10 * m, oy), (ox + 10 * m, oy + 6 * m), (ox, oy + 6 * m)]
        else:
            ex = ox + 8 * m
            if art == 'fase':
                ecke = [(ex - 1 * m, oy), (ex, oy + 1 * m)]
            else:
                ecke = bogen(ex - 2.5 * m, oy + 2.5 * m, 2.5 * m, -90, 0, n=8)
            pts = [(ox, oy)] + ecke + [(ex, oy + 6 * m), (ox, oy + 6 * m)]
        flaeche(svg, pts)
        bruch_v(svg, ox, oy - 1, oy + 6 * m + 1)
    # Text in zwei Spalten
    x1, x2, br = RAND + 4, 152.0, 128.0
    y = 75.0
    y = titel(svg, x1, y, 'Kanten', g=2.8)
    y = liste(svg, x1, y, br, [
        ('Außenkanten', 'aller Teile mit dem Schleifklotz (Körnung 120) brechen, ca. 1 mm unter 45°. Die '
         'Deckfurnier splittert sonst, Splitter und scharfe Kanten verletzen Pfoten.'),
        ('Türöffnungen', 'in Stirn- und Heckbrett auf beiden Seiten R 2–3 runden. Die Vorderkante und die '
         'Hinterkante des Bodens ebenso, über sie läuft die Katze.'),
        ('Nutkanten', 'nur entgraten (Faser abziehen), nicht runden: Sonst entsteht neben der Platte ein '
         'Spalt, in dem sich eine Kralle verfangen kann. Das gilt auch für die Spulennuten.'),
    ], g=2.15, abstand=0.5)
    y += 1.5
    y = titel(svg, x1, y, 'Versiegeln', g=2.8)
    y = liste(svg, x1, y, br, [
        ('Was:', 'alle Flächen, Schnittkanten, Nuten, Löcher und Ausschnitte. Birke-Multiplex ist '
         'unbeschichtet und zieht vor allem an den Kanten Wasser (Regen, Urin, Reinigen).'),
        ('Womit:', 'wasserverdünnbarer Klarlack (Acryl- oder Parkettlack). Erste Schicht mit ca. 10 % Wasser '
         'verdünnt, sie zieht ein. Zwischenschliff Körnung 240, zwei weitere Schichten.'),
        ('In den Nuten', 'dünn mit einem schmalen Pinsel, keine Pfützen am Grund. Danach die Nuten noch einmal '
         'prüfen (Prüfliste, Zeilen „nach dem Lack“).'),
        ('Leimflächen', 'frei lassen (Kreppband): Unterkante des Stirnbretts und der Streifen darunter auf dem '
         'Boden, je {} bis {} ab A. Das Stirnbrett wird beim Zusammenbau geleimt und geschraubt, das Heckbrett '
         'nur geschraubt (docs/07, Montage).'.format(z(M.s + M.nut_b + 5), z(M.oeff_x0 - 5))),
        ('Trocknen:', 'nach Angabe auf der Dose, vor dem ersten Einsatz mindestens eine Woche auslüften, bis '
         'nichts mehr riecht. Katzen riechen viel feiner als wir.'),
    ], g=2.15, abstand=0.5)
    pruefe_platz(y, H_SEITE - RAND - 2, 'Blatt Kanten links')
    y = 75.0
    y = titel(svg, x2, y, 'Trockenaufbau (ohne Schrauben, ohne Spule)', g=2.8)
    y = liste(svg, x2, y, W - RAND - 4 - x2, [
        'Sobald das Polycarbonat da ist, in der Reihenfolge des Zusammenbaus: Boden und Stirnbrett mit Zwingen '
        'stellen, Seitenwände von hinten einschieben, Oberholme auflegen, Dach von hinten, dann das Heckbrett.',
        'Oberseite der Oberholme bündig mit der Unterkante der Dachnut ({} über dem Boden).'.format(z(M.dn_z0)),
        'Prüfen: Wände und Dach gleiten mit Luft, alle Nuten fluchten, innen {} zwischen den Brettern.'.format(
            z(M.holm_L)),
        'Spulennuten mit einem Lot oder Winkel: die Nuten in Boden und Oberholmen liegen genau übereinander '
        '(±0,3).',
        'Höhe vom Grund der Bodennut bis zum Grund der Oberholmnut messen: Soll {} (der Rahmen ist {} hoch, '
        'oben bleiben {} Luft).'.format(z(M.hoehe_nutgrund), z(M.hoehe_rahmen),
                                         z(M.hoehe_nutgrund - M.hoehe_rahmen)),
        'Wieder zerlegen. Erst dann die Passprobe des Wickelrahmens drucken (docs/06, Schritt 23).',
    ], g=2.15, abstand=0.5)
    y += 1.5
    y = titel(svg, x2, y, 'Wenn etwas nicht passt', g=2.8)
    y = liste(svg, x2, y, W - RAND - 4 - x2, [
        'Nut zu flach: Tiefenanschlag nachstellen und noch einmal durchfahren.',
        'Spulennut im Boden verschoben: kein Problem, das Stirnbrett wird nach der Nut gesetzt (Blatt 3).',
        'Spulennuten der Oberholme verschieden: Messwerte in docs/06 eintragen und das Modell anpassen, bevor '
        'der Wickelrahmen gedruckt wird. Er hat je Seite nur {} Luft.'.format(z(M.sr_spiel)),
    ], g=2.15, abstand=0.5)
    pruefe_platz(y, SCHRIFTFELD_OBEN - 1.5, 'Blatt Kanten rechts')
    schriftfeld(svg, 'Kanten, Versiegeln, Trockenaufbau',
                ['Alle Holzteile', 'Skizzen 4:1', 'Maße in mm'], n, N)
    return svg.svg()


# --- Blatt 8: Prüfliste ---------------------------------------------------------------------

def blatt_pruefliste(M, n, N):
    svg = neues_blatt(n)
    kopf_blatt(svg, 'Prüfliste', 'nach dem Fräsen ausfüllen, Abweichungen in docs/06 eintragen')
    p3 = '±0,3'
    zeilen = [
        ['Boden', 'Länge × Breite, Diagonalen gleich', '{} × {}'.format(z(M.boden_L), z(M.boden_B)),
         '±0,5, Diag. ±1'],
        ['Boden', 'Seitenwandnuten: Abstand von A (rechts | links)', '{} | {}'.format(z(M.s), z(M.s)), p3],
        ['Boden', 'Seitenwandnuten: Breite × Tiefe', '{} × {}'.format(z(M.nut_b), z(M.nut_t)), '+0,3 / ±0,3'],
        ['Boden', 'Spulennut: V bis Vorderkante Nut', z(M.boden_sp0), '±0,5 *'],
        ['Boden', 'Spulennut: Breite × Tiefe', '{} × {}'.format(z(M.bn_b), z(M.bn_t)), '+0,3 / +0,3'],
        ['Boden', 'Spulennut: Ende ab A (rechts | links)', '{} | {}'.format(z(M.ende), z(M.ende)), '±0,5'],
        ['Stirn- | Heckbrett', 'Breite × Höhe', '{} × {}'.format(z(M.brett_B), z(M.brett_H)), '±0,5'],
        ['Stirn- | Heckbrett', 'Öffnung Breite × Höhe, Abstand zu A (beide Seiten)',
         '{} × {}, {}'.format(z(M.oeff_b), z(M.oeff_h), z(M.oeff_x0)), '±1'],
        ['Stirn- | Heckbrett', 'Seitenwandnuten: Abstand von A, voll tief bis', '{}, {}'.format(z(M.s), z(M.sw_ende)),
         '±0,3, +3'],
        ['Stirn- | Heckbrett', 'Dachnut: Unterkante | Oberkante über U', '{} | {}'.format(z(M.dn_z0), z(M.dn_z1)),
         p3],
        ['Oberholm L | R', 'Länge (beide gleich)', z(M.holm_L), '±0,3'],
        ['Oberholm L | R', 'Seitenwandnut: Abstand von A, Breite × Tiefe',
         '{}, {} × {}'.format(z(M.s), z(M.nut_b), z(M.nut_t)), p3],
        ['Oberholm L | R', 'Spulennut: V bis Vorderkante Nut', z(M.holm_sp0), '±0,3, L = R'],
        ['Oberholm L | R', 'Spulennut: Breite × Tiefe, Ende ab A', '{} × {}, {}'.format(z(M.bn_b), z(M.bn_t), z(M.ende)),
         '+0,3 / +0,3'],
        ['Dachleisten', 'Länge × Breite (alle gleich)', '{} × {}'.format(z(M.dl_L), z(M.dl_B)), '±0,5'],
        ['Dachleisten', 'Falz Breite × Höhe', '{} × {}'.format(z(M.falz_b), z(M.falz_h)), '±0,5 / +0,3'],
        ['Wickelbrett', 'Breite × Höhe, rechtwinklig', '{} × {}'.format(z(M.wb_b), z(M.wb_h)), '−0,5 / 0'],
        ['Trockenaufbau', 'Grund Bodennut bis Grund Oberholmnut', z(M.hoehe_nutgrund), '+0,5 / −0,3'],
        ['Trockenaufbau', 'Spulennuten Boden und Oberholme übereinander', '0', p3],
        ['Nach dem Lack', 'Seitenwand- und Dachnuten: Polycarbonat {} gleitet'.format(z(M.pc)), 'ja', '–'],
        ['Nach dem Lack', 'Spulennuten: Breite überall', 'mind. {}'.format(z(M.bn_b)), '–'],
    ]
    zeilen = [[str(k + 1)] + r + ['', ''] for k, r in enumerate(zeilen)]
    y = tabelle(svg, RAND + 4, 21, [('Nr', 8), ('Teil', 30), ('Merkmal', 80), ('Soll', 34), ('Toleranz', 26),
                                    ('Ist', 68), ('ok', 10)], zeilen, g=2.05, hoehe_min=5.6)
    y += 4
    for t in ['* Liegt die Spulennut im Boden anders, beim Zusammenbau das Stirnbrett nach ihr setzen: Innenseite '
              '{} vor der Vorderkante der Nut. Toleranzen aus dem Modell: Seitenwände und Dach haben je Seite 1 '
              'Luft, der Wickelrahmen in der Spulennut {} je Seite und oben {}.'.format(
                  z(M.boden_sp0 - M.stirn_innen), z(M.sr_spiel), z(M.hoehe_nutgrund - M.hoehe_rahmen)),
              'Messwerte der Spulennuten und alle Abweichungen über der Toleranz in docs/06 (Schritt 23) eintragen. '
              'Weicht etwas ab, das Modell anpassen und pruefen.py laufen lassen, bevor der Wickelrahmen gedruckt '
              'wird.']:
        y = text_mit_kopf(svg, RAND + 4, y, 160, None, t, g=2.1)
    pruefe_platz(y, H_SEITE - RAND - 2, 'Prüfliste')
    schriftfeld(svg, 'Prüfliste zum Ausfüllen',
                ['Messschieber, Stahllineal', 'Werte in mm', 'Ist: bei zwei Teilen beide eintragen'], n, N)
    return svg.svg()


# --- Ablauf ---------------------------------------------------------------------------------

def main():
    kf = zs.skript_laden()
    zs.REVISION = kf.REVISION
    b, ev = zs.modell_aufzeichnen(kf)
    M = masse(kf, b, ev)
    blaetter = [blatt_uebersicht, blatt_fraese, blatt_boden, blatt_oberholme, blatt_bretter,
                blatt_leisten, blatt_kanten, blatt_pruefliste]
    N = len(blaetter)
    seiten = [f(M, k + 1, N) for k, f in enumerate(blaetter)]
    html = ['<!DOCTYPE html><html lang="de"><head><meta charset="utf-8">',
            '<title>Kastenfalle Holzteile bearbeiten</title>',
            '<style>@page { size: A4 landscape; margin: 0 } html, body { margin: 0; background: #888 }',
            '.seite { width: 297mm; height: 210mm; margin: 0 auto 8mm; background: #fff; '
            'page-break-after: always; break-after: page }',
            '.seite svg { display: block }',
            '@media print { body { background: #fff } .seite { margin: 0 } }</style></head><body>']
    for s in seiten:
        html.append('<div class="seite">{}</div>'.format(s))
    html.append('</body></html>')
    os.makedirs(zs.AUSGABE, exist_ok=True)
    pfad = os.path.join(zs.AUSGABE, DATEI + '.html')
    with open(pfad, 'w', encoding='utf-8') as f:
        f.write('\n'.join(html))
    print('Kastenfalle Rev. {} · Holzteile bearbeiten: {} Blätter'.format(kf.REVISION, N))
    print('  Seitenwandnuten s = {}, {} × {}; Spulennuten {} × {}, Fräsermitte {} ab A'.format(
        z(M.s), z(M.nut_b), z(M.nut_t), z(M.bn_b), z(M.bn_t), z(M.stop)))
    print('  Zustellungen {} bzw. {}; Falz {} × {} in {} Bahnen'.format(
        zust_text(M.nut_t), zust_text(M.bn_t), z(M.falz_b), z(M.falz_h), len(falz_bahnen(M))))
    print('->', pfad)


if __name__ == '__main__':
    main()
