"""Verdrahtet steuerplatine.kicad_pcb mit Freerouting und füllt die GND-Flächen.

Vorher erzeugen_pcb.py (frische Platine ohne Leiterbahnen). Ablauf: Specctra-Export (In1/In2 sind GND-Ebenen, dort wird nicht
geroutet), Freerouting ohne Oberfläche, Import, GND-Flächen auf F.Cu und B.Cu, Füllen.

Braucht Java 25 und freerouting-2.6.0.jar (66 MB, nicht im Repo):
  https://github.com/freerouting/freerouting/releases/download/v2.6.0/freerouting-2.6.0.jar
Aufruf mit dem Python von KiCad:
  FREEROUTING_JAR=/pfad/freerouting-2.6.0.jar \\
  /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 routen.py [Durchläufe]
"""
import os
import subprocess
import sys
import tempfile
import time

import pcbnew

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import schaltung as s  # noqa: E402
import platzierung as p  # noqa: E402
from erzeugen_pcb import zone  # noqa: E402

JAVA = os.environ.get("JAVA", "/opt/homebrew/opt/openjdk@25/bin/java")
JAR = os.environ.get("FREEROUTING_JAR", "")


def main(durchlaeufe=40, ses_vorhanden=None):
    if not ses_vorhanden and (not JAR or not os.path.exists(JAR)):
        raise SystemExit("FREEROUTING_JAR zeigt nicht auf freerouting-2.6.0.jar")
    pfad = os.path.join(HIER, s.PROJEKT + ".kicad_pcb")
    board = pcbnew.LoadBoard(pfad)
    if len(board.GetTracks()) or board.GetAreaCount() > 2:
        raise SystemExit("Platine ist schon verdrahtet: vorher erzeugen_pcb.py laufen lassen")
    with tempfile.TemporaryDirectory() as tmp:
        dsn = os.path.join(tmp, "steuerplatine.dsn")
        ses = os.path.join(tmp, "steuerplatine.ses")
        if not pcbnew.ExportSpecctraDSN(board, dsn):
            raise SystemExit("Specctra-Export fehlgeschlagen")
        t0 = time.time()
        if ses_vorhanden:
            ses = ses_vorhanden
        r = None if ses_vorhanden else subprocess.run([JAVA, "-Djava.awt.headless=true", "-jar", JAR, "--gui.enabled=false",
                            "-de", dsn, "-do", ses, "-mp", str(durchlaeufe), "-mt", "8"],
                           capture_output=True, text=True)
        if r is not None:
            log = os.path.join(tmp, "routen.log")
            open(log, "w").write(r.stdout + r.stderr)
            fertig = [z for z in r.stdout.splitlines() if "Auto-routing stage completed" in z]
            print(fertig[-1].split("]", 1)[-1].strip() if fertig else "")
            if r.returncode != 0 or not os.path.exists(ses):
                print(r.stdout[-3000:])
                raise SystemExit("Freerouting fehlgeschlagen")
            print("Freerouting: {:.0f} s".format(time.time() - t0))
        if not pcbnew.ImportSpecctraSES(board, ses):
            raise SystemExit("Session-Import fehlgeschlagen")
        if r is not None:
            # Ergebnis behalten: routen.py --ses steuerplatine.ses baut den Stand ohne Freerouting nach
            import shutil
            shutil.copyfile(ses, os.path.join(HIER, s.PROJEKT + ".ses"))
    # Restring der Vias mindestens 0,15 mm (Freerouting mischt manchmal 0,6 mm mit 0,4 mm Bohrung)
    for v in board.GetTracks():
        if v.GetClass() == "PCB_VIA":
            w, d = v.GetWidth(pcbnew.F_Cu), v.GetDrillValue()
            if w - d < pcbnew.FromMM(0.3):
                v.SetDrill(pcbnew.FromMM(0.3) if w <= pcbnew.FromMM(0.65) else d)
                if v.GetWidth(pcbnew.F_Cu) - v.GetDrillValue() < pcbnew.FromMM(0.3):
                    v.SetWidth(pcbnew.F_Cu, v.GetDrillValue() + pcbnew.FromMM(0.3))
    gnd = board.FindNet("GND")
    rand = 0.5
    rahmen = [(rand, rand), (p.BREITE - rand, rand), (p.BREITE - rand, p.HOEHE - rand), (rand, p.HOEHE - rand)]
    zone(board, gnd, [pcbnew.F_Cu], rahmen, "GND_F")
    zone(board, gnd, [pcbnew.B_Cu], rahmen, "GND_B")
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    board.BuildConnectivity()
    offen = board.GetConnectivity().GetUnconnectedCount(False)
    pcbnew.SaveBoard(pfad, board)
    n_bahnen = sum(1 for t in board.GetTracks() if t.GetClass() == "PCB_TRACK")
    n_vias = sum(1 for t in board.GetTracks() if t.GetClass() == "PCB_VIA")
    print("gespeichert:", pfad, "-", n_bahnen, "Leiterbahnen,", n_vias, "Vias, offen:", offen)


if __name__ == "__main__":
    # routen.py [Durchläufe] [--ses vorhandene.ses]
    args = sys.argv[1:]
    ses = None
    if "--ses" in args:
        i = args.index("--ses")
        ses = args[i + 1]
        del args[i:i + 2]
    main(int(args[0]) if args else 40, ses)
