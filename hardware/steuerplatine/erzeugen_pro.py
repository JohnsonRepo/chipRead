"""Erzeugt steuerplatine.kicad_pro: Netzklassen und Entwurfsregeln (PCBWay, 4 Lagen).

Vorlage ist die Projektdatei des Ausgangsentwurfs (hardware/em4095_vorlage_rev2).
Aufruf: python3 erzeugen_pro.py
"""
import copy
import json
import os

import schaltung as s
from erzeugen_sch import ROOT

HIER = os.path.dirname(os.path.abspath(__file__))
VORLAGE = os.path.join(HIER, "..", "em4095_vorlage_rev2", "em4095-esp32-134khz-reader.kicad_pro")

# PCBWay Standard: Leiterbahn/Abstand >= 0,127 mm (5 mil), Bohrung >= 0,2 mm.
# Wir bleiben mit 0,15 mm darüber; 0,2 mm Bohrung nur für die Wärmevias im ESP32-Footprint.
REGELN = dict(min_clearance=0.15, min_track_width=0.15, min_via_diameter=0.6,
              min_through_hole_diameter=0.2, min_copper_edge_clearance=0.4,
              min_hole_clearance=0.25, min_hole_to_hole=0.25, min_via_annular_width=0.13)


def main():
    pro = json.load(open(VORLAGE, encoding="utf-8"))
    pro["meta"]["filename"] = s.PROJEKT + ".kicad_pro"
    ns = pro["net_settings"]
    basis = copy.deepcopy(ns["classes"][0])
    basis.update(name="Default", track_width=0.2, clearance=0.15, via_diameter=0.6, via_drill=0.3)
    klassen = [basis]
    for prio, (name, k) in enumerate(s.NETZKLASSEN.items()):
        c = copy.deepcopy(basis)
        c.update(name=name, track_width=k["breite"], clearance=k["abstand"], priority=prio,
                 via_diameter=0.8 if k["breite"] >= 0.5 else 0.6,
                 via_drill=0.4 if k["breite"] >= 0.5 else 0.3)
        klassen.append(c)
    ns["classes"] = klassen
    ns["netclass_assignments"] = {}
    ns["netclass_patterns"] = [{"netclass": name, "pattern": netz}
                               for name, k in s.NETZKLASSEN.items() for netz in k["netze"]]
    ds = pro["board"]["design_settings"]
    ds["rules"].update(REGELN)
    ds["track_widths"] = [0.2, 0.3, 0.5, 0.6, 1.0]
    ds["via_dimensions"] = [{"diameter": 0.6, "drill": 0.3}, {"diameter": 0.8, "drill": 0.4}]
    pro["sheets"] = [[ROOT, "Root"]]
    pro["boards"] = []
    for key in ("text_variables",):
        pro[key] = {}
    pfad = os.path.join(HIER, s.PROJEKT + ".kicad_pro")
    json.dump(pro, open(pfad, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    print("geschrieben:", pfad)


if __name__ == "__main__":
    main()
