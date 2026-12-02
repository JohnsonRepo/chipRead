"""Erzeugt den KiCad-Schaltplan steuerplatine.kicad_sch aus schaltung.py.

Jeder Pin bekommt ein globales Label mit seinem Netznamen (keine Drähte), offene Pins
ein No-Connect. Bauteile liegen blockweise auf einem A0-Blatt. Netze mit Versorgungs-
eingängen ohne treibenden Ausgang bekommen ein PWR_FLAG (für den ERC).

Aufruf: python3 erzeugen_sch.py   (nur Standardbibliothek)
"""
import copy
import os
import uuid

import kicadlib as k
import schaltung as s

HIER = os.path.dirname(os.path.abspath(__file__))
NS = uuid.UUID("6f2b1d5e-6c1a-4f7e-9a51-0c3d2b7e8a10")
EIGENE_LIB = os.path.join(HIER, "steuerplatine.kicad_sym")
RASTER = 2.54


def uid(*teile):
    return str(uuid.uuid5(NS, "/".join(str(t) for t in teile)))


ROOT = uid("root")


def raster(v):
    return round(v / RASTER) * RASTER


def eigenes_symbol(name):
    tree = k.parse(open(EIGENE_LIB, encoding="utf-8").read())[0]
    for sym in k.find(tree, "symbol"):
        if sym[1] == name:
            sym = copy.deepcopy(sym)
            sym[1] = k.Q("Steuerplatine:" + name)
            return sym
    raise KeyError(name)


def lade_symbol(lib_id):
    if lib_id.startswith("Steuerplatine:"):
        return eigenes_symbol(lib_id.split(":", 1)[1])
    return k.get_symbol(lib_id)


def bbox(sym):
    """Ausdehnung des Symbols (Lib-Koordinaten, y nach oben) aus Pins und Rechtecken."""
    xs, ys = [0.0], [0.0]
    for sub in k.find(sym, "symbol"):
        for r in k.find(sub, "rectangle"):
            st, en = k.first(r, "start"), k.first(r, "end")
            xs += [float(st[1]), float(en[1])]
            ys += [float(st[2]), float(en[2])]
        for pl in k.find(sub, "polyline"):
            for xy in k.find(k.first(pl, "pts"), "xy"):
                xs.append(float(xy[1]))
                ys.append(float(xy[2]))
        for c in k.find(sub, "circle"):
            ce, ra = k.first(c, "center"), float(k.first(c, "radius")[1])
            xs += [float(ce[1]) - ra, float(ce[1]) + ra]
            ys += [float(ce[2]) - ra, float(ce[2]) + ra]
    for (_, _, _, x, y, _) in k.symbol_pins(sym):
        xs.append(x)
        ys.append(y)
    return min(xs), min(ys), max(xs), max(ys)


def label_winkel(pin_winkel):
    # Pin-Winkel zeigt vom Anschlusspunkt zum Körper; das Label zeigt weg vom Körper.
    return {0: 180, 180: 0, 90: 270, 270: 90}[int(pin_winkel) % 360]


def text_breite(t):
    return 1.0 * len(t) + 4.0


def eff(size=1.27, hide=False, justify=None, bold=False):
    font = ["font", ["size", size, size]]
    if bold:
        font.append(["bold", "yes"])
    e = ["effects", font]
    if justify:
        e.append(["justify"] + justify.split())
    if hide:
        e.append(["hide", "yes"])
    return e


def prop(name, wert, x, y, hide=False, winkel=0, size=1.27):
    return ["property", k.Q(name), k.Q(wert), ["at", round(x, 3), round(y, 3), winkel], eff(size, hide)]


def main():
    lib_syms = {}
    for t in s.TEILE:
        if t["sym"] not in lib_syms:
            lib_syms[t["sym"]] = lade_symbol(t["sym"])
    lib_syms["power:PWR_FLAG"] = k.get_symbol("power:PWR_FLAG")

    # Pin-Typen je Netz (für PWR_FLAG)
    typen = {}
    for t in s.TEILE:
        pins = {p[0]: p for p in k.symbol_pins(lib_syms[t["sym"]])}
        for pin, net in t["pins"].items():
            if net:
                typen.setdefault(net, set()).add(pins[pin][2])
    flags = sorted(n for n, ty in typen.items() if "power_in" in ty and "power_out" not in ty)

    # Platzierung: Blöcke in Spalten, darin Zeilen
    bloecke = []
    for t in s.TEILE:
        if t["block"] not in bloecke:
            bloecke.append(t["block"])
    BLATT_B, BLATT_H = 1189.0, 841.0
    spalten_breite = 290.0
    elemente = []          # (x, y, teil)
    texte = []
    bx, by = 20.0, 25.0
    zeile_h = 0.0
    for block in bloecke:
        teile = [t for t in s.TEILE if t["block"] == block]
        # Platzbedarf je Teil
        boxen = []
        for t in teile:
            sym = lib_syms[t["sym"]]
            x0, y0, x1, y1 = bbox(sym)
            pins = {p[0]: p for p in k.symbol_pins(sym)}
            links = rechts = oben = unten = 0.0
            for pin, net in t["pins"].items():
                if pin not in pins:
                    continue
                w = int(pins[pin][5]) % 360
                lb = text_breite(net or "X")
                if w == 0:
                    links = max(links, lb)
                elif w == 180:
                    rechts = max(rechts, lb)
                elif w == 90:
                    unten = max(unten, lb)
                else:
                    oben = max(oben, lb)
            breite = (x1 - x0) + links + rechts + 8
            hoehe = (y1 - y0) + oben + unten + 10
            boxen.append((t, x0, y0, x1, y1, links, oben, breite, hoehe))
        # Block im Raster der Spalten
        if bx + spalten_breite > BLATT_B - 10:
            bx = 20.0
            by += zeile_h + 20
            zeile_h = 0.0
        texte.append((bx, by, block))
        cx, cy, reihe_h, block_h = bx, by + 12, 0.0, 0.0
        breite_block = spalten_breite if block not in ("ESP32-S3", "Leser EM4095", "Kamera") else spalten_breite
        for (t, x0, y0, x1, y1, links, oben, breite, hoehe) in boxen:
            if cx + breite > bx + breite_block and cx > bx:
                cx = bx
                cy += reihe_h
                reihe_h = 0.0
            # Ursprung so, dass die linke obere Ecke (inkl. Labels) bei (cx, cy) liegt
            ox = raster(cx + links - x0 + 2)
            oy = raster(cy + oben + y1 + 2)   # y1 ist oben (Lib), Schaltplan-y nach unten
            elemente.append((ox, oy, t))
            cx += breite
            reihe_h = max(reihe_h, hoehe)
        block_h = cy + reihe_h - by
        zeile_h = max(zeile_h, block_h)
        bx += spalten_breite + 10

    out = ["kicad_sch", ["version", "20250114"], ["generator", k.Q("eeschema")],
           ["generator_version", k.Q("10.0")], ["uuid", k.Q(ROOT)], ["paper", k.Q("A0")],
           ["title_block", ["title", k.Q(s.TITEL)], ["date", k.Q(s.DATUM)], ["rev", k.Q(s.REVISION)],
            ["company", k.Q("ChipRead – Tierschutzverein")],
            ["comment", 1, k.Q("Erzeugt von hardware/steuerplatine/erzeugen_sch.py aus schaltung.py – nicht von Hand ändern")],
            ["comment", 2, k.Q("Plan: docs/15-steuerplatine.md")]]]
    out.append(["lib_symbols"] + [lib_syms[n] for n in sorted(lib_syms)])

    for (x, y, titel) in texte:
        out.append(["text", k.Q(titel), ["exclude_from_sim", "no"], ["at", x, y, 0],
                    eff(3.0, justify="left bottom", bold=True), ["uuid", k.Q(uid("text", titel))]])

    labels, ncs, symbole = [], [], []
    for (ox, oy, t) in elemente:
        sym = lib_syms[t["sym"]]
        pins = {p[0]: p for p in k.symbol_pins(sym)}
        for pin, net in sorted(t["pins"].items()):
            num, name, typ, px, py, pw = pins[pin]
            ax, ay = round(ox + px, 3), round(oy - py, 3)
            if net is None:
                ncs.append(["no_connect", ["at", ax, ay], ["uuid", k.Q(uid("nc", t["ref"], pin))]])
                continue
            lw = label_winkel(pw)
            just = "left" if lw in (0, 90) else "right"
            labels.append(["global_label", k.Q(net), ["shape", "passive"], ["at", ax, ay, lw],
                           ["fields_autoplaced", "yes"], eff(1.27, justify=just),
                           ["uuid", k.Q(uid("lbl", t["ref"], pin))],
                           ["property", k.Q("Intersheetrefs"), k.Q("${INTERSHEET_REFS}"),
                            ["at", ax, ay, 0], eff(1.27, hide=True)]])
        # Symbolinstanz
        lprops = {p[1]: p for p in k.find(sym, "property")}

        def pos(name, dx=0.0, dy=0.0):
            p = lprops.get(name)
            if p is None:
                return ox + dx, oy + dy, 0
            at = k.first(p, "at")
            return ox + float(at[1]), oy - float(at[2]), int(float(at[3])) if len(at) > 3 else 0

        ist_mech = t["sym"].startswith(("Mechanical:", "Jumper:")) or t["sym"] == "Connector:TestPoint"
        rx, ry, rw = pos("Reference")
        vx, vy, vw = pos("Value")
        inst = ["symbol", ["lib_id", k.Q(t["sym"])], ["at", ox, oy, 0], ["unit", 1],
                ["exclude_from_sim", "no"], ["in_bom", "no" if ist_mech else "yes"],
                ["on_board", "yes"], ["dnp", "yes" if t["dnp"] else "no"],
                ["uuid", k.Q(uid("sym", t["ref"]))],
                prop("Reference", t["ref"], rx, ry, winkel=rw),
                prop("Value", t["wert"], vx, vy, winkel=vw),
                prop("Footprint", t["fp"], ox, oy, hide=True),
                prop("Datasheet", "~", ox, oy, hide=True),
                prop("Description", t["beschreibung"], ox, oy, hide=True),
                prop("MPN", t["mpn"], ox, oy, hide=True),
                prop("Hersteller", t["hersteller"], ox, oy, hide=True)]
        for pin in sorted(pins, key=lambda p: (len(p), p)):
            inst.append(["pin", k.Q(pin), ["uuid", k.Q(uid("pin", t["ref"], pin))]])
        inst.append(["instances", ["project", k.Q(s.PROJEKT),
                                   ["path", k.Q("/" + ROOT), ["reference", k.Q(t["ref"])], ["unit", 1]]]])
        symbole.append(inst)

    # PWR_FLAGs unten rechts in einer Reihe
    fx, fy = 30.0, BLATT_H - 40.0
    out.append(["text", k.Q("PWR_FLAG (ERC)"), ["exclude_from_sim", "no"], ["at", fx - 10, fy - 15, 0],
                eff(3.0, justify="left bottom", bold=True), ["uuid", k.Q(uid("text", "flags"))]])
    for i, net in enumerate(flags):
        ox, oy = raster(fx + i * 30.0), raster(fy)
        ref = "#FLG{:02d}".format(i + 1)
        labels.append(["global_label", k.Q(net), ["shape", "passive"], ["at", ox, oy, 270],
                       ["fields_autoplaced", "yes"], eff(1.27, justify="right"),
                       ["uuid", k.Q(uid("lbl", ref))],
                       ["property", k.Q("Intersheetrefs"), k.Q("${INTERSHEET_REFS}"), ["at", ox, oy, 0],
                        eff(1.27, hide=True)]])
        symbole.append(["symbol", ["lib_id", k.Q("power:PWR_FLAG")], ["at", ox, oy, 0], ["unit", 1],
                        ["exclude_from_sim", "no"], ["in_bom", "yes"], ["on_board", "yes"], ["dnp", "no"],
                        ["uuid", k.Q(uid("sym", ref))],
                        prop("Reference", ref, ox, oy + 3.81, hide=True),
                        prop("Value", "PWR_FLAG", ox, oy - 3.81),
                        prop("Footprint", "", ox, oy, hide=True),
                        prop("Datasheet", "~", ox, oy, hide=True),
                        ["pin", k.Q("1"), ["uuid", k.Q(uid("pin", ref, "1"))]],
                        ["instances", ["project", k.Q(s.PROJEKT),
                                       ["path", k.Q("/" + ROOT), ["reference", k.Q(ref)], ["unit", 1]]]]])

    out += ncs + labels + symbole
    out.append(["sheet_instances", ["path", k.Q("/"), ["page", k.Q("1")]]])
    out.append(["embedded_fonts", "no"])
    pfad = os.path.join(HIER, s.PROJEKT + ".kicad_sch")
    open(pfad, "w", encoding="utf-8").write(k.dump(out) + "\n")
    print("geschrieben:", pfad, "-", len(symbole), "Symbole,", len(labels), "Labels,", len(ncs),
          "No-Connects, PWR_FLAG an", ", ".join(flags))


if __name__ == "__main__":
    main()
