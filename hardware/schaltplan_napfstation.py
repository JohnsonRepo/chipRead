"""Schaltplan der Napfstation und der Teststation am Napf (SVG).

Gleiche Elektronik in beiden Teststationen (docs/11, docs/12). Ein Akku für alles
(25.11.2026): NP-F750 mit Akkuplatte, deren 8-V-Ausgang über Sicherung und Hauptschalter S1
direkt ans Lesemodul ZC-134 geht (ohne Wandler). Seit 26.11.2026 schaltet S1 die ganze
Station: Hinter S1 versorgt ein Linearregler 5 V (U5) über D2 auch den ESP32 (ideaspark mit
OLED), der USB-Ausgang des Akkus bleibt frei. Entfernungssensor VL53L0X (HW-843) am I²C-Bus des OLED. Pins wie firmware/teststation/src/config.h, Tabellen in
firmware/teststation/README.md. Taster S2 optional (25.11.2026): Den Selbsttest startet auch die
App oder die Konsole, die Brücke GPIO 25 -> R6 -> GPIO 26 darf in Variante A fest bleiben.
Die Zeichenbausteine kommen aus schaltplan.py.

Aufruf:  python3 schaltplan_napfstation.py   -> schaltplan_napfstation.svg
"""
from pathlib import Path

import schaltplan as sp
from schaltplan import (dot, flag, gnd, kasten, line, notiz, poly, pwr, rahmen, rect, res,
                        schalter, sicherung, spule, taster, text, diode, foto, nmos)

W, H = 1560, 1120
STAND = "26.11.2026"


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
    rahmen(20, 60, 720, 600, "Versorgung, Lesemodul und Pegelanpassung (Variante A)")
    # Ein Akku für alles: NP-F750 mit Akkuplatte
    kasten(40, 130, 140, 290, "B1 NP-F750", ["mit Akkuplatte", "2 Li-Ion, 6,0–8,4 V"])
    pin(180, 210, "8 V +", "rechts")
    pin(180, 340, "8 V −", "rechts")
    pin(75, 420, "12 V", "unten")
    pin(150, 420, "USB", "unten")
    # Hauptschalter S1 (26.11.2026): schaltet Lesemodul und ESP32
    line((180, 210), (195, 210))
    sicherung(215, 210, "F1", "0,5 A")
    line((235, 210), (255, 210))
    schalter(275, 210, "S1", "Hauptschalter")
    line((295, 210), (340, 210))
    dot(318, 210)
    line((180, 340), (200, 340), (200, 352))
    gnd(200, 352)
    # 12 V und USB bleiben frei
    line((75, 420), (75, 434))
    line((70, 434), (80, 444), w=2)
    line((70, 444), (80, 434), w=2)
    text(40, 462, "12 V nicht anschließen", 10.5, "start", 700)
    text(40, 476, "(Modul höchstens 9 V)", 10.5, "start", 400, "§MUTED§")
    line((150, 420), (150, 432))
    text(156, 436, "frei", 10.5, "start", 400, "§MUTED§")
    # Lesemodul
    kasten(340, 130, 200, 270, "U1 ZC-134", ["Lesemodul 134,2 kHz (WL-134)", "5–9 V, ca. 120–150 mA", "UART 9600 Baud"])
    pin(340, 210, "+5-9V", "links")
    pin(540, 210, "TXD", "rechts")
    pin(540, 290, "RXD", "rechts")
    pin(400, 400, "ANT1", "unten")
    pin(480, 400, "ANT2", "unten")
    pin(520, 400, "GND", "unten")
    line((520, 400), (520, 414))
    gnd(520, 414)
    line((540, 290), (560, 290))
    text(566, 294, "frei (Option", 11, "start", 400, "§MUTED§")
    text(566, 308, "unten rechts)", 11, "start", 400, "§MUTED§")
    # Antenne
    line((400, 400), (400, 460), (420, 460))
    spule(440, 460, "", "", senkrecht=False)
    line((460, 460), (480, 460), (480, 400))
    text(440, 490, "L1 Antenne 97 × 97 mm", 11.5, "middle", 700)
    text(440, 504, "Zuleitung 100 mm, Polung egal", 11, "middle", 400, "§MUTED§")
    # Pegelanpassung TXD -> GPIO 26
    line((540, 210), (600, 210))
    diode_waag(620, 210, "D1 BAT85", "Kathode an TXD")
    line((640, 210), (670, 210))
    dot(670, 210)
    line((670, 210), (670, 190))
    res(670, 170, "R1", "10 kΩ")
    line((670, 150), (670, 132))
    pwr(670, 132, "3V3")
    line((670, 210), (860, 210))
    for i, z in enumerate(("Erst messen: Liegt am", "8-V-Ausgang die Akku-", "spannung direkt an?",
                           "(voll ca. 8,2–8,4 V,", "sinkt mit der Ladung)", "Kein Step-up-Wandler.")):
        text(566, 344 + i * 14, z, 10.5, "start", 700 if i == 0 else 400, "§MUTED§")
    # 5 V für den ESP32 hinter S1: Linearregler U5, D2 gegen Rückspeisung vom USB
    line((318, 210), (318, 470))
    kasten(220, 470, 130, 90, "U5 Regler 5 V", ["LDO, z. B. LM2940-5", "C1 0,47 µF / C2 22 µF"], titel_y=36)
    pin(318, 470, "IN", "oben")
    pin(255, 560, "GND", "unten")
    pin(318, 560, "OUT", "unten")
    line((255, 560), (255, 572))
    gnd(255, 572)
    line((318, 560), (318, 580), (580, 580))
    diode_waag(600, 580, "D2 1N5819", "Kathode zum ESP32", kathode="rechts")
    line((620, 580), (920, 580), (920, 470))
    for i, (z, fett) in enumerate((("S1 schaltet alles:", True), ("Lesemodul und ESP32", False),
                                   ("(über U5 und D2).", False), ("", False), ("Alle Masse-Symbole", False),
                                   ("= 8 V − der Akkuplatte,", False), ("kurz verbinden.", False))):
        if z:
            text(40, 502 + i * 13, z, 10.5, "start", 700 if fett else 400, "§MUTED§")


ESP_LINKS = [(210, "IO26", "Lesemodul TXD"), (250, "IO25", "nur Selbsttest"), (300, "IO27", "Taster S2, optional"),
             (430, "GND", "")]
ESP_RECHTS = [(210, "3V3", ""), (250, "GND", ""), (290, "IO21", "SDA"), (330, "IO22", "SCL")]


def steuerung():
    rahmen(740, 60, 1540, 600, "ESP32, Entfernungssensor")
    kasten(860, 130, 240, 340, "U2 ESP32 (ideaspark)", ["0,96″-OLED an Bord (SSD1306, 0x3C)", "I²C an IO21/IO22"])
    for y, name, funktion in ESP_LINKS:
        text(866, y + 4, name, 11.5, "start", 700)
        if funktion:
            text(904, y + 4, funktion, 11.5)
    for y, name, funktion in ESP_RECHTS:
        text(1094, y + 4, name, 11.5, "end", 700)
        if funktion:
            text(1094 - sp.tw(name) - 6, y + 4, funktion, 11.5, "end")
    pin(920, 470, "5V", "unten")
    pin(980, 470, "USB", "unten")
    line((860, 430), (845, 430), (845, 444))
    gnd(845, 444)
    text(760, 573, "5 V zum ESP32", 10.5, "start", 400, "§MUTED§")
    # Selbsttest-Brücke IO25 -> R6 -> IO26. In Variante A darf sie fest bleiben (Modul an, kein Chip
    # an der Antenne). Sendet das Modul doch, begrenzt R6 den Strom.
    line((860, 250), (815, 250), dash="5 4")
    res(815, 230, "R6", "1 kΩ", seite="left")
    dot(815, 210)
    text(805, 270, "Selbsttest-Brücke,", 10.5, "middle", 400, "§MUTED§")
    text(805, 283, "darf fest bleiben", 10.5, "middle", 400, "§MUTED§")
    # Taster S2 an IO27 nach GND (interner Pull-up), optional: ohne ihn bleibt IO27 offen
    line((860, 300), (790, 300), (790, 310), dash="5 4")
    taster(790, 330, "S2", "Taster", seite="left")
    line((790, 350), (790, 362), dash="5 4")
    gnd(790, 362)
    for i, z in enumerate(("optional: ohne S2", "Selbsttest per App", "oder Konsole (test)")):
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
    text(990, 498, "USB: nur zum Flashen", 10.5, "start", 400, "§MUTED§")
    text(990, 511, "und für die Konsole", 10.5, "start", 400, "§MUTED§")
    notiz(1120, 470, "Ein Akku für alles, S1 schaltet Modul und ESP32 (über U5).",
          "Leitungen kurz (unter ca. 30 cm), nicht an der Antenne entlang.",
          "Reichweite messen (docs/06): Modul allein (5-V-Leitung zum ESP32",
          "abziehen), dann mit ESP32 und VL53L0X, Vergleich am 9-V-Akku.",
          "Deutlich kleiner am 8-V-Ausgang: Modul an eigenen 9-V-Akku,",
          "S1 dann zweipolig (ein Pol je Akku).")


def variante_b():
    rahmen(20, 630, 760, 1105, "Variante B: ohne gemeinsame Masse (Optokoppler)")
    dy = 70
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
    notiz(40, 970, "Nur mit zwei getrennten Akkus: Modul am eigenen 9-V-Akku, ESP32 am NP-F750. Ein",
          "gemeinsamer Akku verbindet die Massen immer. Massen NICHT verbinden, D1 und R1 entfallen.",
          "Der Optokoppler kehrt das Signal um: in config.h MODUL_RX_INVERTIERT = true. Nur nötig,",
          "wenn die Reichweite sinkt, sobald der ESP32 angeschlossen ist.",
          "Prüfsummenfehler: R3 auf 2,2 kΩ. Fällt TXD mit R2 unter ca. 3 V: R2 auf 2,2 kΩ.",
          "Ein Schalter für beide: S1 zweipolig, ein Pol je Akku.")


def option_rxd():
    rahmen(780, 630, 1540, 1105, "Option: wiederholte Ausgabe über RXD (Variante A)")
    flag(1006, 710, "ZC-134 RXD", "up", "versorgung")
    line((1006, 710), (1006, 766))
    nmos(1000, 790, "Q1", "2N7000", seite="right")
    line((976, 790), (940, 790))
    dot(940, 790)
    line((940, 790), (920, 790))
    res(900, 790, "R4", "220 Ω", senkrecht=False, seite="above")
    line((880, 790), (860, 790))
    flag(860, 790, "GPIO 33", "left")
    line((940, 790), (940, 810))
    res(940, 830, "R5", "100 kΩ", seite="left")
    line((940, 850), (940, 870))
    gnd(940, 870)
    line((1006, 814), (1006, 870))
    gnd(1006, 870)
    notiz(800, 930, "Erst den Ruhepegel an RXD messen, dann anschließen.",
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
            f'aria-label="Schaltplan der Napfstation: NP-F750 mit Akkuplatte, Hauptschalter S1 für Lesemodul und ESP32, 8-V-Ausgang über Sicherung ans Lesemodul ZC-134 und über den Regler U5 an den ESP32, '
            f'Pegelanpassung mit BAT85, Entfernungssensor VL53L0X, Selbsttest-Brücke mit 1 kΩ, Taster optional, Variante B mit PC817, Option RXD">')
    return kopf + "\n" + zeichnen() + "\n</svg>\n"


if __name__ == "__main__":
    ziel = Path(__file__).with_name("schaltplan_napfstation.svg")
    ziel.write_text(svg(), encoding="utf-8")
    print(f"geschrieben: {ziel}")
