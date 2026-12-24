#!/usr/bin/env python3
"""Übersicht der Pinbelegung für den Vortest am Steckbrett (docs/15, „Vortest auf dem Steckbrett“).

Waveshare ESP32-S3-DEV-KIT-N8R8 von oben (Antenne oben, USB-C unten), Kamera OV7670 ohne FIFO,
Modem A7670E Cat-1/GNSS HAT. Schreibt pinbelegung_vortest.svg im Format A4 quer (nicht maßstäblich)
und schaltplan_vortest.svg (A3 quer): die ganze Schaltung mit Kamera, Modem und Chipleser FK-134H,
versorgt aus einem NP-F-Akku mit Akkuplatte (Ausgänge laut Aufdruck der Platte, Foto vom
17.12.2026). Der ESP32 hängt seit 24.12.2026 über einen Linearregler am 8-V-Ausgang statt an USB:
Der USB-Ausgang schaltet vermutlich ab, wenn er zu wenig Strom zieht. Kein Schaltregler, mit einem
Step-down-Wandler war die Reichweite des Lesers viel kleiner (Angabe des Entwicklers, 24.12.2026).

    cd hardware && python3 pinbelegung_vortest.py

Quellen: Die Kamerapins kommen aus firmware/kameratest/src/pins.h (Block PINS_VORTEST), damit
Übersicht und Firmware nicht auseinanderlaufen. Stiftleisten P1 (links) und P2 (rechts) aus dem
Schaltplan von Waveshare, ihre Lage aus dem Pinout-Bild (gleich wie beim ESP32-S3-DevKitC-1).
Modem: Pins aus firmware/modemtest/src/pins.h, Anschlüsse aus docs/15. Chipleser: Pin aus firmware/verbindungstest/src/pins_leser.h, Beschaltung wie in
der Napfstation (firmware/teststation/README.md, Variante A). Nur Standardbibliothek.
"""

import pathlib
import re
import textwrap
from html import escape

HIER = pathlib.Path(__file__).resolve().parent
PINS_H = HIER.parent / "firmware" / "kameratest" / "src" / "pins.h"
MODEM_H = HIER.parent / "firmware" / "modemtest" / "src" / "pins.h"
LESER_H = HIER.parent / "firmware" / "verbindungstest" / "src" / "pins_leser.h"
AUSGABE = HIER / "pinbelegung_vortest.svg"
AUSGABE_PLAN = HIER / "schaltplan_vortest.svg"
STAND = "24.12.2026"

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
    "leser": ("#795548", "#f3e9e4"),
    "5v": ("#9e7700", "#fff5d6"),
    "belegt": ("#9e9e9e", "#f3f3f3"),
}
LEGENDE = [("3v3", "3V3"), ("gnd", "GND"), ("sccb", "SCCB (wie I²C)"), ("takt", "Takt: XCLK, PCLK"),
           ("sync", "VSYNC, HREF"), ("daten", "Daten D0–D7"), ("modem", "Modem A7670-HAT"),
           ("leser", "Chipleser FK-134H"), ("5v", "5 V vom Regler"),
           ("belegt", "belegt, frei lassen")]

# Vom Board belegt (Schaltplan Waveshare) oder Strapping-Pins
BELEGT = {43: "Konsole (CH343)", 44: "Konsole (CH343)", 38: "RGB-LED", 37: "PSRAM", 36: "PSRAM",
          35: "PSRAM", 0: "BOOT-Taste", 45: "Strapping-Pin, frei lassen", 46: "Strapping-Pin, frei lassen",
          20: "USB D+", 19: "USB D−"}


def vortestpins(datei):
    """PIN_… aus dem Block PINS_VORTEST einer pins.h"""
    teile = datei.read_text(encoding="utf-8").split("#if defined(PINS_VORTEST)", 1)
    if len(teile) < 2:
        raise SystemExit(f"Block PINS_VORTEST fehlt in {datei}")
    block = teile[1].split("#elif", 1)[0]
    return {m[1]: int(m[2]) for m in re.finditer(r"#define\s+PIN_(\w+)\s+(-?\d+)", block)}


# Modem am Board (docs/15): Anschluss am HAT, GPIO, Name am Board, Hinweis
_M = vortestpins(MODEM_H)
MODEM = [("P2 RX (Modem empfängt)", _M["MODEM_TX"], "HAT RX", "über 1 kΩ"),
         ("P2 TX (Modem sendet)", _M["MODEM_RX"], "HAT TX", "über 1 kΩ"),
         ("P2 PWR", _M["MODEM_PWR"], "HAT PWR", "über 1 kΩ, High = Taste gedrückt"),
         ("TP1 RI (Litze anlöten)", _M["MODEM_RI"], "HAT RI", "über 1 kΩ"),
         ("TP2 DTR (Litze anlöten)", _M["MODEM_DTR"], "HAT DTR", "über 1 kΩ")]
MODEM_GND = ("rechts", 21)

TEXT = "#212121"
GRAU = "#757575"


def kamerapins():
    pins = vortestpins(PINS_H)
    fehlt = [s for s in MODUL if s not in ("3V3", "GND", "RESET", "PWDN") and pins.get(s, -1) < 0]
    if fehlt:
        raise SystemExit(f"In {PINS_H} fehlen Pins für: {', '.join(fehlt)}")
    return pins


def leserpin():
    m = re.search(r"#define\s+PIN_LESER_RX\s+(\d+)", LESER_H.read_text(encoding="utf-8"))
    if not m:
        raise SystemExit(f"PIN_LESER_RX fehlt in {LESER_H}")
    return int(m[1])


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
    setzen(("links", 21), "5v", "5 V", " · vom Regler, über Diode", True)
    for s in MODUL:
        if pins.get(s, -1) >= 0:
            rest = " · Kamera, Pull-up" if GRUPPE[s] == "sccb" else " · Kamera"
            setzen(pins[s], GRUPPE[s], s, rest)
    for _, gpio, kurz, _ in MODEM:
        setzen(gpio, "modem", kurz, " · über 1 kΩ", True)
    setzen(leserpin(), "leser", "Leser TXD", " · über Diode", True)
    for gpio, text in BELEGT.items():
        setzen(gpio, "belegt", "", text)
    return b


class Svg:
    def __init__(self, breite=297, hoehe=210):
        self.breite, self.hoehe = breite, hoehe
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
                f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.breite}mm" height="{self.hoehe}mm" '
                f'viewBox="0 0 {self.breite} {self.hoehe}" font-family="Helvetica, Arial, sans-serif">\n'
                f'<rect width="{self.breite}" height="{self.hoehe}" fill="#ffffff"/>\n' + "\n".join(self.teile) + "\n</svg>\n")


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
    svg.text(152, y0 + 3.8, "3,3-V-Pegel macht das HAT selbst. Für den ersten Test reichen GND, RX, TX und PWR (docs/15).",
             2.1, farbe=GRAU)
    seite, n = MODEM_GND
    zeilen = [["P2 GND", f"{seite} {n}", "–", "gemeinsame Masse"]]
    farben = ["gnd"]
    for hat, gpio, _, hinweis in MODEM:
        s, nr = lage(gpio)
        zeilen.append([hat, f"{s} {nr}", str(gpio), hinweis])
        farben.append("modem")
    zeilen.append(["USB-C am HAT", "–", "–", "USB-A der Akkuplatte, Kabel A auf C; P2 5V frei"])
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
        "0 (BOOT-Taste), 45/46 (Strapping-Pins).",
        f"Chipleser an GPIO {leserpin()} nur über Diode und Widerstand, 5V0 nur vom Linearregler über eine Diode, "
        "nie 8 V: schaltplan_vortest.svg.",
        "Kabel kurz halten, vor allem XCLK und PCLK. Leitungstest: firmware/kameratest.",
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
        x = 152 + (i % 5) * 27.5
        yy = y + (i // 5) * 4.6
        linie, flaeche = FARBE[gruppe]
        svg.rect(x, yy - 2.4, 3.2, 3.2, fill=flaeche, stroke=linie, sw=0.35, gestrichelt=gruppe in ("modem", "leser", "5v"))
        svg.text(x + 4.4, yy, text, 2.3)
    return y + 9.2


# ------------------------------------------------------------------ Schaltplan (A3)

PLUS = "#ad1457"  # 8 V vom Akku, bewusst anders als 3V3
V5 = FARBE["5v"][0]  # 5 V vom Linearregler


def schaltplan(pins):
    """Ganze Schaltung am Steckbrett: Kamera links, ESP32 in der Mitte, Chipleser und Modem rechts.
    Die Reihenfolge der Pins am ESP32 folgt der Schaltung, die Lage am Board steht als Nummer dabei."""
    svg = Svg(420, 297)
    rot, schwarz, braun, orange = (FARBE[g][0] for g in ("3v3", "gnd", "leser", "modem"))
    svg.text(12, 14, "Vortest am Steckbrett: Schaltplan", 7, fett=True)
    svg.text(408, 14, f"Stand {STAND}", 2.8, "end", farbe=GRAU)
    svg.text(12, 21, "ESP32-S3 mit Kamera OV7670, Modem A7670E Cat-1/GNSS HAT und Chipleser FK-134H, alles aus einem NP-F-Akku · "
                     "Lage der Pins am Board: pinbelegung_vortest.svg", 3.2, farbe=GRAU)

    Y3, YG = 33, 192                      # Schienen
    EL, ER, EO, EU = 178, 238, 45, 178    # ESP32

    def pin(x, y, farbe):
        svg.rect(x - 1.5, y - 1.5, 3, 3, fill="#ffffff", stroke=farbe, sw=0.4)

    def knoten(x, y, farbe):
        svg.kreis(x, y, 0.9, farbe, farbe)

    def widerstand_h(x, y, text):
        svg.rect(x - 5, y - 1.5, 10, 3, fill="#ffffff", stroke=TEXT, sw=0.4)
        svg.text(x, y + 0.85, text, 2.3, "middle")

    def widerstand_v(x, y, text):
        svg.rect(x - 1.6, y - 4.5, 3.2, 9, fill="#ffffff", stroke=TEXT, sw=0.4)
        svg.text(x + 3, y + 0.9, text, 2.8, fett=True)

    def kondensator_v(x, oben, unten, farbe_oben, farbe_unten):
        ym = (oben + unten) / 2
        svg.linie(x, oben, x, ym - 0.7, farbe_oben, 0.5)
        svg.linie(x, ym + 0.7, x, unten, farbe_unten, 0.5)
        for y in (ym - 0.7, ym + 0.7):
            svg.linie(x - 2.6, y, x + 2.6, y, TEXT, 0.6)

    def ort(gpio):
        seite, nr = lage(gpio)
        return f"{seite} {nr}"

    # Schienen
    svg.linie(80, Y3, 262, Y3, rot, 1.0)
    svg.text(81, Y3 - 2, "3V3-Schiene (nur aus dem ESP32-Board)", 2.8, fett=True, farbe=rot)
    svg.linie(80, YG, 410, YG, schwarz, 1.0)
    svg.text(81, YG + 4.6, "GND-Schiene (gemeinsame Masse von Board, Kamera, Modem, Lesemodul, Regler und Akku)", 2.8,
             fett=True, farbe=schwarz)
    svg.text(410, YG + 4.6, "Punkt = verbunden, Bogen = nicht verbunden", 2.5, "end", farbe=GRAU)

    # ---- ESP32
    svg.rect(EL, EO, ER - EL, EU - EO, fill="#f7f7f2", stroke="#616161", sw=0.5, rx=2)
    xm = (EL + ER) / 2
    svg.text(xm, 51.8, "Waveshare", 3.0, "middle", fett=True)
    svg.text(xm, 55.8, "ESP32-S3-DEV-KIT-N8R8", 3.0, "middle", fett=True)
    svg.linie(xm, Y3, xm, EO, rot, 0.6)
    pin(xm, EO, rot)
    knoten(xm, Y3, rot)
    svg.text(xm + 3, EO - 2.6, "3V3 (links 1)", 2.6, farbe=rot)
    svg.linie(xm, EU, xm, YG, schwarz, 0.6)
    pin(xm, EU, schwarz)
    knoten(xm, YG, schwarz)
    svg.text(xm + 3, EU + 5.2, "GND (links 22, rechts 1 und 21)", 2.6, farbe=schwarz)
    y5 = EU - 8
    pin(ER, y5, V5)
    svg.text(ER - 3, y5 + 1, "5V0", 2.8, "end", fett=True, farbe=V5)
    svg.text(ER - 17, y5 + 1, "links 21", 2.3, "end", farbe=GRAU)
    svg.text(EL + 3, y5 + 1, "USB-C: nur Mac", 2.3, farbe=GRAU)
    svg.text(EL + 3, y5 + 4.2, "(Flashen, Konsole)", 2.3, farbe=GRAU)

    # ---- Kamera: 18 Stifte, Leitungen gerade zum ESP32
    reihen = ["3V3", "RESET", "SIOC", "SIOD", "VSYNC", "HREF", "PCLK", "XCLK",
              "D7", "D6", "D5", "D4", "D3", "D2", "D1", "D0", "PWDN", "GND"]
    assert sorted(reihen) == sorted(MODUL)
    KL, KR, dy = 14, 72, 7.0
    yk = {s: 51 + i * dy for i, s in enumerate(reihen)}
    svg.rect(KL, EO, KR - KL, EU - EO, fill="#f7f7f2", stroke="#616161", sw=0.5, rx=2)
    svg.text(KL + 4, 53, "Kamera OV7670", 3.4, fett=True)
    svg.text(KL + 4, 57.2, "ohne FIFO, 2 × 9 Stifte", 2.6, farbe=GRAU)
    svg.kreis(KL + 19, 112, 12, "#ffffff", "#616161", 0.5)
    svg.kreis(KL + 19, 112, 7.5, "#e3e6e8", "#616161", 0.4)
    svg.kreis(KL + 19, 112, 3, "#263238", "#263238")
    svg.text(KL + 4, EU - 8.2, "Zahl am Stift: Nr. der", 2.3, farbe=GRAU)
    svg.text(KL + 4, EU - 5.0, "Leiste, Aufdruck prüfen", 2.3, farbe=GRAU)
    for s, y in yk.items():
        farbe = FARBE[GRUPPE[s]][0]
        pin(KR, y, farbe)
        svg.text(KR, y + 0.7, str(MODUL.index(s) + 1), 1.8, "middle")
        svg.text(KR - 3, y + 1, s, 2.8, "end", fett=True, farbe=farbe)
        if s in ("3V3", "RESET", "PWDN", "GND"):
            continue
        svg.linie(KR + 1.5, y, EL - 1.5, y, farbe, 0.5)
        pin(EL, y, farbe)
        svg.text(EL + 3, y + 1, f"GPIO {pins[s]}", 2.8, fett=True, farbe=farbe)
        svg.text(EL + 17, y + 1, ort(pins[s]), 2.3, farbe=GRAU)
    xv = 84
    for oben, unten, schiene, farbe in (("3V3", "RESET", Y3, rot), ("GND", "PWDN", YG, schwarz)):
        svg.linie(KR + 1.5, yk[oben], xv, yk[oben], farbe, 0.5)
        svg.linie(KR + 1.5, yk[unten], xv, yk[unten], farbe, 0.5)
        svg.linie(xv, yk[unten], xv, schiene, farbe, 0.5)
        knoten(xv, yk[oben], farbe)
        knoten(xv, schiene, farbe)
    svg.text(xv + 2.5, yk["RESET"] + 1, "High = läuft", 2.3, farbe=GRAU)
    svg.text(xv + 2.5, yk["PWDN"] + 1, "Low = an", 2.3, farbe=GRAU)
    # Pull-ups. SIOD kreuzt SIOC mit einem Bogen (keine Verbindung)
    gruen = FARBE["sccb"][0]
    for s, x in (("SIOC", 118), ("SIOD", 142)):
        y = yk[s]
        svg.linie(x, Y3, x, 41.5, rot, 0.5)
        widerstand_v(x, 46, "4,7 kΩ")
        if s == "SIOC":
            svg.linie(x, 50.5, x, y, gruen, 0.5)
        else:
            yq = yk["SIOC"]
            svg.pfad(f"M{x},50.5 V{yq - 1.6} a1.6,1.6 0 0 1 0,3.2 V{y}", gruen, 0.5)
        knoten(x, Y3, rot)
        knoten(x, y, gruen)
    svg.text(128, yk["XCLK"] - dy / 2 + 0.9, "XCLK und PCLK so kurz wie möglich", 2.3, "middle", farbe=GRAU)

    # ---- Chipleser rechts oben
    gpio = leserpin()
    yt = 62
    LL, LR = 306, 336
    svg.rect(LL, 42, LR - LL, 44, fill="#f7f7f2", stroke="#616161", sw=0.5, rx=2)
    svg.text(LL + 4, 48.5, "Chipleser", 3.2, fett=True)
    svg.text(LL + 4, 52.6, "FK-134H (fonkan)", 2.6, farbe=GRAU)
    pin(ER, yt, braun)
    svg.text(ER - 3, yt + 1, f"GPIO {gpio}", 2.8, "end", fett=True, farbe=braun)
    svg.text(ER - 17, yt + 1, ort(gpio), 2.3, "end", farbe=GRAU)
    svg.linie(ER + 1.5, yt, 276, yt, braun, 0.5)
    svg.pfad(f"M276,{yt - 3} v6 l6,-3 z", TEXT, 0.45)
    svg.pfad(f"M282,{yt - 3} v6", TEXT, 0.8)                       # Kathode zum Modul
    svg.linie(282, yt, LL - 1.5, yt, braun, 0.5)
    svg.text(279, yt - 5, "BAT85", 2.8, "middle", fett=True)
    svg.text(279, yt + 6.8, "Ring (Kathode)", 2.4, "middle")
    svg.text(279, yt + 10, "zum Modul", 2.4, "middle")
    xk = 258
    svg.linie(xk, Y3, xk, 41.5, rot, 0.5)
    widerstand_v(xk, 46, "10 kΩ")
    svg.linie(xk, 50.5, xk, yt, braun, 0.5)
    knoten(xk, Y3, rot)
    knoten(xk, yt, braun)
    svg.text(xk, yt + 4.8, "hier messen:", 2.4, "middle", farbe=braun)
    svg.text(xk, yt + 8, "ca. 3,3 V in Ruhe", 2.4, "middle", farbe=braun)
    pin(LL, yt, braun)
    svg.text(LL, yt + 0.7, "5", 1.9, "middle")
    svg.text(LL + 3, yt + 1, "TXD", 2.8, fett=True, farbe=braun)
    svg.text(LL + 3, yt + 8.5, "Pin 3, 4, 6, 7 frei", 2.3, farbe=GRAU)
    yv, yl = yt, 78
    for y, nr, name, farbe in ((yv, 9, "VCC 5–9 V", PLUS), (yl, 8, "GND", schwarz)):
        pin(LR, y, farbe)
        svg.text(LR, y + 0.7, str(nr), 1.9, "middle")
        svg.text(LR - 3, y + 1, name, 2.8, "end", fett=True, farbe=farbe)
    # Schwingkreis darunter: Antenne zwischen Pin 1 und 2, C1 und Trimmer parallel von Pin 2 nach Pin 8
    ya1, yk1, xr = 94, 108, 366
    x1, x2, xc1, xt = 311, 321, 330, 349
    for x, nr in ((x1, 1), (x2, 2)):
        svg.linie(x, 87.5, x, ya1, braun, 0.5)
        pin(x, 86, braun)
        svg.text(x, 86.7, str(nr), 1.9, "middle")
    svg.text(x1, 83, "ANT1", 2.4, "middle", farbe=braun)
    svg.text(x2, 83, "ANT2", 2.4, "middle", farbe=braun)
    svg.pfad(f"M{x1},{ya1}" + " a1.25,1.25 0 0 1 2.5,0" * 4, braun, 0.6)
    svg.linie(x2, ya1, xt, ya1, braun, 0.5)
    knoten(x2, ya1, braun)
    knoten(xc1, ya1, braun)
    svg.text(LL, 99, "Antenne", 2.8, fett=True)
    svg.text(LL, 102.6, "mindestens 30 cm", 2.3, farbe=GRAU)
    svg.text(LL, 105.6, "weg von Steckbrett", 2.3, farbe=GRAU)
    svg.text(LL, 108.6, "und Akkuplatte", 2.3, farbe=GRAU)
    for x in (xc1, xt):
        kondensator_v(x, ya1, yk1, braun, schwarz)
    svg.pfad(f"M{xt - 3.4},{(ya1 + yk1) / 2 + 3.2} l6.8,-6.4 m-2.2,0.3 l2.2,-0.3 l-0.3,2.2", TEXT, 0.4)
    for x, zeilen in ((xc1, ("C1 2,2 nF", "630 V")), (xt, ("Trimmer", "bis 120 pF"))):
        svg.text(x + 4.2, ya1 + 3.6, zeilen[0], 2.5, fett=True)
        svg.text(x + 4.2, ya1 + 11.6, zeilen[1], 2.2, farbe=GRAU)
    svg.pfad(f"M{xc1},{yk1} H{xr} V{yl}", schwarz, 0.5)
    knoten(xt, yk1, schwarz)
    knoten(xr, yl, schwarz)
    svg.text(LR + 3, 83.4, "C1 und Trimmer direkt", 2.2, farbe=GRAU)
    svg.text(LR + 3, 86.4, "am Modul, Pin 2 nach 8", 2.2, farbe=GRAU)
    svg.text(LR + 3, 90.4, "Vorsicht, ca. 100 V", 2.4, fett=True, farbe=rot)
    # ---- Akkuplatte ganz rechts: der einzige Akku
    AL, AR, AO, AU = 378, 410, 42, 113
    WO, WU = 130, 178                            # 5-V-Linearregler darunter
    yin, ya, ygw = 146, 153.5, 164.5             # IN, OUT, GND
    yusb = 110                                   # USB-A zum Modem
    yu = 185                                     # 5 V zum ESP32, unter dem Modem
    svg.rect(AL, AO, AR - AL, AU - AO, fill="#fffdf3", stroke="#616161", sw=0.5, rx=2)
    svg.text((AL + AR) / 2, 48.5, "NP-F-Akku", 3.2, "middle", fett=True)
    svg.text((AL + AR) / 2, 52.6, "mit Akkuplatte", 2.6, "middle", farbe=GRAU)
    # 8 V über Schalter und Sicherung zum Chipleser
    svg.linie(LR + 1.5, yv, 356.8, yv, PLUS, 0.5)
    widerstand_h(350, yv, "10 Ω")
    xe = 341.5
    kondensator_v(xe, yv, yl, PLUS, schwarz)
    svg.text(xe - 2.6, (yv + yl) / 2 - 2, "+", 2.8, "middle", fett=True)
    svg.text(xe + 3.6, (yv + yl) / 2 - 1.6, "1000 µF", 2.6, fett=True)
    svg.text(xe + 3.6, (yv + yl) / 2 + 2, "ab 16 V", 2.2, farbe=GRAU)
    knoten(xe, yv, PLUS)
    knoten(xe, yl, schwarz)
    svg.linie(357.2, yv - 0.4, 362.6, yv - 3.2, TEXT, 0.5)
    for x in (356.8, 363):
        svg.kreis(x, yv, 0.7, "#ffffff", TEXT, 0.35)
    svg.text(359.4, yv - 5, "Schalter", 2.2, "middle")
    svg.linie(363.7, yv, 365.5, yv, PLUS, 0.5)
    svg.rect(365.5, yv - 1.6, 8, 3.2, fill="#ffffff", stroke=TEXT, sw=0.4)
    svg.linie(365.5, yv, 373.5, yv, TEXT, 0.3)
    svg.text(370.3, yv - 5, "Sicherung", 2.2, "middle")
    svg.text(369.5, yv + 4.6, "0,5 A", 2.4, "middle")
    svg.linie(373.5, yv, AL - 1.5, yv, PLUS, 0.5)
    pin(AL, yv, PLUS)
    svg.text(AL + 3, yv + 1, "8 V +", 2.8, fett=True, farbe=PLUS)
    svg.text(AL + 3, yv + 5, "Buchse DC 5521", 2.3, farbe=GRAU)
    svg.text(AL + 3, yv + 8.2, "Stecker 5,5 × 2,1 mm", 2.3, farbe=GRAU)
    pin(AL, yl, schwarz)
    svg.text(AL + 3, yl + 1, "8 V −", 2.8, fett=True, farbe=schwarz)
    # Masse: Minus der Platte, GND des Lesers und des Reglers zur GND-Schiene, über USB und 5 V hinweg
    xg = 370
    svg.linie(LR + 1.5, yl, AL - 1.5, yl, schwarz, 0.5)
    svg.pfad(f"M{xg},{yl} V{yusb - 1.6} a1.6,1.6 0 0 1 0,3.2 V{ya - 1.6} a1.6,1.6 0 0 1 0,3.2 V{YG}", schwarz, 0.5)
    knoten(xg, yl, schwarz)
    knoten(xg, YG, schwarz)
    # 12 V und USB-C bleiben frei, USB-A versorgt das Modem
    svg.rect(AL + 2, 84, AR - AL - 4, 15.5, fill="#ffffff", stroke=rot, sw=0.4, rx=1.2, gestrichelt=True)
    svg.text((AL + AR) / 2, 88.8, "12 V: frei lassen", 2.8, "middle", fett=True, farbe=rot)
    svg.text((AL + AR) / 2, 93, "Buchse DC 5525", 2.3, "middle")
    svg.text((AL + AR) / 2, 96.2, "5,5 × 2,5 mm, abkleben", 2.2, "middle")
    pin(AL, yusb, orange)
    svg.text(AL + 3, yusb + 1, "USB-A", 2.8, fett=True, farbe=orange)
    svg.text(AL + 13.5, yusb + 1, "5 V, 2,6 A", 2.3, farbe=GRAU)
    svg.text((AL + AR) / 2, 104.4, "USB-C: nur zum Laden", 2.3, "middle", farbe=GRAU)
    # 8 V über eine eigene Sicherung zum Linearregler, Abzweig vor der Sicherung des Lesers
    xw = 375
    svg.pfad(f"M{xw},{yv} V{yl - 1.6} a1.6,1.6 0 0 0 0,3.2 V{yusb - 1.6} a1.6,1.6 0 0 0 0,3.2 V{yin} H{AL - 1.5}",
             PLUS, 0.5)
    knoten(xw, yv, PLUS)
    svg.rect(xw - 1.6, 117.5, 3.2, 8, fill="#ffffff", stroke=TEXT, sw=0.4)
    svg.linie(xw, 117.5, xw, 125.5, TEXT, 0.3)
    svg.text(xg - 2, 120.6, "Sicherung", 2.2, "end")
    svg.text(xg - 2, 124.2, "1 A", 2.4, "end")
    # Eingangskondensator liegend zwischen 8 V und Masse
    yci = 137
    svg.linie(xg, yci, 371.9, yci, schwarz, 0.5)
    svg.linie(373.1, yci, xw, yci, PLUS, 0.5)
    for x in (371.9, 373.1):
        svg.linie(x, yci - 2.4, x, yci + 2.4, TEXT, 0.6)
    knoten(xg, yci, schwarz)
    knoten(xw, yci, PLUS)
    svg.text(xg - 2, yci + 0.2, "0,47 µF", 2.5, "end", fett=True)
    svg.text(xg - 2, yci + 3.4, "am Regler", 2.0, "end", farbe=GRAU)
    svg.rect(AL, WO, AR - AL, WU - WO, fill="#fffdf3", stroke="#616161", sw=0.5, rx=2)
    svg.text((AL + AR) / 2, 136, "Linearregler 5 V", 3.2, "middle", fett=True)
    svg.text((AL + AR) / 2, 140, "LM2940CT-5.0", 2.6, "middle", farbe=GRAU)
    for y, name, farbe in ((yin, "1 IN", PLUS), (ya, "3 OUT 5 V", V5), (ygw, "2 GND", schwarz)):
        pin(AL, y, farbe)
        svg.text(AL + 3, y + 1, name, 2.8, fett=True, farbe=farbe)
    svg.text(AL + 3, 170.6, "Fahne = GND, mit", 2.3, farbe=GRAU)
    svg.text(AL + 3, 173.8, "kleinem Kühlkörper", 2.3, farbe=GRAU)
    # 5 V über die Diode zum ESP32, Elko nah am Regler
    ML, MR, MO, MU = 306, 350, 113, 178
    xc5, xe5, xb = 362, 354.5, 284
    kondensator_v(xc5, ya, ygw, V5, schwarz)
    svg.text(xc5 - 2.6, (ya + ygw) / 2 - 2, "+", 2.8, "middle", fett=True)
    svg.linie(xc5, ygw, AL - 1.5, ygw, schwarz, 0.5)
    knoten(xc5, ya, V5)
    knoten(xg, ygw, schwarz)
    svg.text(xc5, ygw + 4.2, "100 µF", 2.5, "middle", fett=True)
    svg.text(xc5, ygw + 7.6, "ab 16 V, Elko", 2.0, "middle", farbe=GRAU)
    svg.text(xc5, ygw + 10.6, "am Regler", 2.0, "middle", farbe=GRAU)
    svg.pfad(f"M{AL - 1.5},{ya} H{xe5} V{yu} H{xb} V{y5} H{ER + 1.5}", V5, 0.8)
    # USB-Kabel von der Akkuplatte zum Modem (GND läuft im Kabel mit)
    yum = 129.5
    svg.pfad(f"M{AL - 1.5},{yusb} H{xe5} V{yum} H{MR + 1.5}", orange, 0.8)
    svg.text(xe5 + 1.5, yusb + 3.2, "USB-Kabel", 2.2, farbe=orange)
    xd = 258                                     # Kathode zum ESP32
    svg.pfad(f"M{xd + 6},{y5 - 3} v6 l-6,-3 z", TEXT, 0.45)
    svg.pfad(f"M{xd},{y5 - 3} v6", TEXT, 0.8)
    svg.text(xd + 3, y5 - 4.6, "1N5822", 2.8, "middle", fett=True)
    svg.text(xd + 3, y5 + 6.4, "Ring (Kathode) zum ESP32", 2.4, "middle")

    # ---- Modem rechts unten
    svg.rect(ML, MO, MR - ML, MU - MO, fill="#f7f7f2", stroke="#616161", sw=0.5, rx=2)
    svg.text(MR - 3, MO + 5.2, "Modem A7670E", 3.2, "end", fett=True)
    svg.text(MR - 3, MO + 8.8, "Cat-1/GNSS HAT", 2.6, "end", farbe=GRAU)
    svg.text(MR - 3, MU - 8.2, "LTE-Antenne vor dem Einschalten", 2.3, "end", farbe=GRAU)
    svg.text(MR - 3, MU - 5.0, "P2 5V und P2 VBAT frei", 2.3, "end", farbe=GRAU)
    beschr = {"P2 RX": "Modem empfängt", "P2 TX": "Modem sendet", "P2 PWR": "High = Taste gedrückt",
              "TP1 RI": "Litze anlöten", "TP2 DTR": "Litze anlöten"}
    for i, (hat, g, _, _) in enumerate(MODEM):
        y = 125.5 + i * 8
        name = hat.split(" (")[0]
        pin(ER, y, orange)
        svg.text(ER - 3, y + 1, f"GPIO {g}", 2.8, "end", fett=True, farbe=orange)
        svg.text(ER - 17, y + 1, ort(g), 2.3, "end", farbe=GRAU)
        svg.linie(ER + 1.5, y, ML - 1.5, y, orange, 0.5)
        widerstand_h(272, y, "1 kΩ")
        pin(ML, y, orange)
        svg.text(ML + 3, y + 1, name, 2.8, fett=True, farbe=orange)
        svg.text(ML + 17, y + 1, beschr[name], 2.3, farbe=GRAU)
    yg = 125.5 + len(MODEM) * 8
    pin(ML, yg, schwarz)
    svg.text(ML + 3, yg + 1, "P2 GND", 2.8, fett=True, farbe=schwarz)
    svg.pfad(f"M{ML - 1.5},{yg} H294 V{yu - 1.6} a1.6,1.6 0 0 1 0,3.2 V{YG}", schwarz, 0.5)
    knoten(294, YG, schwarz)
    pin(MR, yum, orange)
    svg.text(MR - 3, yum + 1, "USB-C", 2.8, "end", fett=True, farbe=orange)

    # ---- unten: Hinweise, Module, Reihenfolge
    def liste(x, y, titel, punkte, breite, nummern=False):
        svg.text(x, y, titel, 3.8, fett=True)
        y += 6.0
        for i, s in enumerate(punkte, 1):
            for k, z in enumerate(textwrap.wrap(s, breite)):
                if k == 0:
                    svg.text(x, y, f"{i}." if nummern else "•", 2.9)
                svg.text(x + 4.5, y, z, 2.9)
                y += 4.0
            y += 1.3
        return y

    svg.linie(12, 202, 408, 202, "#bdbdbd", 0.25)
    liste(14, 209, "ESP32 über Linearregler, in dieser Reihenfolge", [
        "Kein Schaltregler (Step-down, Buck): Damit war die Reichweite des Lesers viel kleiner. Ein Linearregler "
        "schaltet nicht und stört deshalb nicht.",
        "Erst prüfen: Ist der ESP32 ausgegangen, müssen am 8-V-Ausgang noch gut 8 V anliegen. Sonst schaltet die "
        "ganze Platte ab und der Umbau hilft nicht.",
        "Stecker mit 2,1 mm Innenloch (einer mit 2,5 mm passt auch auf die 12-V-Buchse). Messen: höchstens 8,4 V, "
        "Plus innen. Die Buchse liefert bis 5 A, deshalb je Zweig eine Sicherung.",
        "Regler mit beiden Kondensatoren allein anschließen, an OUT messen: 4,8 bis 5,2 V. Erst dann weiter.",
        "ESP32: USB-Kabel zur Platte abziehen, 5 V über die Diode an 5V0. Nie 8 V an 5V0. Der Mac darf dazu ans "
        "USB-C: Die Diode verhindert, dass er in Regler und Leser speist.",
        "Modem: bleibt an USB-A (Spitzen bis ca. 2 A, zu viel für den Regler). Bleibt USB-A an, wenn das Modem "
        "aus ist? Beim Reichweitentest auch einmal abziehen.",
        "Ausschalten: erst das Modem, dann den 8-V-Stecker ziehen. Nicht laden, solange der Leser läuft.",
    ], 82, True)
    svg.text(146, 209, "Anschlüsse der Lesemodule", 3.8, fett=True)
    zeilen = [["Masse", "GND", "Pin 8", "J1 Stift 1"],
              ["Strom", "VCC", "Pin 9", "J1 Stift 2"],
              ["Daten", "TXD", "Pin 5", "J1 Stift 4"],
              ["Antenne", "ANT", "Pin 1 und 2", "J3 Stift 7, 8"]]
    unten = tabelle(svg, 146, 212, [("", 17), ("Signal", 15), ("FK-134H", 33), ("ZC-134 (Ersatz)", 33)], zeilen,
                    ["gnd", "3v3", "leser", "leser"], 6.0, 3.0)
    y = unten + 5.5
    for z in textwrap.wrap("FK-134H: Pin 1 ist am Pfeil „→ 1“. Die Nummern der beiden Module nicht verwechseln, 8 V auf Pin 2 "
                           "können das FK-134H zerstören. Pin 8 und 9 liegen nebeneinander, vor dem Einschalten auf eine "
                           "Lötbrücke prüfen. Trimmer: Stellschraube (Rotor) an Pin 8. Das ZC-134 hat seinen Schwingkreis auf der Platine und braucht C1, Trimmer, "
                           "10 Ω und Elko nicht. Welches Ende von J1 dort Stift 1 ist, steht nicht darauf "
                           "(firmware/tischtest/README.md). Nur eines der beiden Module anschließen.", 68):
        svg.text(146, y, z, 2.9)
        y += 4.0
    y = liste(256, 209, "Chipleser anschließen, in dieser Reihenfolge", [
        f"Alles stromlos, Schalter aus. Diode, 10 kΩ, GND und 8 V verdrahten, GPIO {gpio} noch offen lassen.",
        "ESP32 an den Mac (Konsole), dann das Modul einschalten. Am Knoten zwischen Diode und 10 kΩ gegen GND messen: ca. 3,3 V. "
        "Über 3,6 V nicht anschließen, dann fehlt die Diode oder sie ist verpolt.",
        f"Erst jetzt den Knoten an GPIO {gpio} ({ort(gpio)}).",
        "Konsole: „chip roh an“, Testchip an die Antenne halten. Es müssen 30 Bytes je Lesung kommen.",
        "Trimmer mit Kunststoffschraubendreher am endgültigen Platz auf größten Strom an Pin 9 drehen.",
        "Antenne nicht auf Metall und weg von Kamera, Mac und Akkuplatte. Ihr Feld kann das Kamerabild stören: "
        "mit dem Leser an und aus vergleichen.",
    ], 100, True)
    liste(256, y + 4.5, "Kamera und Modem", [
        "Die 4,7 kΩ zweigen zur 3V3-Schiene ab, sie liegen nicht in der Leitung. GND-Kabel der Kamera fest stecken: "
        "Saß es lose, kam nur Rauschen.",
        "Modem: SIM nur stromlos einstecken, vor dem Abziehen ausschalten mit AT+CPOF (modemtest: !aus).",
        "PWR nie ohne die 1 kΩ anschließen. TP1 und TP2 sind Lötpunkte auf dem HAT, Lage in docs/15.",
        "Die Web-App läuft über WLAN und braucht das Modem nicht. Es darf angeschlossen bleiben.",
    ], 100)
    svg.text(12, 291, "Pins aus der Firmware: kameratest/src/pins.h, modemtest/src/pins.h, verbindungstest/src/pins_leser.h. "
                      "Chipleser wie in der Napfstation (Variante A), Stiftbelegung der Module laut Händler, Ausgänge der Akkuplatte laut Aufdruck, Regler laut Datenblatt von TI. "
                      "Erzeugt mit hardware/pinbelegung_vortest.py.", 2.3, farbe=GRAU)
    return svg


def main():
    pins = kamerapins()
    b = belegung(pins)
    svg = Svg()
    svg.text(10, 12, "Vortest am Steckbrett: Pinbelegung", 6, fett=True)
    svg.text(287, 12, f"Stand {STAND}", 2.4, "end", farbe=GRAU)
    svg.text(10, 18, "Waveshare ESP32-S3-DEV-KIT-N8R8 von oben (Antenne oben, USB-C unten) · Kamera OV7670 "
                     "ohne FIFO · Modem A7670E Cat-1/GNSS HAT · Chipleser FK-134H", 2.8, farbe=GRAU)
    board(svg, b)
    unten = kamera(svg, pins)
    unten = modem(svg, unten + 6.5)
    hinweise(svg, unten + 5.5)
    svg.text(10, 204, "Quellen: Kamerapins aus firmware/kameratest/src/pins.h (PINS_VORTEST), Stiftleisten aus dem "
                      "Schaltplan von Waveshare (P1 links, P2 rechts, Nr. 1 an der Antenne), Modem aus docs/15. "
                      "Erzeugt mit hardware/pinbelegung_vortest.py.", 1.9, farbe=GRAU)
    AUSGABE.write_text(svg.fertig(), encoding="utf-8")
    AUSGABE_PLAN.write_text(schaltplan(pins).fertig(), encoding="utf-8")
    print(f"{AUSGABE_PLAN.name} geschrieben, Leser an GPIO {leserpin()}")
    print(f"{AUSGABE.name} geschrieben: {len(b)} Pins beschriftet, Kamera aus {PINS_H.relative_to(HIER.parent)}")


if __name__ == "__main__":
    main()
