"""Fertigungsdateien für PCBWay (bestückt, nur Oberseite) und Ansichten.

Schreibt nach fertigung/:
  gerber/ und steuerplatine_gerber.zip   Gerber (4 Lagen) und Bohrdaten
  steuerplatine_stueckliste.csv          Stückliste im Format von PCBWay (ohne nicht bestückte Teile)
  steuerplatine_bestueckung.csv          Bestückungsplan (Designator, Mid X, Mid Y, Layer, Rotation)
  steuerplatine_bestueckungszeichnung.pdf  Bestückungszeichnung für PCBWay (Assembly Instruction Drawing)
  steuerplatine_schaltplan.pdf, steuerplatine_layout.pdf, ansicht_oben.png, ansicht_unten.png
  drc.txt, erc.txt

Aufruf: python3 fertigung.py   (nutzt kicad-cli)
"""
import csv
import os
import shutil
import subprocess
import zipfile

import schaltung as s

HIER = os.path.dirname(os.path.abspath(__file__))
CLI = "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"
AUS = os.path.join(HIER, "fertigung")
PCB = os.path.join(HIER, s.PROJEKT + ".kicad_pcb")
SCH = os.path.join(HIER, s.PROJEKT + ".kicad_sch")
ALLGEMEIN = {
    "AO3400A": "N-MOSFET 30 V 5,7 A, Logikpegel (IR-Strahler, Lichtschranken, Hubmagnet)",
    "2N7002LT1G": "N-MOSFET 60 V 0,3 A (SHD-Treiber, Leuchtring, Kamera-3,3 V)",
    "AO3401A": "P-MOSFET -30 V -4 A, Logikpegel (Sensorschiene, Kamera-3,3 V)",
    "MBRA340T3G": "Schottky 40 V 3 A, SMA (USB-Einspeisung, Freilauf Hubmagnet)",
}
THT = ("TerminalBlock", "Connector_JST", "Connector_PinHeader", "Capacitor_THT", "MountingHole")


def cli(*args):
    r = subprocess.run([CLI] + list(args), capture_output=True, text=True)
    if r.returncode not in (0, 5):   # 5 = DRC/ERC mit Befund
        raise SystemExit(" ".join(args) + "\n" + r.stdout + r.stderr)
    return r.stdout


def stueckliste():
    gruppen = {}
    for t in s.TEILE:
        if t["dnp"] or s.ohne_bestueckung(t):
            continue
        key = (t["mpn"], t["hersteller"], t["wert"], t["fp"])
        gruppen.setdefault(key, []).append(t)
    pfad = os.path.join(AUS, s.PROJEKT + "_stueckliste.csv")
    with open(pfad, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Item", "Designator", "Quantity", "Manufacturer Name", "Manufacturer Part Number",
                    "Description", "Package", "Type"])
        for i, ((mpn, herst, wert, fp), teile) in enumerate(
                sorted(gruppen.items(), key=lambda kv: kv[1][0]["ref"]), start=1):
            refs = sorted((t["ref"] for t in teile), key=lambda r: (r.rstrip("0123456789"), int(r[len(r.rstrip("0123456789")):] or 0)))
            typ = "THT" if fp.split(":")[0].startswith(THT) else "SMD"
            texte = {t["beschreibung"] for t in teile}
            if len(texte) == 1:
                beschr = "{} – {}".format(wert, teile[0]["beschreibung"])
            else:
                art = {"Device:R": "Widerstand", "Device:C": "Kondensator"}.get(teile[0]["sym"], "")
                beschr = ALLGEMEIN.get(mpn) or "{} {}".format(art, wert).strip()
            w.writerow([i, ", ".join(refs), len(refs), herst, mpn, beschr, fp.split(":")[1], typ])
    return pfad, len(gruppen)


def bestueckung():
    roh = os.path.join(AUS, "pos_roh.csv")
    cli("pcb", "export", "pos", "--format", "csv", "--units", "mm", "--side", "front",
        "--exclude-dnp", "--use-drill-file-origin", "-o", roh, PCB)
    dnp = {t["ref"] for t in s.TEILE if t["dnp"]}
    ohne = {t["ref"] for t in s.TEILE if s.ohne_bestueckung(t)}
    pfad = os.path.join(AUS, s.PROJEKT + "_bestueckung.csv")
    n = 0
    with open(roh, encoding="utf-8") as fin, open(pfad, "w", newline="", encoding="utf-8") as fout:
        r = csv.DictReader(fin)
        w = csv.writer(fout)
        w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
        for row in r:
            if row["Ref"] in dnp or row["Ref"] in ohne:
                continue
            # Ursprung unten links (Hilfsursprung), y nach oben wie bei PCBWay
            w.writerow([row["Ref"], row["PosX"], row["PosY"], "Top", row["Rot"]])
            n += 1
    os.remove(roh)
    return pfad, n


def bestueckungszeichnung():
    """Für PCBWay („Assembly Instruction Drawing“): Seite 1 Bestückungslage mit Referenzen, Pads und
    durchgestrichenen DNP-Plätzen, Seite 2 Bestückungsdruck. Ohne Rahmen, damit nichts die Platine verdeckt."""
    pfad = os.path.join(AUS, s.PROJEKT + "_bestueckungszeichnung.pdf")
    cli("pcb", "export", "pdf", "--mode-multipage", "--layers", "F.Fab,F.Silkscreen", "--common-layers", "Edge.Cuts",
        "--crossout-DNP-footprints-on-fab-layers", "--sketch-pads-on-fab-layers", "--exclude-value",
        "--black-and-white", "--scale", "0", "-o", pfad, PCB)
    return pfad


def main():
    if os.path.exists(AUS):
        shutil.rmtree(AUS)
    os.makedirs(os.path.join(AUS, "gerber"))
    g = os.path.join(AUS, "gerber")
    cli("pcb", "export", "gerbers", "--layers",
        "F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts",
        "--subtract-soldermask", "--use-drill-file-origin", "-o", g + "/", PCB)
    cli("pcb", "export", "drill", "--format", "excellon", "--excellon-separate-th", "--drill-origin", "plot",
        "--generate-map", "--map-format", "pdf", "-o", g + "/", PCB)
    zpfad = os.path.join(AUS, s.PROJEKT + "_gerber.zip")
    with zipfile.ZipFile(zpfad, "w", zipfile.ZIP_DEFLATED) as z:
        for name in sorted(os.listdir(g)):
            z.write(os.path.join(g, name), name)
    bom, n_bom = stueckliste()
    cpl, n_cpl = bestueckung()
    cli("sch", "export", "pdf", "-o", os.path.join(AUS, s.PROJEKT + "_schaltplan.pdf"), SCH)
    cli("pcb", "export", "pdf", "--layers", "F.Cu,F.Silkscreen,F.Fab,Edge.Cuts", "--mode-multipage",
        "-o", os.path.join(AUS, s.PROJEKT + "_layout.pdf"), PCB)
    bestueckungszeichnung()
    for seite in ("top", "bottom"):
        cli("pcb", "render", "--side", seite, "--width", "1600", "--height", "1600", "--quality", "high",
            "-o", os.path.join(AUS, "ansicht_{}.png".format("oben" if seite == "top" else "unten")), PCB)
    drc = cli("pcb", "drc", "--schematic-parity", "-o", os.path.join(AUS, "drc.txt"), PCB)
    erc = cli("sch", "erc", "-o", os.path.join(AUS, "erc.txt"), SCH)
    print("Gerber:", zpfad)
    print("Stückliste:", bom, "-", n_bom, "Positionen")
    print("Bestückung:", cpl, "-", n_cpl, "Teile")
    print(drc.strip().splitlines()[-3:] if drc else "")
    print(erc.strip().splitlines()[-2:] if erc else "")


if __name__ == "__main__":
    main()
