"""Erzeugt die unverdrahtete Platine steuerplatine.kicad_pcb (4 Lagen, 100 x 100 mm).

Liest schaltung.py (Teile, Netze) und platzierung.py (Lage). Legt an: Umriss, Footprints mit
Netzen und Verweis auf die Schaltplan-Symbole, GND-Flächen auf In1/In2, Sperrfläche unter
der ESP32-Antenne, Beschriftung. Verdrahtet wird danach mit routen.py (Freerouting).

Aufruf mit dem Python von KiCad (wegen pcbnew):
  /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 erzeugen_pcb.py
"""
import os
import sys

import pcbnew

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import schaltung as s  # noqa: E402
import platzierung as p  # noqa: E402
from erzeugen_sch import uid  # noqa: E402

FP_DIR = "/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints"


def offene_netze():
    """Namen der Einzelnetze offener Pins, wie sie der Schaltplan vergibt (für den Abgleich)."""
    import subprocess
    import tempfile
    sys.path.insert(0, HIER)
    import kicadlib as k
    cli = "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"
    with tempfile.TemporaryDirectory() as tmp:
        net = os.path.join(tmp, "n.net")
        subprocess.run([cli, "sch", "export", "netlist", "--format", "kicadsexpr", "-o", net,
                        os.path.join(HIER, s.PROJEKT + ".kicad_sch")], check=True, capture_output=True)
        tree = k.parse(open(net, encoding="utf-8").read())[0]
    out = {}
    for n in k.find(k.first(tree, "nets"), "net"):
        name = str(k.first(n, "name")[1])
        if name.startswith("unconnected-"):
            for nd in k.find(n, "node"):
                out[(str(k.first(nd, "ref")[1]), str(k.first(nd, "pin")[1]))] = name
    return out


def mm(v):
    return pcbnew.FromMM(float(v))


def vec(x, y):
    return pcbnew.VECTOR2I(mm(x), mm(y))


def umriss(board):
    w, h, r = p.BREITE, p.HOEHE, p.ECKRADIUS

    def seg(x0, y0, x1, y1):
        sh = pcbnew.PCB_SHAPE(board)
        sh.SetShape(pcbnew.SHAPE_T_SEGMENT)
        sh.SetStart(vec(x0, y0))
        sh.SetEnd(vec(x1, y1))
        sh.SetLayer(pcbnew.Edge_Cuts)
        sh.SetWidth(mm(0.1))
        board.Add(sh)

    def bogen(cx, cy, a0):
        import math
        sh = pcbnew.PCB_SHAPE(board)
        sh.SetShape(pcbnew.SHAPE_T_ARC)
        pts = []
        for a in (a0, a0 + 45, a0 + 90):
            rad = math.radians(a)
            pts.append(vec(cx + r * math.cos(rad), cy - r * math.sin(rad)))
        sh.SetArcGeometry(pts[0], pts[1], pts[2])
        sh.SetLayer(pcbnew.Edge_Cuts)
        sh.SetWidth(mm(0.1))
        board.Add(sh)

    seg(r, 0, w - r, 0)
    seg(w, r, w, h - r)
    seg(w - r, h, r, h)
    seg(0, h - r, 0, r)
    bogen(w - r, r, 0)        # oben rechts
    bogen(r, r, 90)           # oben links
    bogen(r, h - r, 180)      # unten links
    bogen(w - r, h - r, 270)  # unten rechts


def zone(board, net, layers, pts, name, prio=0, clearance=0.3):
    z = pcbnew.ZONE(board)
    ls = pcbnew.LSET()
    for la in layers:
        ls.AddLayer(la)
    z.SetLayerSet(ls)
    if net is not None:
        z.SetNet(net)
    z.SetZoneName(name)
    z.SetAssignedPriority(prio)
    z.SetLocalClearance(mm(clearance))
    z.SetMinThickness(mm(0.25))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THT_THERMAL)  # SMD voll, THT mit Wärmefalle
    z.SetThermalReliefGap(mm(0.3))
    z.SetThermalReliefSpokeWidth(mm(0.4))
    o = z.Outline()
    o.NewOutline()
    for x, y in pts:
        o.Append(mm(x), mm(y))
    board.Add(z)
    return z


def sperrflaeche(board, x0, y0, x1, y1, name):
    z = pcbnew.ZONE(board)
    z.SetIsRuleArea(True)
    z.SetDoNotAllowTracks(True)
    z.SetDoNotAllowVias(True)
    z.SetDoNotAllowPads(False)
    z.SetDoNotAllowFootprints(False)
    z.SetDoNotAllowZoneFills(True)
    z.SetLayerSet(pcbnew.LSET.AllCuMask())
    z.SetZoneName(name)
    o = z.Outline()
    o.NewOutline()
    for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
        o.Append(mm(x), mm(y))
    board.Add(z)


def text(board, t, x, y, size=1.0, layer=pcbnew.F_SilkS, winkel=0):
    tx = pcbnew.PCB_TEXT(board)
    tx.SetText(t)
    tx.SetPosition(vec(x, y))
    tx.SetLayer(layer)
    tx.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size)))
    tx.SetTextThickness(mm(size * 0.15))
    tx.SetTextAngleDegrees(winkel)
    board.Add(tx)


def main(pfad=None):
    pfad = pfad or os.path.join(HIER, s.PROJEKT + ".kicad_pcb")
    if os.path.exists(pfad):
        os.remove(pfad)
    board = pcbnew.NewBoard(pfad)
    board.SetCopperLayerCount(4)
    board.SetLayerType(pcbnew.In1_Cu, pcbnew.LT_POWER)
    board.SetLayerType(pcbnew.In2_Cu, pcbnew.LT_POWER)
    tb = board.GetTitleBlock()
    tb.SetTitle(s.TITEL)
    tb.SetRevision(s.REVISION)
    tb.SetDate(s.DATUM)
    tb.SetCompany("ChipRead")
    tb.SetComment(0, "Erzeugt von hardware/steuerplatine/erzeugen_pcb.py und routen.py")

    umriss(board)
    # Hilfsursprung unten links: Gerber, Bohrdaten und Bestückungsplan mit positiven Koordinaten
    board.GetDesignSettings().SetAuxOrigin(vec(0, p.HOEHE))

    # Netze
    nets = {}
    for name in sorted(s.netze()):
        ni = pcbnew.NETINFO_ITEM(board, name)
        board.Add(ni)
        nets[name] = ni

    offen = offene_netze()
    fehlend = [t["ref"] for t in s.TEILE if t["ref"] not in p.PLATZ]
    if fehlend:
        raise SystemExit("Keine Lage für: " + ", ".join(fehlend))

    for t in s.TEILE:
        lib, name = t["fp"].split(":", 1)
        fp = pcbnew.FootprintLoad(os.path.join(FP_DIR, lib + ".pretty"), name)
        fp.SetFPID(pcbnew.LIB_ID(lib, name))
        fp.SetReference(t["ref"])
        fp.SetValue(t["wert"])
        x, y, rot = p.PLATZ[t["ref"]]
        fp.SetPosition(vec(x, y))
        fp.SetOrientationDegrees(rot)
        fp.SetPath(pcbnew.KIID_PATH("/" + uid("sym", t["ref"])))
        fp.SetSheetname("/")
        fp.SetSheetfile(s.PROJEKT + ".kicad_sch")
        mech = t["sym"].startswith("Mechanical:") or t["sym"] == "Connector:TestPoint"
        if mech:
            fp.SetExcludedFromBOM(True)
        if t["dnp"]:
            fp.SetDNP(True)
        for feld, wert in (("MPN", t["mpn"]), ("Hersteller", t["hersteller"]),
                           ("Description", t["beschreibung"])):
            fp.SetField(feld, wert)
            f = fp.GetField(feld)
            if f is not None:
                f.SetVisible(False)
        board.Add(fp)
        for pad in fp.Pads():
            nr = pad.GetNumber()
            if nr not in t["pins"]:
                continue
            net = t["pins"][nr] or offen.get((t["ref"], nr))
            if net:
                if net not in nets:
                    nets[net] = pcbnew.NETINFO_ITEM(board, net)
                    board.Add(nets[net])
                pad.SetNet(nets[net])
        # Werte auf F.Fab lassen, Referenz klein
        ref = fp.Reference()
        ref.SetTextSize(pcbnew.VECTOR2I(mm(0.8), mm(0.8)))
        ref.SetTextThickness(mm(0.12))
        if not p.ref_sichtbar(t["ref"]):
            ref.SetVisible(False)

    # Innenlagen: durchgehend GND
    rand = 0.5
    rahmen = [(rand, rand), (p.BREITE - rand, rand), (p.BREITE - rand, p.HOEHE - rand), (rand, p.HOEHE - rand)]
    zone(board, nets["GND"], [pcbnew.In1_Cu], rahmen, "GND_In1")
    zone(board, nets["GND"], [pcbnew.In2_Cu], rahmen, "GND_In2")

    # Beschriftung
    for ref, (t, dx, dy, gr, w) in p.STECKER_TEXT.items():
        x, y, _ = p.PLATZ[ref]
        text(board, t, x + dx, y + dy, gr, winkel=w)
    for t, x, y, gr in p.TITEL_TEXT:
        text(board, t.format(rev=s.REVISION, datum=s.DATUM), x, y, gr)

    board.BuildConnectivity()
    pcbnew.SaveBoard(pfad, board)
    print("geschrieben:", pfad, "-", len(s.TEILE), "Footprints,", len(nets), "Netze")
    return pfad


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
