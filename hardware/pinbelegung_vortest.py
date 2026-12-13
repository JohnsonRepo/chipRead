#!/usr/bin/env python3
"""Übersicht der Pinbelegung für den Vortest am Steckbrett (docs/15, „Vortest auf dem Steckbrett“).

Waveshare ESP32-S3-DEV-KIT-N8R8 von oben (Antenne oben, USB-C unten), Kamera OV7670 ohne FIFO,
Modem A7670E Cat-1/GNSS HAT. Schreibt pinbelegung_vortest.svg im Format A4 quer (nicht maßstäblich).

    cd hardware && python3 pinbelegung_vortest.py

Quellen: Die Kamerapins kommen aus firmware/kameratest/src/pins.h (Block PINS_VORTEST), damit
Übersicht und Firmware nicht auseinanderlaufen. Stiftleisten P1 (links) und P2 (rechts) aus dem
Schaltplan von Waveshare, ihre Lage aus dem Pinout-Bild (gleich wie beim ESP32-S3-DevKitC-1).
Modem aus docs/15. Nur Standardbibliothek.
"""

import pathlib
import re
import textwrap
from html import escape

HIER = pathlib.Path(__file__).resolve().parent
PINS_H = HIER.parent / "firmware" / "kameratest" / "src" / "pins.h"
AUSGABE = HIER / "pinbelegung_vortest.svg"
STAND = "11.12.2026"

# Stiftleisten von oben gesehen, Nr. 1 jeweils an der Antenne. Zahlen sind GPIOs.
LINKS = ["3V3", "3V3", "RST", 4, 5, 6, 7, 15, 16, 17, 18, 8, 3, 46, 9, 10, 11, 12, 13, 14, "5V0", "GND"]
RECHTS = ["GND", 43, 44, 1, 2, 42, 41, 40, 39, 38, 37, 36, 35, 0, 45, 48, 47, 21, 20, 19, "GND", "GND"]

# Stiftleiste des Kameramoduls (2 × 9), übliche Belegung, gleich wie J15 der Steuerplatine
MODUL = ["3V3", "GND", "SIOC", "SIOD", "VSYNC", "HREF", "PCLK", "XCLK",
         "D7", "D6", "D5", "D4", "D3", "D2", "D1", "D0", "RESET", "PWDN"]

GRUPPE = {"3V3": "3v3", "RESET": "3v3", "GND": "gnd", "PWDN": "gnd", "SIOC": "sccb", "SIOD": "sccb",
          "VSYNC": "sync", "HREF": "sync", "PCLK": "takt", "XCLK": "takt"}
GRUPPE.update({f"D{i}": "daten" for i in range(8)})

FARBE = {  # Linie, Fläche
    "3v3": ("#c62828", "#fde3e1"),
    "gnd": ("#263238", "#e3e6e8"),
    "sccb": ("#2e7d32", "#e1f0d8"),
    "takt": ("#7b1fa2", "#efe0f5"),
    "sync": ("#00838f", "#d9f1f3"),
    "daten": ("#1565c0", "#dde9fb"),
    "modem": ("#e65100", "#ffe9d6"),
    "belegt": ("#9e9e9e", "#f3f3f3"),
}
LEGENDE = [("3v3", "3V3"), ("gnd", "GND"), ("sccb", "SCCB (wie I²C)"), ("takt", "Takt: XCLK, PCLK"),
           ("sync", "VSYNC, HREF"), ("daten", "Daten D0–D7"), ("modem", "Modem A7670-HAT"),
           ("belegt", "belegt, frei lassen")]

# Vom Board belegt (Schaltplan Waveshare) oder Strapping-Pins
BELEGT = {43: "Konsole (CH343)", 44: "Konsole (CH343)", 38: "RGB-LED", 37: "PSRAM", 36: "PSRAM",
          35: "PSRAM", 0: "BOOT-Taste", 45: "Strapping-Pin, frei lassen", 46: "Strapping-Pin, frei lassen",
          20: "USB D+", 19: "USB D−"}

# Modem am Board (docs/15): Anschluss am HAT, GPIO, Name am Board, Hinweis
MODEM = [("P2 RX (Modem empfängt)", 16, "HAT RX", "über 1 kΩ"),
         ("P2 TX (Modem sendet)", 17, "HAT TX", "über 1 kΩ"),
         ("P2 PWR", 11, "HAT PWR", "über 1 kΩ, High = Taste gedrückt (später)"),
         ("TP1 RI (Litze anlöten)", 9, "HAT RI", "über 1 kΩ (später)"),
         ("TP2 DTR (Litze anlöten)", 10, "HAT DTR", "über 1 kΩ (später)")]
MODEM_GND = ("rechts", 21)

TEXT = "#212121"
GRAU = "#757575"


def kamerapins():
    text = PINS_H.read_text(encoding="utf-8")
    teile = text.split("#if defined(PINS_VORTEST)", 1)
    if len(teile) < 2:
        raise SystemExit(f"Block PINS_VORTEST fehlt in {PINS_H}")
    block = teile[1].split("#elif", 1)[0]
    pins = {m[1]: int(m[2]) for m in re.finditer(r"#define\s+PIN_(\w+)\s+(-?\d+)", block)}
    fehlt = [s for s in MODUL if s not in ("3V3", "GND", "RESET", "PWDN") and pins.get(s, -1) < 0]
    if fehlt:
        raise SystemExit(f"In {PINS_H} fehlen Pins für: {', '.join(fehlt)}")
    return pins


def lage(gpio):
    for seite, leiste in (("links", LINKS), ("rechts", RECHTS)):
        if gpio in leiste:
            return seite, leiste.index(gpio) + 1
    raise SystemExit(f"GPIO {gpio} liegt an keiner Stiftleiste des Boards")


def belegung(pins):
    """(seite, nr) -> (gruppe, signal, rest, gestrichelt). Doppelte Belegung bricht ab."""
    b = {}

    def setzen(ort, gruppe, signal, rest, gestrichelt=False):
        key = ort if isinstance(ort, tuple) else lage(ort)
        if key in b:
            raise SystemExit(f"{key[0]} {key[1]} doppelt belegt: {b[key][1] or b[key][2]} und {signal or rest}")
        b[key] = (gruppe, signal, rest, gestrichelt)

    setzen(("links", 1), "3v3", "3V3", " → Schiene")
    setzen(("links", 22), "gnd", "GND", " → Schiene")
    setzen(("rechts", 1), "gnd", "GND", " → Schiene")
    setzen(MODEM_GND, "gnd", "GND", " · Modem", True)
    setzen(("links", 21), "belegt", "", "frei lassen (5 V)")
    for s in MODUL:
        if pins.get(s, -1) >= 0:
            rest = " · Kamera, Pull-up" if GRUPPE[s] == "sccb" else " · Kamera"
            setzen(pins[s], GRUPPE[s], s, rest)
    for _, gpio, kurz, _ in MODEM:
        setzen(gpio, "modem", kurz, " · über 1 kΩ", True)
    for gpio, text in BELEGT.items():
        setzen(gpio, "belegt", "", text)
    return b


class Svg:
    def __init__(self):
        self.teile = []

    def text(self, x, y, s, gr=2.4, anker="start", fett=False, farbe=TEXT):
        fw = ' font-weight="bold"' if fett else ""
        self.teile.append(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{gr}" text-anchor="{anker}"{fw} '
                          f'fill="{farbe}">{escape(s)}</text>')

    def mehrteilig(self, x, y, stuecke, gr=2.4, anker="start"):
        """stuecke: Liste aus (text, farbe, fett)"""
        spans = []
        for s, farbe, fett in stuecke:
            fw = ' font-weight="bold"' if fett else ""
            spans.append(f'<tspan fill="{farbe}"{fw}>{escape(s)}</tspan>')
        self.teile.append(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{gr}" text-anchor="{anker}">'
                          f'{"".join(spans)}</text>')

    def rect(self, x, y, b, h, fill="none", stroke="none", sw=0.25, rx=0, gestrichelt=False):
        d = ' stroke-dasharray="1.2 0.8"' if gestrichelt else ""
        self.teile.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{b:.2f}" height="{h:.2f}" rx="{rx}" '
                          f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')

    def linie(self, x1, y1, x2, y2, farbe, sw=0.3, gestrichelt=False):
        d = ' stroke-dasharray="1.2 0.8"' if gestrichelt else ""
        self.teile.append(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" '
                          f'stroke="{farbe}" stroke-width="{sw}"{d}/>')

    def kreis(self, x, y, r, fill, stroke, sw=0.25):
        self.teile.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="{fill}" stroke="{stroke}" '
                          f'stroke-width="{sw}"/>')

    def pfad(self, d, farbe, sw=0.3):
        self.teile.append(f'<path d="{d}" fill="none" stroke="{farbe}" stroke-width="{sw}"/>')

    def fertig(self):
        return ('<?xml version="1.0" encoding="UTF-8"?>\n'
                '<svg xmlns="http://www.w3.org/2000/svg" width="297mm" height="210mm" viewBox="0 0 297 210" '
                'font-family="Helvetica, Arial, sans-serif">\n'
                '<rect width="297" height="210" fill="#ffffff"/>\n' + "\n".join(self.teile) + "\n</svg>\n")


# ------------------------------------------------------------------ Board

P, Y0 = 6.8, 39.0  # Abstand der Pins, Mitte von Nr. 1
XL, XR = 61.5, 100.5  # Mitte der Pins links und rechts
QS = 3.2  # Pin-Quadrat
TAG_B, TAG_H = 42, 5.0


def pin_y(nr):
    return Y0 + (nr - 1) * P


def board(svg, b):
    svg.rect(58, 25, 46, 165, fill="#f7f7f2", stroke="#616161", sw=0.35, rx=2.5)
    # Funkmodul mit Antenne oben
    svg.rect(66, 27, 30, 9, fill="#e6e6e6", stroke="#9e9e9e", rx=1)
    svg.pfad("M69,31.5 h3 v-2.5 h3 v2.5 h3 v-2.5 h3 v2.5 h3 v-2.5 h3 v2.5 h3", "#9e9e9e", 0.35)
    svg.text(81, 34.7, "Antenne", 1.9, "middle", farbe=GRAU)
    # unten: Tasten und USB-C
    svg.kreis(66.5, 186.2, 1.3, "#e0e0e0", "#757575")
    svg.text(68.6, 186.9, "BOOT", 1.8, farbe=GRAU)
    svg.kreis(95.5, 186.2, 1.3, "#e0e0e0", "#757575")
    svg.text(93.4, 186.9, "RESET", 1.8, "end", farbe=GRAU)
    svg.rect(75.5, 185, 11, 6.5, fill="#bdbdbd", stroke="#757575", rx=1.5)
    svg.text(81, 195.6, "USB-C", 2.4, "middle", farbe=GRAU)
    svg.text(14, 23.6, "Leiste links (P1), Nr. ab Antenne", 2.3, farbe=GRAU)
    svg.text(148, 23.6, "Leiste rechts (P2), Nr. ab Antenne", 2.3, "end", farbe=GRAU)

    for seite, leiste, x in (("links", LINKS, XL), ("rechts", RECHTS, XR)):
        links = seite == "links"
        for i, name in enumerate(leiste):
            nr = i + 1
            y = pin_y(nr)
            info = b.get((seite, nr))
            gruppe = info[0] if info else None
            linie, flaeche = FARBE[gruppe] if gruppe else ("#9e9e9e", "#ffffff")
            svg.rect(x - QS / 2, y - QS / 2, QS, QS, fill=flaeche, stroke=linie, sw=0.35)
            svg.text(x + 2.6 if links else x - 2.6, y + 0.7, str(nr), 1.9, "start" if links else "end", farbe="#9e9e9e")
            beschriftung = name if isinstance(name, str) else f"GPIO{name}"
            aktiv = gruppe is not None and gruppe != "belegt"
            svg.text(x + 6.0 if links else x - 6.0, y + 0.85, beschriftung, 2.4, "start" if links else "end",
                     fett=aktiv, farbe=TEXT if (aktiv or gruppe is None) else GRAU)
            if not info:
                continue
            _, signal, rest, gestrichelt = info
            if links:
                x0, lx1, lx2, tx, anker = 56 - TAG_B, 56, x - QS / 2, 54.5, "end"
            else:
                x0, lx1, lx2, tx, anker = 106, x + QS / 2, 106, 107.5, "start"
            svg.linie(lx1, y, lx2, y, linie, 0.35, gestrichelt)
            svg.rect(x0, y - TAG_H / 2, TAG_B, TAG_H, fill=flaeche, stroke=linie, sw=0.3, rx=1.2,
                     gestrichelt=gestrichelt)
            stuecke = []
            if signal:
                stuecke.append((signal, linie, True))
            stuecke.append((rest, TEXT if signal else GRAU, False))
            svg.mehrteilig(tx, y + 0.85, stuecke, 2.4, anker)


# ------------------------------------------------------------------ Tabellen

def tabelle(svg, x0, y0, spalten, zeilen, farben, zh=3.8, gr=2.3):
    """spalten: Liste (titel, breite). zeilen: Listen von Texten. farben: Gruppe je Zeile."""
    breite = sum(b for _, b in spalten)
    svg.rect(x0, y0, breite, zh, fill="#eeeeee")
    x = x0
    for titel, b in spalten:
        svg.text(x + 1.2, y0 + zh * 0.7, titel, gr, fett=True)
        x += b
    for i, (zeile, gruppe) in enumerate(zip(zeilen, farben)):
        y = y0 + (i + 1) * zh
        if i % 2:
            svg.rect(x0, y, breite, zh, fill="#f8f8f8")
        svg.rect(x0, y, 1.3, zh, fill=FARBE[gruppe][0])
        x = x0
        for j, ((_, b), wert) in enumerate(zip(spalten, zeile)):
            svg.text(x + 1.2 + (0.6 if j == 0 else 0), y + zh * 0.7, wert, gr,
                     fett=(j == 1), farbe=FARBE[gruppe][0] if j == 1 else TEXT)
            x += b
    unten = y0 + (len(zeilen) + 1) * zh
    svg.linie(x0, unten, x0 + breite, unten, "#bdbdbd", 0.2)
    return unten


def kamera(svg, pins):
    svg.text(152, 29, "Kamera OV7670 ohne FIFO", 3.4, fett=True)
    svg.text(152, 32.8, "Stiftleiste 2 × 9, übliche Belegung (wie J15 der Platine): mit dem Aufdruck vergleichen",
             2.1, farbe=GRAU)
    svg.text(152, 36.0, "Aufdruck manchmal kurz: SCL = SIOC, SDA = SIOD, VS = VSYNC, HS = HREF, PLK = PCLK, "
                        "XLK = XCLK, RET = RESET", 2.1, farbe=GRAU)
    zh, y0 = 3.8, 38.0
    # Bild der Stiftleiste, je Reihe zwei Tabellenzeilen hoch
    svg.rect(162, y0 + zh, 14, 9 * 2 * zh, fill="#fafafa", stroke="#9e9e9e", rx=1)
    for k in range(9):
        y = y0 + zh + zh + 2 * zh * k
        for spalte, x in ((0, 166.0), (1, 172.0)):
            nr = 2 * k + spalte + 1
            sig = MODUL[nr - 1]
            linie, flaeche = FARBE[GRUPPE[sig]]
            svg.rect(x - 1.8, y - 1.8, 3.6, 3.6, fill=flaeche, stroke=linie, sw=0.35)
            svg.text(x, y + 0.6, str(nr), 1.7, "middle", farbe=TEXT)
            if spalte == 0:
                svg.text(160.5, y + 0.8, sig, 2.3, "end", fett=True, farbe=linie)
            else:
                svg.text(177.5, y + 0.8, sig, 2.3, "start", fett=True, farbe=linie)

    zeilen, farben = [], []
    for nr, sig in enumerate(MODUL, 1):
        if sig == "3V3":
            ort, gpio, hinweis = "Schiene 3V3", "–", "Schiene an links 1"
        elif sig == "GND":
            ort, gpio, hinweis = "Schiene GND", "–", "Schiene an links 22 und rechts 1"
        elif sig == "RESET":
            ort, gpio, hinweis = "Schiene 3V3", "–", "High = läuft (Low setzt zurück)"
        elif sig == "PWDN":
            ort, gpio, hinweis = "Schiene GND", "–", "Low = an (High schaltet ab)"
        else:
            seite, n = lage(pins[sig])
            ort, gpio = f"{seite} {n}", str(pins[sig])
            hinweis = {"sccb": "Pull-up 4,7 kΩ zu 3V3, Skizze unten", "takt": "Kabel kurz halten"}.get(GRUPPE[sig], "")
        zeilen.append([str(nr), sig, ort, gpio, hinweis])
        farben.append(GRUPPE[sig])
    spalten = [("Stift", 8), ("OV7670", 15), ("am Board", 21), ("GPIO", 9), ("Hinweis", 46)]
    return tabelle(svg, 188, y0, spalten, zeilen, farben, zh)


def modem(svg, y0):
    svg.text(152, y0, "Modem A7670E Cat-1/GNSS HAT", 3.4, fett=True)
    svg.text(152, y0 + 3.8, "3,3-V-Pegel macht das HAT selbst. Erster Test nur mit GND, RX und TX, das Modem startet von selbst (docs/15).",
             2.1, farbe=GRAU)
    seite, n = MODEM_GND
    zeilen = [["P2 GND", f"{seite} {n}", "–", "gemeinsame Masse"]]
    farben = ["gnd"]
    for hat, gpio, _, hinweis in MODEM:
        s, nr = lage(gpio)
        zeilen.append([hat, f"{s} {nr}", str(gpio), hinweis])
        farben.append("modem")
    zeilen.append(["USB-C am HAT", "–", "–", "USB-Netzteil ≥ 2 A, Kabel A auf C; P2 5V frei"])
    farben.append("modem")
    spalten = [("HAT", 40), ("am Board", 21), ("GPIO", 9), ("Hinweis", 65)]
    return tabelle(svg, 152, y0 + 6.0, spalten, zeilen, farben)


def pullup_skizze(svg, x0, y0):
    """Pull-up an SIOD: Die Leitung Kamera–GPIO bleibt durchgehend, der Widerstand zweigt zur 3V3-Schiene ab.
    Gibt die Unterkante zurück."""
    b, h = 44, 30
    gruen, rot = FARBE["sccb"][0], FARBE["3v3"][0]
    svg.rect(x0, y0, b, h, fill="#fafafa", stroke="#bdbdbd", sw=0.25, rx=1.2)
    svg.text(x0 + 2, y0 + 3.9, "Pull-up, je einer an SIOD und SIOC", 2.2, fett=True)
    yw, xj = y0 + 9.5, x0 + 24.5  # Leitung Kamera–GPIO, Abzweig
    svg.mehrteilig(x0 + 2, yw + 0.8, [("Kamera ", TEXT, False), ("SIOD", gruen, True)], 2.2)
    svg.linie(x0 + 17, yw, x0 + 33, yw, gruen, 0.45)
    svg.kreis(xj, yw, 0.7, gruen, gruen)
    svg.text(x0 + 34, yw + 0.8, "GPIO 1", 2.2, fett=True)
    svg.linie(xj, yw, xj, yw + 3.5, TEXT, 0.35)
    svg.rect(xj - 1.5, yw + 3.5, 3, 7, fill="#ffffff", stroke=TEXT, sw=0.35)
    svg.linie(xj, yw + 10.5, xj, yw + 14, TEXT, 0.35)
    svg.text(xj + 3, yw + 7.8, "4,7 kΩ", 2.2, fett=True)
    svg.text(xj - 3, yw + 6.4, "zweigt ab,", 2.0, "end", farbe=GRAU)
    svg.text(xj - 3, yw + 9.2, "nicht in Reihe", 2.0, "end", farbe=GRAU)
    svg.linie(x0 + 16, yw + 14, x0 + 33, yw + 14, rot, 0.7)
    svg.text(xj, yw + 17.4, "3V3-Schiene", 2.2, "middle", farbe=rot)
    return y0 + h


def hinweise(svg, y):
    punkte = [
        "Steckbrett: 3V3 (links 1) und GND (links 22, rechts 1) je auf eine Schiene. Daran Kamera, RESET, PWDN "
        "und die zwei Pull-ups (Skizze rechts). SIOC an GPIO 2 genauso wie SIOD an GPIO 1.",
        "Nicht benutzen: GPIO 35–37 (PSRAM), 43/44 (Konsole über den CH343), 19/20 (USB), 38 (RGB-LED), "
        "0 (BOOT-Taste), 45/46 (Strapping-Pins). 5V0 frei lassen.",
        "Kabel kurz halten, vor allem XCLK und PCLK. Den Leitungstest macht die Firmware selbst "
        "(Browser, firmware/kameratest/README.md).",
    ]
    skizze_unten = pullup_skizze(svg, 243, y - 3.4)
    for p in punkte:
        for i, z in enumerate(textwrap.wrap(p, 76)):
            svg.text(152, y, ("• " if i == 0 else "  ") + z, 2.3)
            y += 3.3
        y += 0.8
    # Legende in zwei Reihen
    y = max(y, skizze_unten + 2.0) + 1.5
    for i, (gruppe, text) in enumerate(LEGENDE):
        x = 152 + (i % 4) * 34
        yy = y + (i // 4) * 4.6
        linie, flaeche = FARBE[gruppe]
        svg.rect(x, yy - 2.4, 3.2, 3.2, fill=flaeche, stroke=linie, sw=0.35, gestrichelt=gruppe == "modem")
        svg.text(x + 4.4, yy, text, 2.3)
    return y + 9.2


def main():
    pins = kamerapins()
    b = belegung(pins)
    svg = Svg()
    svg.text(10, 12, "Vortest am Steckbrett: Pinbelegung", 6, fett=True)
    svg.text(287, 12, f"Stand {STAND}", 2.4, "end", farbe=GRAU)
    svg.text(10, 18, "Waveshare ESP32-S3-DEV-KIT-N8R8 von oben (Antenne oben, USB-C unten) · Kamera OV7670 "
                     "ohne FIFO · Modem A7670E Cat-1/GNSS HAT", 2.8, farbe=GRAU)
    board(svg, b)
    unten = kamera(svg, pins)
    unten = modem(svg, unten + 7.5)
    hinweise(svg, unten + 5.5)
    svg.text(10, 204, "Quellen: Kamerapins aus firmware/kameratest/src/pins.h (PINS_VORTEST), Stiftleisten aus dem "
                      "Schaltplan von Waveshare (P1 links, P2 rechts, Nr. 1 an der Antenne), Modem aus docs/15. "
                      "Erzeugt mit hardware/pinbelegung_vortest.py.", 1.9, farbe=GRAU)
    AUSGABE.write_text(svg.fertig(), encoding="utf-8")
    print(f"{AUSGABE.name} geschrieben: {len(b)} Pins beschriftet, Kamera aus {PINS_H.relative_to(HIER.parent)}")


if __name__ == "__main__":
    main()
