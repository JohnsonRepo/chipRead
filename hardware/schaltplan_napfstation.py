"""Schaltplan der Napfstation und der Teststation am Napf (SVG).

Gleiche Elektronik in beiden Teststationen (docs/11, docs/12): Lesemodul ZC-134 am
eigenen 9-V-Akku, ESP32 (ideaspark mit OLED) am NP-F750, Entfernungssensor VL53L0X
(HW-843) am I²C-Bus des OLED. Pins wie firmware/teststation/src/config.h, Tabellen in
firmware/teststation/README.md. Die Zeichenbausteine kommen aus schaltplan.py.

Aufruf:  python3 schaltplan_napfstation.py   -> schaltplan_napfstation.svg
"""
from pathlib import Path

import schaltplan as sp
from schaltplan import (cap, dot, flag, gnd, kasten, line, notiz, poly, pwr, rahmen, rect, res,
                        schalter, spule, taster, text, batterie, diode, foto, nmos)

W, H = 1560, 1090
STAND = "25.11.2026"


def diode_waag(x, y, name="", wert="", kathode="links"):
    """Waagerechte Diode, Mitte (x, y), Anschlüsse bei x - 20 und x + 20."""
    line((x - 20, y), (x - 7, y))
    line((x + 7, y), (x + 20, y))
    if kathode == "links":
        poly([(x + 7, y - 8), (x + 7, y + 8), (x - 7, y)], fill="§PAPER§", stroke="§INK§")
        line((x - 7, y - 8), (x - 7, y + 8))
    else:
        poly([(x - 7, y - 8), (x - 7, y + 8), (x + 7, y)], fill="§PAPER§", stroke="§INK§")
        line((x + 7, y - 8), (x + 7, y + 8))
    sp.beschriftung(x, y, name, wert, "above", 14)


def pin(x, y, name, seite):
    """Pinname innen am Kasten. seite: Kante, an der der Pin sitzt."""
    if seite == "links":
        text(x + 6, y + 4, name, 11.5)
    elif seite == "rechts":
        text(x - 6, y + 4, name, 11.5, "end")
    else:
        text(x, y - 6 if seite == "unten" else y + 15, name, 11.5, "middle")


def modul_seite():
    rahmen(20, 60, 720, 570, "Lesemodul und Pegelanpassung (Variante A, gemeinsame Masse)")
    # 9-V-Akku und Schalter
    batterie(110, 250)
    text(128, 248, "B1 9-V-Akku", 11.5, "start", 700)
    text(128, 262, "Li-Ion, nur fürs", 11, "start", 400, "§MUTED§")
    text(128, 276, "Modul", 11, "start", 400, "§MUTED§")
    line((110, 230), (110, 160), (170, 160))
    schalter(190, 160, "S1", "Ein/Aus")
    line((210, 160), (260, 160), (260, 210), (300, 210))
    line((110, 270), (110, 340), (300, 340))
    dot(180, 340)
    # Lesemodul
    kasten(300, 130, 200, 270, "U1 ZC-134", ["Lesemodul 134,2 kHz (WL-134)", "5–9 V, ca. 120–150 mA", "UART 9600 Baud"])
    pin(300, 210, "+5-9V", "links")
    pin(300, 340, "GND", "links")
    pin(500, 210, "TXD", "rechts")
    pin(500, 290, "RXD", "rechts")
    pin(360, 400, "ANT1", "unten")
    pin(440, 400, "ANT2", "unten")
    line((500, 290), (520, 290))
    text(526, 294, "frei (Option unten rechts)", 11, "start", 400, "§MUTED§")
    # Antenne
    line((360, 400), (360, 460), (380, 460))
    spule(400, 460, "", "", senkrecht=False)
    line((420, 460), (440, 460), (440, 400))
    text(400, 490, "L1 Antenne 97 × 97 mm", 11.5, "middle", 700)
    text(400, 504, "Zuleitung 100 mm, Polung egal", 11, "middle", 400, "§MUTED§")
    # Pegelanpassung TXD -> GPIO 26
    line((500, 210), (560, 210))
    diode_waag(580, 210, "D1 BAT85", "Kathode an TXD")
    line((600, 210), (630, 210))
    dot(630, 210)
    line((630, 210), (630, 190))
    res(630, 170, "R1", "10 kΩ")
    line((630, 150), (630, 132))
    pwr(630, 132, "3V3")
    line((630, 210), (860, 210))
    # gemeinsame Masse zum ESP32
    line((180, 340), (180, 535), (840, 535), (840, 430), (860, 430))
    text(520, 528, "gemeinsame Masse: GND des Moduls an GND des ESP32", 11, "middle", 400, "§MUTED§")
    notiz(40, 552, "D1 macht aus dem TXD-Pegel des Moduls 3,3 V bzw. ca. 0,3 V am ESP32, egal wie hoch TXD ist.")


ESP_LINKS = [(210, "IO26", "Lesemodul TXD"), (250, "IO25", "nur Selbsttest"), (300, "IO27", "Taster S2"),
             (430, "GND", "")]
ESP_RECHTS = [(210, "3V3", ""), (250, "GND", ""), (290, "IO21", "SDA"), (330, "IO22", "SCL")]


def steuerung():
    rahmen(740, 60, 1540, 570, "ESP32, Entfernungssensor, Versorgung")
    kasten(860, 130, 240, 340, "U2 ESP32 (ideaspark)", ["0,96″-OLED an Bord (SSD1306, 0x3C)", "I²C an IO21/IO22"])
    for y, name, funktion in ESP_LINKS:
        text(866, y + 4, name, 11.5, "start", 700)
        if funktion:
            text(904, y + 4, funktion, 11.5)
    for y, name, funktion in ESP_RECHTS:
        text(1094, y + 4, name, 11.5, "end", 700)
        if funktion:
            text(1094 - sp.tw(name) - 6, y + 4, funktion, 11.5, "end")
    pin(980, 470, "USB", "unten")
    # Selbsttest-Brücke IO25 -> IO26 (nur zum Testen, Modul-TXD dann abziehen)
    line((860, 250), (815, 250), (815, 210), dash="5 4")
    dot(815, 210)
    text(822, 270, "Brücke nur", 10.5, "middle", 400, "§MUTED§")
    text(822, 283, "zum Selbsttest", 10.5, "middle", 400, "§MUTED§")
    # Taster S2 an IO27 nach GND (interner Pull-up)
    line((860, 300), (790, 300), (790, 310))
    taster(790, 330, "S2", "Taster", seite="left")
    line((790, 350), (790, 362))
    gnd(790, 362)
    for i, z in enumerate(("kurz: Anzeige", "beim Start halten:", "Selbsttest")):
        text(752, 392 + i * 13, z, 10.5, "start", 400, "§MUTED§")
    # VL53L0X
    kasten(1250, 150, 200, 260, "U3 VL53L0X", ["Platine HW-843 (VL53L0XV2)", "I²C-Adresse 0x29"])
    for y, name in ((210, "UCC"), (250, "GND"), (290, "SDA"), (330, "SCL"), (365, "GPIO1"), (390, "XSHUT")):
        pin(1250, y, name, "links")
    for y in (210, 250, 290, 330):
        line((1100, y), (1250, y))
    text(1290, 214, "(Aufdruck, = VCC)", 10.5, "start", 400, "§MUTED§")
    text(1312, 369, "frei", 11, "start", 400, "§MUTED§")
    text(1312, 394, "frei", 11, "start", 400, "§MUTED§")
    text(1175, 284, "parallel zum OLED", 10.5, "middle", 400, "§MUTED§")
    # NP-F750 an USB
    line((980, 470), (980, 500))
    kasten(880, 500, 200, 52, "B2 NP-F750", ["Akkuplatte mit USB-Ausgang 5 V"], titel_y=20)
    text(990, 488, "USB-Kabel", 10.5, "start", 400, "§MUTED§")
    notiz(1120, 480, "Zwei getrennte Akkus: B1 nur fürs Modul (ohne Regler),",
          "B2 nur für den ESP32. Leitungen kurz (unter ca. 30 cm),",
          "nicht an der Antenne entlang. Reichweite einmal mit und",
          "ohne ESP32 und VL53L0X vergleichen (docs/06).")


def variante_b():
    rahmen(20, 600, 760, 1075, "Variante B: ohne gemeinsame Masse (Optokoppler)")
    dy = 40
    flag(130, 700 + dy, "ZC-134 TXD", "left", "versorgung")
    line((130, 700 + dy), (150, 700 + dy))
    res(170, 700 + dy, "R2", "1 kΩ", senkrecht=False, seite="above")
    line((190, 700 + dy), (230, 700 + dy), (230, 740 + dy))
    diode(230, 760 + dy, "", "", richtung="down", led=True)
    line((230, 780 + dy), (230, 830 + dy))
    gnd(230, 830 + dy)
    text(230, 862 + dy, "Masse des Moduls", 11, "middle", 400, "§MUTED§")
    foto(340, 760 + dy)
    line((346, 736 + dy), (346, 700 + dy))
    dot(346, 700 + dy)
    line((346, 700 + dy), (346, 680 + dy))
    res(346, 660 + dy, "R3", "4,7 kΩ")
    line((346, 640 + dy), (346, 622 + dy))
    pwr(346, 622 + dy, "3V3")
    line((346, 700 + dy), (430, 700 + dy))
    flag(430, 700 + dy, "GPIO 26", "right")
    line((346, 784 + dy), (346, 830 + dy))
    gnd(346, 830 + dy)
    text(346, 862 + dy, "Masse des ESP32", 11, "middle", 400, "§MUTED§")
    rect(196, 722 + dy, 182, 82, fill="none", stroke="§MUTED§", sw=1.2, dash="5 4")
    text(287, 818 + dy, "U4 PC817", 11.5, "middle", 700)
    for x, y, n in ((218, 740, "1"), (218, 792, "2"), (356, 734, "4"), (356, 796, "3")):
        text(x, y + dy, n, 10.5, "middle", 700, "§MUTED§")
    notiz(40, 940, "Massen NICHT verbinden, D1 und R1 entfallen. Der Optokoppler kehrt das Signal um:",
          "in config.h MODUL_RX_INVERTIERT = true.",
          "Nur nötig, wenn die Reichweite sinkt, sobald der ESP32 angeschlossen ist.",
          "Prüfsummenfehler: R3 auf 2,2 kΩ. Fällt TXD mit R2 unter ca. 3 V: R2 auf 2,2 kΩ.")


def option_rxd():
    rahmen(780, 600, 1540, 1075, "Option: wiederholte Ausgabe über RXD (Variante A)")
    flag(1006, 680, "ZC-134 RXD", "up", "versorgung")
    line((1006, 680), (1006, 736))
    nmos(1000, 760, "Q1", "2N7000", seite="right")
    line((976, 760), (940, 760))
    dot(940, 760)
    line((940, 760), (920, 760))
    res(900, 760, "R4", "220 Ω", senkrecht=False, seite="above")
    line((880, 760), (860, 760))
    flag(860, 760, "GPIO 33", "left")
    line((940, 760), (940, 780))
    res(940, 800, "R5", "100 kΩ", seite="left")
    line((940, 820), (940, 840))
    gnd(940, 840)
    line((1006, 784), (1006, 840))
    gnd(1006, 840)
    notiz(800, 900, "Erst den Ruhepegel an RXD messen, dann anschließen.",
          "In config.h RXD_PIN = 33: Die Firmware zieht RXD ca. dreimal pro Sekunde",
          "für 50 ms auf Low, dann meldet das Modul die Nummer wiederholt.",
          "Bei Variante B statt Q1 einen zweiten PC817.")


def zeichnen():
    sp.E.clear()
    f = sp.FARBEN["datei"]
    sp.add(f'<defs><pattern id="raster" width="20" height="20" patternUnits="userSpaceOnUse">'
           f'<path d="M20 0H0V20" style="fill:none;stroke:§GRID§;stroke-width:1"/></pattern></defs>')
    sp.add(f'<rect width="{W}" height="{H}" style="fill:§PAPER§"/>')
    sp.add(f'<rect width="{W}" height="{H}" style="fill:url(#raster)"/>')
    text(20, 34, "ChipRead · Napfstation und Teststation am Napf · Schaltplan", 20, weight=700)
    text(W - 20, 34, f"Stand {STAND} · Pins wie firmware/teststation/src/config.h · "
                     "Tabellen in firmware/teststation/README.md", 12, "end", 400, "§MUTED§")
    modul_seite()
    steuerung()
    variante_b()
    option_rxd()
    body = "\n".join(sp.E)
    for k, v in f.items():
        body = body.replace(f"§{k}§", v)
    return body


def svg():
    kopf = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
            f'font-family="{sp.FONT}" role="img" '
            f'aria-label="Schaltplan der Napfstation: Lesemodul ZC-134 am 9-V-Akku, Pegelanpassung mit BAT85, '
            f'ESP32 am NP-F750, Entfernungssensor VL53L0X, Taster, Variante B mit PC817, Option RXD">')
    return kopf + "\n" + zeichnen() + "\n</svg>\n"


if __name__ == "__main__":
    ziel = Path(__file__).with_name("schaltplan_napfstation.svg")
    ziel.write_text(svg(), encoding="utf-8")
    print(f"geschrieben: {ziel}")
