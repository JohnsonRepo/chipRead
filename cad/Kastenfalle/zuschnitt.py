"""Zuschnitt-Zeichnungen für die Kastenfalle: Polycarbonat und Holz (seit Rev. 42 Birke-Multiplex).

Liest Maße, Nuten, Ausschnitte und Bohrungen direkt aus Kastenfalle.py (ohne
Fusion): Die Bau-Funktionen des Skripts laufen mit einem Aufzeichner statt mit
Fusion, die Zeichnungen passen also immer zum CAD-Modell. Ergebnis in
zuschnitt/:

  Zuschnitt_Polycarbonat.html  Bestellung Polycarbonat (A4 quer)
  Zuschnitt_Holz.html          Zuschnitt, Nuten und Bohrungen der Holzteile
                               (bis Rev. 41 Zuschnitt_Spanplatte.html)
                               Beide im Browser öffnen und als PDF drucken,
                               Ränder "keine", Maßstab 100 %.
  <Teil>.dxf                   Polycarbonat: Kontur und Bohrungen 1:1 in mm,
                               Nullpunkt wie in der Zeichnung, für Händler mit CNC.

Aufruf:  python3 zuschnitt.py        (nur Python 3, keine Pakete)
"""
import datetime
import importlib.util
import math
import os
import re
import sys
import types

HIER = os.path.dirname(os.path.abspath(__file__))
AUSGABE = os.path.join(HIER, 'zuschnitt')

MASSSTAB_LANG = 4          # lange Teile, 1:4 auf A4 quer
MASSSTAB_TUER = 3          # Tür, 1:3

# Bohrungen, die nicht vorher gebohrt werden: erst beim Einbau (docs/07, Montage)
BEIM_EINBAU = [r'^Tuer_Riegelloch$', r'^Stirnbrett_Riegelbohrung$', r'^Vorbohrung_Boden_']


def beim_einbau(name):
    return any(re.search(m, name) for m in BEIM_EINBAU)


# Schnitte, die nicht gezeichnet werden: das runde Ende der gestoppten Spulennuten
# (Rev. 30). Es liegt hinter dem Maß, bis zu dem die Fräsermitte fährt (allgemeiner Hinweis).
OHNE_ZEICHNUNG = [r'^Spulennut_.*_Ende(_|$)']

# Bedeutung nach dem Namen des Schnitts im Fusion-Skript (regulärer Ausdruck)
ZWECK = [
    (r'^Lueftung_',       'Lüftung'),
    (r'^Schrauben_Dachleiste', 'Durchgang für die Spax {spax_leiste} in den Oberholm, oben ansenken (Senkkopf). Vorn unter '
                               'den Gehäusefüßen geht stattdessen eine {spax_fuss} durch Fuß und Leiste'),
    (r'^Falz_Dachleiste',  'Falz für die Längsseite des Daches, mit dem Oberholm darunter seine Nut'),
    (r'^Lichtschranke_',  'Lichtschranke (M8-Fassung), links und rechts fluchtend'),
    (r'^Tuer_Riegelloch', 'Riegelloch, nur Tür vorn. Beim Einbau durch die Stiftführung bohren, NICHT bestellen'),
    (r'^Stirnbrett_Riegelbohrung', 'Riegelbohrung. Beim Einbau durch die Stiftführung des Magnethalters bohren, nicht vorher'),
    (r'^Heckbrett_Steckloch_', 'Sackloch für die Steckbolzen: oben verriegelt, unten hält es die offene Tür. '
                               'Am besten nach dem Anschrauben der hinteren Führung durch deren Löcher bohren'),
    (r'^Schraube_Boden_', 'Durchgang für die Spax in Stirn- bzw. Heckbrett, von unten ansenken (Senkkopf)'),
    (r'^Vorbohrung_Boden_', 'Vorbohrung für die Spax vom Boden. Beim Zusammenbau durch die Bohrung im Boden bohren'),
    (r'_Oeffnung$',       'Türöffnung'),
    (r'^Spulennut_',      'für die Napfspule'),
    (r'^Nut_.*_Dach$',    'für das Dach'),
    (r'^Nut_',            'für die Seitenwand'),
]


# Werte für Platzhalter {name} in festen Texten (ZWECK, Hinweise, Material, Schriftfeld),
# in main() aus dem Modell gesetzt (Rev. 42: Schraubenlängen und Material hängen an span_d)
TEXTWERTE = {}


def tw(text):
    """Text mit den Werten aus TEXTWERTE."""
    return text.format(**TEXTWERTE) if TEXTWERTE else text


def zweck_von(name):
    for muster, text in ZWECK:
        if re.search(muster, name):
            return tw(text)
    return name


# --- Blätter --------------------------------------------------------------------
# Teil, Stück, Ansicht (Zeichnungsachsen X und Y als Modellachse mit Vorzeichen),
# Beschriftung der Kanten, Hinweise. Modell: x = Länge (Tür vorn bei 0),
# y = Breite (+y = links), z = Höhe. Die Ansicht zeigt die Seite, zu der X × Y
# zeigt. Hinweise dürfen Funktionen (b, ev) -> Text sein.
# ohne: was auf diesem Blatt nur grau angedeutet wird, weil die Maße auf einem
# anderen Blatt desselben Teils stehen: 'hinten' = Bearbeitung der abgewandten
# Seite, 'durch' = durchgehende Bohrungen und Ausschnitte. zusatz=True: weitere
# Ansicht eines Teils, zählt in der Liste nicht als eigenes Teil.

BLAETTER_PC = [
    dict(teil='Dach', stueck=1, X='+x', Y='+y', massstab=MASSSTAB_LANG,
         blick='von oben (Außenseite)',
         kanten={'links': 'Vorderkante (Tür vorn)', 'rechts': 'Hinterkante (Tür hinten)'},
         hinweise=['Lochbild nicht symmetrisch: Vorn rechts (in der Ansicht unten links) fehlen Löcher, '
                   'dort sitzt die Kamerahaube. Vorderkante zur Tür vorn, Außenseite nach oben.',
                   'Steckt ringsum in Nuten, ohne Schrauben: vorn und hinten 6,5 mm tief im Stirn- und Heckbrett, '
                   'an den Seiten 15 mm unter den Dachleisten.']),
    dict(teil='Seitenwand_links', stueck=1, X='-x', Y='+z', massstab=MASSSTAB_LANG,
         blick='von außen (links neben der Falle stehend)',
         kanten={'rechts': 'Vorderkante (Tür vorn)', 'links': 'Hinterkante (Tür hinten)',
                 'oben': 'Oberkante (Oberholm)'},
         hinweise=['Spiegelbild der Seitenwand rechts. Bei beidseitig UV-geschützter Platte sind '
                   'beide gleich: dann 2 × dieses Blatt.',
                   'Steckt ringsum 6,5 mm tief in Nuten, keine Schraublöcher.']),
    dict(teil='Seitenwand_rechts', stueck=1, X='+x', Y='+z', massstab=MASSSTAB_LANG,
         blick='von außen (rechts neben der Falle stehend)',
         kanten={'links': 'Vorderkante (Tür vorn)', 'rechts': 'Hinterkante (Tür hinten)',
                 'oben': 'Oberkante (Oberholm)'},
         hinweise=['Spiegelbild der Seitenwand links.',
                   'Steckt ringsum 6,5 mm tief in Nuten, keine Schraublöcher.']),
    dict(teil='Tuer', gleich=['Tuer_hinten'], stueck=2, X='-y', Y='+z', massstab=MASSSTAB_TUER,
         titel='Tür (vorn und hinten)', blick='von außen',
         kanten={'unten': 'Unterkante: runden und entgraten'},
         hinweise=['Ohne Bohrungen bestellen, beide Türen gleich.',
                   'Höhe 236 +0/−1: Ist die Tür höher, rastet der Riegel nicht mehr über ihr ein.',
                   'Schutzfolie bis zum Einbau drauf lassen, die Tür gleitet im Schlitz der Führung.']),
]


def _lage_bretter(b, ev):
    """Wo Stirn- und Heckbrett auf dem Boden stehen (Boden-X ab Vorderkante)."""
    x0 = b.grund['Boden'][1][0][0]
    s, h = b.grund['Stirnbrett'][1][0], b.grund['Heckbrett'][1][0]
    return ('Stirnbrett steht von X {} bis {}, Heckbrett von X {} bis {} (anreißen). '
            'Davor bzw. dahinter stehen Führungen und Türen.'.format(
                z(s[0] - x0), z(s[1] - x0), z(h[0] - x0), z(h[1] - x0)))


def _boden_schrauben(b, ev):
    return ('Von unten je Seite eine Spax {} × {} (Senkkopf) in Stirn- und Heckbrett. '
            'Löcher A unten ansenken, die Vorbohrung beim Zusammenbau durch sie bohren.'.format(
                z(ev('spax_d')), z(ev('spax_l_boden'))))


def _holm_spiegel(anderer):
    def text(b, ev):
        return ('Spiegelbildlich zum {} Oberholm (seit Rev. 30, wegen der Spulennut): Die Spulennut liegt bei '
                'beiden {} mm hinter der Vorderkante.'.format(anderer, z(ev('ns_x'))))
    return text


_HOLM_NUTEN = ('Nut für die Seitenwand unten über die ganze Länge. Spulennut quer in der Unterseite, von der '
               'Innenkante bis zum Maß gestoppt (seit Rev. 36 18 mm breit: drei Gänge mit dem Fräser 6 mm '
               'nebeneinander), sie geht über der Seitenwandnut durch: darin steckt der obere Schenkel der '
               'Napfspule.')
_HOLM_OBEN = ('Oben liegen Dach und Dachleisten, die Leisten werden aufgeschraubt (ihre Löcher als Schablone). '
              'Vorn und hinten geht je eine Spax 4 × 50 in die Stirnseite: dort vorbohren.')


BLAETTER_SP = [
    dict(teil='Boden', stueck=1, X='+x', Y='+y', massstab=5,       # ab Rev. 23 breiter: 1:5
         blick='von oben', seiten={'vorn': 'oben', 'hinten': 'unten'},
         kanten={'links': 'Vorderkante (Tür vorn)', 'rechts': 'Hinterkante (Tür hinten)'},
         hinweise=[_lage_bretter,
                   _boden_schrauben,
                   'Spulennut: 3 Gänge Fräser 6. Kanten runden, Schnittkanten und Nuten versiegeln.']),
    dict(teil='Stirnbrett', stueck=1, X='+y', Y='+z', massstab=MASSSTAB_LANG,
         blick='von innen (Fallenraum)', seiten={'vorn': 'innen', 'hinten': 'außen'},
         kanten={'unten': 'Unterkante, steht auf dem Boden'},
         hinweise=['Symmetrisch. Nuten auf der Innenseite.',
                   'Außen werden die vorderen Führungsschienen angeschraubt. Die Schraublöcher '
                   'durch die Schienen bohren (Bohrplan docs/07).',
                   'Bohrungen E1 und E2 erst beim Zusammenbau bohren: die Riegelbohrung durch die '
                   'Stiftführung (Montage, Schritt 9), die Vorbohrungen durch die Löcher im Boden.']),
    dict(teil='Heckbrett', stueck=1, X='-y', Y='+z', massstab=MASSSTAB_LANG,
         blick='von innen (Fallenraum)', seiten={'vorn': 'innen', 'hinten': 'außen'},
         kanten={'unten': 'Unterkante, steht auf dem Boden'},
         hinweise=['Symmetrisch. Nuten auf der Innenseite, Sacklöcher von außen.',
                   'Außen werden die hinteren Führungsschienen angeschraubt. Die Schraublöcher '
                   'durch die Schienen bohren (Bohrplan docs/07).']),
    dict(teil='Oberholm_links', stueck=1, X='+x', Y='-y', massstab=MASSSTAB_LANG, titel='Oberholm links',
         blick='von unten', seiten={'vorn': 'unten', 'hinten': 'oben'},
         kanten={'unten': 'Außenkante', 'oben': 'Innenkante (zum Fallenraum)',
                 'links': 'Vorderkante (Stirnbrett)', 'rechts': 'Hinterkante (Heckbrett)'},
         hinweise=[_holm_spiegel('rechten'), _HOLM_NUTEN, _HOLM_OBEN]),
    dict(teil='Oberholm_rechts', stueck=1, X='-x', Y='+y', massstab=MASSSTAB_LANG, titel='Oberholm rechts',
         blick='von unten', seiten={'vorn': 'unten', 'hinten': 'oben'},
         kanten={'unten': 'Außenkante', 'oben': 'Innenkante (zum Fallenraum)',
                 'links': 'Hinterkante (Heckbrett)', 'rechts': 'Vorderkante (Stirnbrett)'},
         hinweise=[_holm_spiegel('linken'), _HOLM_NUTEN, _HOLM_OBEN]),
    dict(teil='Dachleiste_links_vorn', stueck=4, X='+x', Y='-y', massstab=2,
         gleich=[('Dachleiste_links_hinten', '+x', '-y'), ('Dachleiste_rechts_vorn', '-x', '+y'),
                 ('Dachleiste_rechts_hinten', '-x', '+y')],
         titel='Dachleiste (4 Stück)', blick='von unten', seiten={'vorn': 'unten', 'hinten': 'oben'},
         kanten={'unten': 'Außenkante', 'oben': 'Innenkante (über dem Dach)'},
         hinweise=['Alle vier gleich, Falz unten an der Innenkante über die ganze Länge.',
                   'Liegt außen bündig auf dem Oberholm, die Lippe über der Dachkante. Je Seite zwei Leisten '
                   'mit 15 mm Lücke vorn, dazwischen und hinten: dort läuft Regenwasser ab.',
                   'Löcher oben ansenken, Spax {spax_leiste} Edelstahl A2.']),
]


def _allgemein_sp(b, ev):
    return [
        'Birke-Multiplex {} mm (seit Rev. 42, bis Rev. 41 Spanplatte 19 mm). Schnittkanten, Nuten und '
        'Bohrungen versiegeln oder lackieren: an den Kanten zieht auch Multiplex Wasser.'.format(z(ev('span_d'))),
        'Maße in mm. Lage von Nuten, Ausschnitten und Bohrungen als Koordinaten ab dem Nullpunkt ⊕ '
        '(linke untere Ecke der Ansicht). Welche Seite die Ansicht zeigt, steht im Schriftfeld.',
        'Die Nuten für das Polycarbonat sind {} breit und {} tief. Die Nuten für die Seitenwände liegen in Boden, Stirnbrett, '
        'Heckbrett und Oberholm immer {} bis {} mm von der Außenkante: eine Anschlageinstellung für '
        'alle Teile, immer von der Außenkante aus fräsen.'.format(
            z(ev('pg_d + nut_spiel')), z(ev('nut_t')), z(ev('aussen_y - nut_y1')),
            z(ev('aussen_y - nut_y0'))),
        'Gestoppte Nuten (Oberfräse): Fräsermitte bis zum Maß fahren, das runde Ende liegt dahinter. '
        'Durchgehende Nuten gehen mit der Tischkreissäge.',
        'Dachleisten: Falz {} × {} durchgehend in der Unterseite an der Innenkante (Tischkreissäge mit zwei '
        'Schnitten oder Oberfräse mit Falzfräser). Er bildet mit dem Oberholm die Nut für das Dach.'.format(
            z(ev('dl_falz_y - dl_y0')), z(ev('dach_nut_z1 - innen_h'))),
        'Spulennuten für die Napfspule (seit Rev. 36 {} × {}): quer oben im Boden und unten in beiden '
        'Oberholmen, an derselben Stelle der Falle, unter bzw. über den Seitenwandnuten durch, außen gestoppt. '
        '{} Gänge mit dem Fräser {} nebeneinander, jeder endet rund. Darin steckt der Wickelrahmen.'.format(
            z(ev('bn_b')), z(ev('bn_t')), int(round(ev('bn_b') / ev('bn_fraeser'))), z(ev('bn_fraeser'))),
        'Zuschnitt ±0,5, Nutlage ±0,3. Die Seitenwände stecken ringsum in den Nuten, die Nuten '
        'aneinanderstoßender Teile müssen fluchten.',
        'Die Zeichnung ist nicht zum Abmessen gedacht, es gelten die Maßzahlen.',
    ]


ALLGEMEIN_PC = [
    'Polycarbonat massiv (keine Stegplatte), 4 mm, glasklar, UV-geschützt. Die Ansicht zeigt die '
    'Außenseite = UV-Schutzseite.',
    'Maße in mm. Lochmitten als Koordinaten ab dem Nullpunkt ⊕ (linke untere Ecke der Ansicht).',
    'Zuschnitt ±1, Lochlage ±0,5, Lochdurchmesser +0,3/−0. Alle Kanten und Bohrungen beidseitig '
    'entgraten, an Graten bleiben Krallen hängen.',
    'Die Zeichnung ist nicht zum Abmessen gedacht, es gelten die Maßzahlen. DXF 1:1 liegt bei.',
]

SAETZE = [
    dict(datei='Zuschnitt_Polycarbonat', blaetter=BLAETTER_PC, dxf=True,
         kopf='Kastenfalle · Zuschnitt Polycarbonat', fuellung='#eef6fb',
         material_kurz='Polycarbonat massiv, UV-geschützt',
         titel='Kastenfalle · Bestellung Polycarbonat-Zuschnitt',
         material_lang='Material: Polycarbonat massiv, 4 mm, glasklar, UV-geschützt (Außenseite = '
                       'Ansichtsseite der Zeichnungen)',
         spalte_bearbeitung=('Bohrungen je Stück', 70), einbau_in_liste=False,
         summe='Summe: {stueck} Platten, {flaeche:.2f} m², {loecher} Bohrungen',
         allgemein=lambda b, ev: ALLGEMEIN_PC,
         schriftfeld=['Bestellliste', 'Polycarbonat massiv 4 mm, UV-geschützt',
                      'Innenmaß der Falle {innen}', 'Maße in mm']),
    dict(datei='Zuschnitt_Holz', blaetter=BLAETTER_SP, dxf=False,
         kopf='Kastenfalle · Zuschnitt Holz', fuellung='#f4ead8',
         material_kurz='Birke-Multiplex',
         titel='Kastenfalle · Zuschnitt Holz (Birke-Multiplex)',
         material_lang='Material: Birke-Multiplex {span} mm (bis Rev. 41 Spanplatte 19 mm). Sägen und '
                       'fräsen selbst, Bearbeitung wie auf den Blättern.',
         spalte_bearbeitung=('Bearbeitung je Stück', 124), einbau_in_liste=True,
         summe='Summe: {stueck} Teile, {flaeche:.2f} m² ohne Verschnitt',
         allgemein=_allgemein_sp,
         schriftfeld=['Zuschnittliste', 'Birke-Multiplex {span} mm',
                      'Innenmaß der Falle {innen}', 'Maße in mm']),
]


# --- Fusion-Skript ohne Fusion laden --------------------------------------------

def skript_laden():
    if 'adsk' not in sys.modules:
        adsk = types.ModuleType('adsk')
        core = types.ModuleType('adsk.core')
        fusion = types.ModuleType('adsk.fusion')
        fusion.FeatureOperations = types.SimpleNamespace(
            NewBodyFeatureOperation='NEU', JoinFeatureOperation='DAZU',
            CutFeatureOperation='WEG')
        adsk.core, adsk.fusion = core, fusion
        sys.modules.update({'adsk': adsk, 'adsk.core': core, 'adsk.fusion': fusion})
    spec = importlib.util.spec_from_file_location('Kastenfalle', os.path.join(HIER, 'Kastenfalle.py'))
    kf = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kf)
    return kf


def auswerter(kf):
    """Ausdruck -> mm, mit allen Parametern des Skripts (Standardwerte)."""
    werte = {}

    def ev(ausdruck):
        return float(eval(re.sub(r'\bmm\b', '', ausdruck), {'__builtins__': {}}, werte))

    for eintrag in kf.PARAMETER:
        if eintrag[2] != 'mm':
            continue            # Winkel (Kamera) braucht der Zuschnitt nicht
        werte[eintrag[0]] = ev(eintrag[1])
    for name, ausdruck, _ in kf.ABGELEITET + kf.STELLUNG:
        werte[name] = ev(ausdruck)
    return ev


class Aufzeichner:
    """Ersetzt den Bauer des Fusion-Skripts: zeichnet je Teil den Grundkörper
    und alle Schnitte auf, Maße in mm."""

    def __init__(self, kf, ev):
        self.kf, self.ev = kf, ev
        self.grund = {}         # Teil -> ('quader', [(x0, x1), (y0, y1), (z0, z1)]) oder Zylinder
        self.schnitte = []      # (Name, [Teile], Form)

    def wert(self, ausdruck):
        return self.ev(ausdruck) / 10.0       # cm wie in Fusion

    def mm(self, ausdruck):
        return self.ev(ausdruck)

    def koerper(self, name):
        return types.SimpleNamespace(isLightBulbOn=True)

    def quader(self, name, x0, x1, y0, y1, z0, z1, op, koerper):
        form = ('quader', [(self.ev(x0), self.ev(x1)), (self.ev(y0), self.ev(y1)),
                           (self.ev(z0), self.ev(z1))])
        self._ablegen(name, form, op, koerper)

    def zylinder(self, name, cx, cy, d, z0, z1, op, koerper):
        form = ('zylinder', 'z', {'x': self.ev(cx), 'y': self.ev(cy)}, self.ev(d),
                (self.ev(z0), self.ev(z1)))
        self._ablegen(name, form, op, koerper)

    def zylinder_achse(self, name, achse, mitte, d, a0, a1, op, koerper,
                       d_innen=None, durch=False):
        bereich = (-1e9, 1e9) if durch else (self.ev(a0), self.ev(a1))
        mitte = {m: self.ev(a) for m, a in mitte.items()}
        if d_innen:
            form = ('ring', achse, mitte, self.ev(d), self.ev(d_innen), bereich)
        else:
            form = ('zylinder', achse, mitte, self.ev(d), bereich)
        self._ablegen(name, form, op, koerper)

    def loecher(self, name, achse, punkte, d, koerper):
        for p in punkte:
            form = ('zylinder', achse, {m: v * 10 for m, v in p.items()}, self.ev(d), (-1e9, 1e9))
            self._ablegen(name, form, self.kf.WEG, koerper)

    def _ablegen(self, name, form, op, koerper):
        ziele = [koerper] if isinstance(koerper, str) else list(koerper)
        if op == self.kf.NEU:
            self.grund[koerper] = form
        elif op == self.kf.WEG:
            self.schnitte.append((name, ziele, form))
        # DAZU betrifft keine Plattenteile


def modell_aufzeichnen(kf):
    ev = auswerter(kf)
    b = Aufzeichner(kf, ev)
    kf.geruest_bauen(b)
    kf.tuer_bauen(b)
    kf.riegel_bauen(b)
    kf.riegel_hinten_bauen(b)
    kf.lueftung_bauen(b)
    kf.lichtschranke_bauen(b)
    kf.verschraubung_bauen(b)
    kf.chipleser_referenz_bauen(b)
    return b, ev


# --- Platte in Zeichnungskoordinaten ----------------------------------------------

class Loch:
    def __init__(self, name, X, Y, d, tiefe=None, seite=None):
        self.name, self.X, self.Y, self.d = name, X, Y, d
        self.tiefe, self.seite = tiefe, seite        # tiefe None = durchgehend
        self.einbau = beim_einbau(name)
        self.zweck = zweck_von(name)


class Kantenloch:
    """Bohrung in eine Kante, liegt in der Plattenebene. achse: Richtung in der
    Zeichnung ('X' oder 'Y'), pos: Lage quer dazu, von/bis: Bereich entlang der
    Achse, kante: 'unten', 'oben', 'links', 'rechts', dicke_pos: Abstand der
    Achse von der Ansichtsseite."""

    def __init__(self, name, achse, pos, von, bis, d, kante, dicke_pos):
        self.name, self.achse, self.pos, self.von, self.bis, self.d = name, achse, pos, von, bis, d
        self.kante, self.dicke_pos = kante, dicke_pos
        self.tiefe = round(bis - von, 3)
        self.einbau = beim_einbau(name)
        self.zweck = zweck_von(name)


KANTE_TEXT = {'unten': 'die Unterkante', 'oben': 'die Oberkante', 'links': 'die linke Kante',
              'rechts': 'die rechte Kante'}


class Flaeche:
    """Ausschnitt (durch die ganze Dicke) oder Nut/Tasche (tiefe, seite)."""

    def __init__(self, name, X0, X1, Y0, Y1, tiefe, seite):
        self.name, self.X0, self.X1, self.Y0, self.Y1 = name, X0, X1, Y0, Y1
        self.tiefe, self.seite = tiefe, seite
        self.zweck = zweck_von(name)

    @property
    def art(self):
        if self.tiefe is None:
            return 'Ausschnitt'
        if self.name.startswith('Falz_'):
            return 'Falz'
        return 'Nut' if min(self.X1 - self.X0, self.Y1 - self.Y0) <= 20 else 'Tasche'


class Ringnut:
    """Kreisnut in einer Plattenfläche: Mitte, Ø außen und innen, Tiefe, Seite."""

    def __init__(self, name, X, Y, d_aussen, d_innen, tiefe, seite):
        self.name, self.X, self.Y = name, X, Y
        self.d_aussen, self.d_innen = d_aussen, d_innen
        self.d = (d_aussen + d_innen) / 2           # Nutmitte = Bahn der Fräsermitte
        self.breite = (d_aussen - d_innen) / 2
        self.tiefe, self.seite = tiefe, seite
        self.zweck = zweck_von(name)


ACHSE = {'x': 0, 'y': 1, 'z': 2}


def _vektor(a):
    v = [0, 0, 0]
    v[ACHSE[a[1]]] = 1 if a[0] == '+' else -1
    return v


def platte(b, teil, X, Y):
    """Größe (L, H, Dicke), Bohrungen, Flächen (Nuten, Ausschnitte),
    Kantenbohrungen und Kreisnuten eines Plattenteils in der Ansicht. X/Y:
    Zeichnungsachse als Modellachse mit Vorzeichen, z. B. '-x'. 'vorn' = Seite
    zum Betrachter."""
    art, box = b.grund[teil]
    assert art == 'quader', teil
    sx, ax = (1 if X[0] == '+' else -1), X[1]
    sy, ay = (1 if Y[0] == '+' else -1), Y[1]
    an = ({'x', 'y', 'z'} - {ax, ay}).pop()             # Plattennormale
    u, v = _vektor(X), _vektor(Y)
    n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]
    t0, t1 = box[ACHSE[an]]
    t_vorn = t1 if n[ACHSE[an]] > 0 else t0
    ox = min(sx * box[ACHSE[ax]][0], sx * box[ACHSE[ax]][1])
    oy = min(sy * box[ACHSE[ay]][0], sy * box[ACHSE[ay]][1])
    L = box[ACHSE[ax]][1] - box[ACHSE[ax]][0]
    H = box[ACHSE[ay]][1] - box[ACHSE[ay]][0]

    def seite(u0, u1):
        if abs(u0 - t_vorn) < 1e-6 or abs(u1 - t_vorn) < 1e-6:
            return 'vorn'
        if abs(u0 - (t0 + t1 - t_vorn)) < 1e-6 or abs(u1 - (t0 + t1 - t_vorn)) < 1e-6:
            return 'hinten'
        raise NotImplementedError('{}: Bearbeitung liegt innen in der Platte'.format(teil))

    loecher, flaechen, kanten, ringe = [], [], [], []
    for name, ziele, form in b.schnitte:
        if teil not in ziele or any(re.search(m, name) for m in OHNE_ZEICHNUNG):
            continue
        if form[0] == 'ring':
            _, a, mitte, da, di, (a0, a1) = form
            if a != an:
                raise NotImplementedError('{}: Kreisnut {} liegt nicht in der Plattenfläche'.format(teil, name))
            u0, u1 = max(a0, t0), min(a1, t1)
            if u1 - u0 <= 1e-6:
                continue
            x, y = sx * mitte[ax] - ox, sy * mitte[ay] - oy
            if not (da / 2 <= x <= L - da / 2 and da / 2 <= y <= H - da / 2):
                raise ValueError('{}: Kreisnut {} schneidet die Kante'.format(teil, name))
            if u0 <= t0 + 1e-6 and u1 >= t1 - 1e-6:
                raise ValueError('{}: Kreisnut {} geht durch die Platte'.format(teil, name))
            ringe.append(Ringnut(name, round(x, 3), round(y, 3), da, di, round(u1 - u0, 3),
                                 seite(u0, u1)))
            continue
        if form[0] == 'zylinder' and form[1] != an:
            # Bohrung in eine Kante, liegt in der Plattenebene
            _, a, mitte, d, (a0, a1) = form
            k = ACHSE[a]
            lo_a, hi_a = max(a0, box[k][0]), min(a1, box[k][1])
            if hi_a - lo_a <= 1e-6:
                continue
            if not (t0 + d / 2 - 1e-6 <= mitte[an] <= t1 - d / 2 + 1e-6):
                raise ValueError('{}: Kantenbohrung {} tritt aus der Fläche aus'.format(teil, name))
            if a == ay:
                von, bis = sorted((sy * lo_a - oy, sy * hi_a - oy))
                pos, gesamt, quer = sx * mitte[ax] - ox, H, L
                kante = 'unten' if von <= 1e-6 else ('oben' if bis >= H - 1e-6 else None)
            else:
                von, bis = sorted((sx * lo_a - ox, sx * hi_a - ox))
                pos, gesamt, quer = sy * mitte[ay] - oy, L, H
                kante = 'links' if von <= 1e-6 else ('rechts' if bis >= L - 1e-6 else None)
            if kante is None or not (d / 2 <= pos <= quer - d / 2):
                raise NotImplementedError('{}: Bohrung {} liegt nicht an einer Kante'.format(teil, name))
            kanten.append(Kantenloch(name, 'Y' if a == ay else 'X', round(pos, 3), round(von, 3),
                                     round(bis, 3), d, kante, round(abs(mitte[an] - t_vorn), 3)))
            continue
        if form[0] == 'zylinder':
            _, a, mitte, d, (a0, a1) = form
            u0, u1 = max(a0, t0), min(a1, t1)
            if u1 - u0 <= 1e-6:
                continue
            x, y = sx * mitte[ax] - ox, sy * mitte[ay] - oy
            if not (-d / 2 < x < L + d / 2 and -d / 2 < y < H + d / 2):
                continue
            if not (d / 2 <= x <= L - d / 2 and d / 2 <= y <= H - d / 2):
                raise ValueError('{}: Bohrung {} schneidet die Kante'.format(teil, name))
            durch = u0 <= t0 + 1e-6 and u1 >= t1 - 1e-6
            loecher.append(Loch(name, round(x, 3), round(y, 3), d,
                                None if durch else round(u1 - u0, 3),
                                None if durch else seite(u0, u1)))
        else:
            q = form[1]
            lo = [max(q[k][0], box[k][0]) for k in range(3)]
            hi = [min(q[k][1], box[k][1]) for k in range(3)]
            if any(hi[k] - lo[k] <= 1e-6 for k in range(3)):
                continue
            u0, u1 = lo[ACHSE[an]], hi[ACHSE[an]]
            durch = u0 <= t0 + 1e-6 and u1 >= t1 - 1e-6
            xs = sorted((sx * lo[ACHSE[ax]] - ox, sx * hi[ACHSE[ax]] - ox))
            ys = sorted((sy * lo[ACHSE[ay]] - oy, sy * hi[ACHSE[ay]] - oy))
            flaechen.append(Flaeche(name, round(xs[0], 3), round(xs[1], 3), round(ys[0], 3),
                                    round(ys[1], 3), None if durch else round(u1 - u0, 3),
                                    None if durch else seite(u0, u1)))
    flaechen.sort(key=lambda f: (f.tiefe is not None, f.Y0, f.X0))
    return L, H, t1 - t0, loecher, flaechen, kanten, ringe


def signatur(L, H, dicke, loecher, flaechen, kanten, ringe):
    """Was gefertigt wird, zum Vergleich gleicher Teile (ohne Bohrungen beim Einbau)."""
    return (round(L, 3), round(H, 3), round(dicke, 3),
            sorted((h.X, h.Y, h.d, h.tiefe, h.seite) for h in loecher if not h.einbau),
            sorted((f.X0, f.X1, f.Y0, f.Y1, f.tiefe, f.seite) for f in flaechen),
            sorted((k.achse, k.pos, k.von, k.bis, k.d, k.dicke_pos) for k in kanten if not k.einbau),
            sorted((r.X, r.Y, r.d_aussen, r.d_innen, r.tiefe, r.seite) for r in ringe))


def kanten_gruppen(kanten):
    g = {}
    for k in kanten:
        g.setdefault((k.d, k.tiefe, k.kante, k.dicke_pos, k.zweck, k.einbau), []).append(k)
    return sorted(g.values(), key=lambda l: (l[0].einbau, -len(l)))


def gruppen(loecher):
    """Bohrungen nach (Ø, Tiefe, Seite, Zweck, beim Einbau) gruppiert, größte Gruppe zuerst."""
    g = {}
    for h in loecher:
        g.setdefault((h.d, h.tiefe, h.seite, h.zweck, h.einbau), []).append(h)
    return sorted(g.values(), key=lambda l: (l[0].einbau, -len(l)))


# --- Zahlen und Texte ---------------------------------------------------------------

def z(v):
    """56.5 -> '56,5', 30.0 -> '30'."""
    s = '{:.2f}'.format(v + 0.0).rstrip('0').rstrip('.')
    return s.replace('.', ',').replace('-0', '0') if s != '-0' else '0'


def folge(werte):
    """Beschreibung einer Werteliste: gleichmäßig verteilt kompakt."""
    w = sorted(set(werte))
    if len(w) >= 4:
        t = w[1] - w[0]
        if all(abs((w[k + 1] - w[k]) - t) < 1e-6 for k in range(len(w) - 1)):
            return '{} bis {}, Teilung {} ({} ×)'.format(z(w[0]), z(w[-1]), z(t), len(w))
    if len(w) == 1:
        return z(w[0])
    return ', '.join(z(v) for v in w[:-1]) + ' und ' + z(w[-1])


def lage(loecher):
    xs, ys = {h.X for h in loecher}, {h.Y for h in loecher}
    # Raster, in dem höchstens wenige Löcher fehlen (Dach unter der Kamerahaube)
    fehlen = sorted({(x, y) for x in xs for y in ys} - {(h.X, h.Y) for h in loecher})
    if len(loecher) >= 4 and len(fehlen) <= 4 and 4 * len(fehlen) < len(loecher):
        text = 'X = {}; Y = {}'.format(folge(xs), folge(ys))
        if fehlen:
            text += '; ohne ' + ' und '.join('X {} | Y {}'.format(z(x), z(y)) for x, y in fehlen)
        return text
    teile = []
    for h in sorted(loecher, key=lambda h: (h.X, h.Y)):
        zusatz = ''
        m = re.match(r'Lichtschranke_(\w+)', h.name)
        if m:
            zusatz = ' (Lichtschranke {})'.format(
                {'T': 'T, Tür', 'A': 'A, Eingang', 'B': 'B, Napf'}.get(m.group(1), m.group(1)))
        teile.append('X {} | Y {}{}'.format(z(h.X), z(h.Y), zusatz))
    return '; '.join(teile)


def spanne(achse, a, b, gesamt):
    am_anfang, am_ende = a <= 1e-6, b >= gesamt - 1e-6
    if am_anfang and am_ende:
        return '{} durchgehend'.format(achse)
    if am_anfang:
        return '{} von der Kante bis {}'.format(achse, z(b))
    if am_ende:
        return '{} von {} bis zur Kante'.format(achse, z(a))
    return '{} {} bis {}'.format(achse, z(a), z(b))


def lage_flaeche(f, L, H):
    teile = [spanne('X', f.X0, f.X1, L), spanne('Y', f.Y0, f.Y1, H)]
    if f.tiefe is not None:
        # gestoppte Enden der Nut (Längsrichtung)
        if f.X1 - f.X0 >= f.Y1 - f.Y0:
            enden = (f.X0 > 1e-6) + (f.X1 < L - 1e-6)
        else:
            enden = (f.Y0 > 1e-6) + (f.Y1 < H - 1e-6)
        if enden:
            teile.append('{} gestoppt'.format('ein Ende' if enden == 1 else 'beide Enden'))
    return ', '.join(teile)


def textbreite(text, groesse):
    """Grobe Breite in mm für DejaVu Sans/Arial."""
    schmal = sum(1 for c in text if c in ',.;:|il1 ')
    return groesse * (0.6 * (len(text) - schmal) + 0.3 * schmal)


def umbrechen(text, breite, groesse):
    zeilen, zeile = [], ''
    for wort in text.split(' '):
        probe = (zeile + ' ' + wort).strip()
        if zeile and textbreite(probe, groesse) > breite:
            zeilen.append(zeile)
            zeile = wort
        else:
            zeile = probe
    if zeile:
        zeilen.append(zeile)
    return zeilen


def esc(t):
    return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


# --- SVG ------------------------------------------------------------------------

SCHRIFT = "font-family=\"DejaVu Sans, Arial, Helvetica, sans-serif\""
W, H_SEITE, RAND = 297.0, 210.0, 10.0
TH = 2.5            # Texthöhe Maßzahlen
FETT = 1.1          # fetter Text ist so viel breiter
DUENN, MITTEL, DICK = 0.18, 0.3, 0.5
SCHRIFTFELD_OBEN = H_SEITE - RAND - 38


class Svg:
    def __init__(self):
        self.t = []

    def linie(self, x0, y0, x1, y1, w=DUENN, farbe='#000', strich=None):
        s = ' stroke-dasharray="{}"'.format(strich) if strich else ''
        self.t.append('<line x1="{:.3f}" y1="{:.3f}" x2="{:.3f}" y2="{:.3f}" stroke="{}" '
                      'stroke-width="{}"{}/>'.format(x0, y0, x1, y1, farbe, w, s))

    def pfad(self, punkte, w=DUENN, farbe='#000', fuellung='none'):
        d = 'M' + ' L'.join('{:.3f} {:.3f}'.format(x, y) for x, y in punkte)
        self.t.append('<path d="{}" fill="{}" stroke="{}" stroke-width="{}"/>'.format(
            d, fuellung, farbe, w))

    def rechteck(self, x, y, b, h, w=DICK, fuellung='none', farbe='#000', strich=None):
        s = ' stroke-dasharray="{}"'.format(strich) if strich else ''
        rand = 'stroke="{}" stroke-width="{}"'.format(farbe, w) if w else 'stroke="none"'
        self.t.append('<rect x="{:.3f}" y="{:.3f}" width="{:.3f}" height="{:.3f}" fill="{}" '
                      '{}{}/>'.format(x, y, b, h, fuellung, rand, s))

    def kreis(self, x, y, r, w=MITTEL, fuellung='none', strich=None, farbe='#000'):
        s = ' stroke-dasharray="{}"'.format(strich) if strich else ''
        self.t.append('<circle cx="{:.3f}" cy="{:.3f}" r="{:.3f}" fill="{}" stroke="{}" '
                      'stroke-width="{}"{}/>'.format(x, y, r, fuellung, farbe, w, s))

    def text(self, x, y, text, groesse=TH, anker='start', drehung=0, fett=False, farbe='#000',
             kursiv=False):
        tr = ' transform="rotate({} {:.3f} {:.3f})"'.format(drehung, x, y) if drehung else ''
        st = (' font-weight="bold"' if fett else '') + (' font-style="italic"' if kursiv else '')
        self.t.append('<text x="{:.3f}" y="{:.3f}" font-size="{}" text-anchor="{}" fill="{}" {}{}{}>'
                      '{}</text>'.format(x, y, groesse, anker, farbe, SCHRIFT, st, tr, esc(text)))

    def pfeil(self, x, y, dx, dy):
        """Pfeilspitze bei (x, y), zeigt in Richtung (dx, dy)."""
        n = math.hypot(dx, dy)
        dx, dy = dx / n, dy / n
        l, b = 2.5, 0.45
        self.pfad([(x, y), (x - l * dx - b * dy, y - l * dy + b * dx),
                   (x - l * dx + b * dy, y - l * dy - b * dx), (x, y)], w=0.01, fuellung='#000')

    def svg(self):
        return ('<svg xmlns="http://www.w3.org/2000/svg" width="{0}mm" height="{1}mm" '
                'viewBox="0 0 {0} {1}">\n<rect width="{0}" height="{1}" fill="#fff"/>\n{2}\n</svg>'
                .format(W, H_SEITE, '\n'.join(self.t)))


def verteilen(soll, abstand):
    """Beschriftungen an den Sollpositionen, mindestens `abstand` auseinander
    und so nah wie möglich an ihrer Sollposition (Reihenfolge bleibt)."""
    bloecke = []                        # [Summe Soll, Anzahl]
    for p in soll:
        bloecke.append([p, 1])
        while len(bloecke) > 1:
            (sa, na), (sb, nb) = bloecke[-2], bloecke[-1]
            ende_a = sa / na + (na - 1) * abstand / 2
            anfang_b = sb / nb - (nb - 1) * abstand / 2
            if anfang_b - ende_a >= abstand - 1e-9:
                break
            bloecke[-2:] = [[sa + sb, na + nb]]
    lage_ = []
    for s, n in bloecke:
        m = s / n
        lage_ += [m + (k - (n - 1) / 2) * abstand for k in range(n)]
    return lage_


def ordinaten(svg, werte, seite, kante, zu_papier):
    """Koordinatenbemaßung: je Wert eine Hilfslinie vom Element über die Kante
    hinaus, Maßzahl am Ende. werte: Liste (Wert in mm, Startpunkt der
    Hilfslinie auf Papier, quer). seite: 'unten', 'oben', 'links', 'rechts'.
    kante: Papierkoordinate der Bauteilkante. Gibt die belegte Tiefe zurück."""
    werte = sorted(werte, key=lambda wr: zu_papier(wr[0]))      # nach Lage auf dem Papier
    soll = [zu_papier(w) for w, _ in werte]
    ziel = verteilen(soll, TH + 0.9)
    vz = 1 if seite in ('unten', 'rechts') else -1
    k1, k2, k3 = kante + vz * 2.0, kante + vz * 5.0, kante + vz * 6.5
    for (w, rand), p, q in zip(werte, soll, ziel):
        if seite in ('unten', 'oben'):
            svg.linie(p, rand + vz * 0.8, p, k1)
            svg.linie(p, k1, q, k2)
            svg.linie(q, k2, q, k3)
            svg.text(q + TH * 0.36, k3 + vz * 0.8, z(w), anker='end' if vz > 0 else 'start',
                     drehung=-90)
        else:
            svg.linie(rand + vz * 0.8, p, k1, p)
            svg.linie(k1, p, k2, q)
            svg.linie(k2, q, k3, q)
            svg.text(k3 + vz * 0.8, q + TH * 0.36, z(w), anker='start' if vz > 0 else 'end')
    breite = max([textbreite(z(w), TH) for w, _ in werte] + [0])
    return 6.5 + 0.8 + breite


def massketten_gesamt(svg, x0, y0, x1, y1, abstand, seite, text):
    """Gesamtmaß als klassische Maßlinie mit Pfeilen."""
    if seite == 'unten':
        y = y1 + abstand
        svg.linie(x0, y1 + 1, x0, y + 1.5)
        svg.linie(x1, y1 + 1, x1, y + 1.5)
        svg.linie(x0, y, x1, y)
        svg.pfeil(x0, y, -1, 0)
        svg.pfeil(x1, y, 1, 0)
        svg.text((x0 + x1) / 2, y - 0.8, text, anker='middle')
        return y
    x = x0 - abstand
    svg.linie(x0 - 1, y0, x - 1.5, y0)
    svg.linie(x0 - 1, y1, x - 1.5, y1)
    svg.linie(x, y0, x, y1)
    svg.pfeil(x, y0, 0, -1)
    svg.pfeil(x, y1, 0, 1)
    svg.text(x - 0.8, (y0 + y1) / 2, text, anker='middle', drehung=-90)
    return x


def schriftfeld(svg, zeilen, blatt, n_blatt):
    x0, y0, b, h = W - RAND - 112, SCHRIFTFELD_OBEN, 112, 38
    svg.rechteck(x0, y0, b, h, w=DICK)
    zh = h / 6
    for k in range(1, 6):
        svg.linie(x0, y0 + k * zh, x0 + b, y0 + k * zh, w=DUENN)
    for k, (text, fett) in enumerate(zeilen + [('Rev. {} · {} · Blatt {}/{}'.format(
            REVISION, datetime.date.today().strftime('%d.%m.%Y'), blatt, n_blatt), False)]):
        svg.text(x0 + 2, y0 + k * zh + zh * 0.68, text, groesse=3.0 if fett else 2.5, fett=fett)
    return x0, y0


def rahmen(svg):
    svg.rechteck(RAND, RAND, W - 2 * RAND, H_SEITE - 2 * RAND, w=DICK)


def lochstil(h, erste):
    """(Strichmuster, Füllung, Farbe, Strichstärke) einer Bohrung."""
    if h.einbau:
        return '0.8 0.5', 'none', '#666', DUENN
    if h.seite == 'hinten':
        return '1 0.6', 'none', '#000', MITTEL
    return None, '#fff' if erste else '#c8c8c8', '#000', MITTEL


def blatt_teil(satz, b, ev, cfg, blatt, n_blatt):
    L, H, dicke, loecher, flaechen, kanten, ringe = platte(b, cfg['teil'], cfg['X'], cfg['Y'])
    for anderes in cfg.get('gleich', []):
        teil2, X2, Y2 = (anderes, cfg['X'], cfg['Y']) if isinstance(anderes, str) else anderes
        if signatur(*platte(b, teil2, X2, Y2)) != signatur(L, H, dicke, loecher, flaechen, kanten, ringe):
            raise ValueError('{} und {} sind nicht gleich'.format(cfg['teil'], teil2))
    s = cfg['massstab']
    # Was dieses Blatt nur andeutet (cfg['ohne']): Die Maße stehen auf einem
    # anderen Blatt desselben Teils. Für die Liste zählt alles.
    alles = dict(loecher=loecher, flaechen=flaechen, ringe=ringe)
    ohne = set(cfg.get('ohne', ()))

    def angedeutet(e):
        return ((e.seite == 'hinten' and 'hinten' in ohne) or
                (e.tiefe is None and 'durch' in ohne))

    nur_angedeutet = [e for e in loecher + flaechen + ringe if angedeutet(e)]
    loecher = [h for h in loecher if not angedeutet(h)]
    flaechen = [f for f in flaechen if not angedeutet(f)]
    ringe = [r for r in ringe if not angedeutet(r)]
    gr = gruppen(loecher)
    bemasst = [g for g in gr if not g[0].einbau]
    seiten_text = cfg.get('seiten', {})

    # --- Koordinatenbemaßung in Modellmaßen sammeln: Seite -> {Wert: Start der Hilfslinie}.
    # Bohrungen: größte Gruppe unten und links, die übrigen oben und rechts.
    # Nuten und Ausschnitte: an die nähere Seite. Kein Wert doppelt.
    seiten = {'unten': {}, 'oben': {}, 'links': {}, 'rechts': {}}
    gegen = {'unten': 'oben', 'oben': 'unten', 'links': 'rechts', 'rechts': 'links'}

    def setzen(seite, wert, start):
        wert = round(wert, 3)
        if wert in seiten[gegen[seite]]:
            return
        d = seiten[seite]
        naeher = min if seite in ('unten', 'links') else max
        d[wert] = naeher(d[wert], start) if wert in d else start

    for k, g in enumerate(bemasst):
        for h in g:
            r = h.d / 2
            if k == 0:
                setzen('unten', h.X, h.Y - r)
                setzen('links', h.Y, h.X - r)
    vorher_u, vorher_l = set(seiten['unten']), set(seiten['links'])
    b_loecher = [h for g in bemasst[1:] for h in g]
    for h in b_loecher:
        r = h.d / 2
        if round(h.X, 3) not in vorher_u:
            setzen('oben', h.X, h.Y + r)
        if round(h.Y, 3) not in vorher_l:
            setzen('rechts', h.Y, h.X + r)

    def frei(h, richtung):
        """Läuft die Hilfslinie vom Loch zur Kante an keinem anderen Loch vorbei?"""
        for a in loecher:
            if a is h:
                continue
            luft = (a.d + h.d) / 2 + 2
            if richtung == 'oben' and abs(a.X - h.X) < luft and a.Y > h.Y:
                return False
            if richtung == 'rechts' and abs(a.Y - h.Y) < luft and a.X > h.X:
                return False
        return True

    ohne_x = [w for w in seiten['oben'] if not frei(max(
        (h for h in b_loecher if abs(h.X - w) < 1e-6), key=lambda h: h.Y), 'oben')]
    ohne_y = [w for w in seiten['rechts'] if not frei(max(
        (h for h in b_loecher if abs(h.Y - w) < 1e-6), key=lambda h: h.X), 'rechts')]
    if ohne_x or ohne_y:
        raise ValueError('{}: Hilfslinie kreuzt ein Loch bei X {} / Y {}'.format(
            cfg['teil'], ohne_x, ohne_y))

    kgr = kanten_gruppen(kanten)
    for g in kgr:
        for k in g:
            if not k.einbau:
                if k.achse == 'Y':
                    setzen(k.kante, k.pos, k.von if k.kante == 'unten' else k.bis)
                else:
                    setzen(k.kante, k.pos, k.von if k.kante == 'links' else k.bis)

    for f in flaechen:
        for wert in (f.X0, f.X1):
            if 1e-6 < wert < L - 1e-6:
                if (f.Y0 + f.Y1) / 2 <= H / 2:
                    setzen('unten', wert, f.Y0)
                else:
                    setzen('oben', wert, f.Y1)
        for wert in (f.Y0, f.Y1):
            if 1e-6 < wert < H - 1e-6:
                if (f.X0 + f.X1) / 2 <= L / 2:
                    setzen('links', wert, f.X0)
                else:
                    setzen('rechts', wert, f.X1)

    # Kreisnuten: Mitte an die nähere Seite
    for r in ringe:
        if r.Y <= H / 2 + 1e-6:
            setzen('unten', r.X, r.Y - r.d_aussen / 2)
        else:
            setzen('oben', r.X, r.Y + r.d_aussen / 2)
        if r.X <= L / 2 + 1e-6:
            setzen('links', r.Y, r.X - r.d_aussen / 2)
        else:
            setzen('rechts', r.Y, r.X + r.d_aussen / 2)

    svg = Svg()
    rahmen(svg)

    # Platzbedarf rund um das Teil (Papier-mm)
    rand_l = 5 + 9 + (17 if seiten['links'] else 0)
    rand_r = 5 + (17 if seiten['rechts'] else 3)
    rand_o = 6 + (17 if seiten['oben'] else 2)
    rand_u = 9 + 6 + (17 if seiten['unten'] else 0)
    pb, ph = L / s, H / s
    seitlich = ph > 100            # hohe Teile: Text rechts neben der Zeichnung
    if seitlich:
        x0 = RAND + 4 + rand_l
    else:
        bx0 = RAND + 2 + max(0, (W - 2 * RAND - 4 - (rand_l + pb + rand_r)) / 2)
        x0 = bx0 + rand_l
    y0 = RAND + 4 + rand_o
    x1, y1 = x0 + pb, y0 + ph
    P = lambda X, Y: (x0 + X / s, y1 - Y / s)

    # Bauteil
    svg.rechteck(x0, y0, pb, ph, w=DICK, fuellung=satz['fuellung'])

    # Ausschnitte und Nuten
    kennung_f = {}
    n_nut = n_aus = 0
    for f in flaechen:
        if f.art == 'Ausschnitt':
            n_aus += 1
            kennung_f[id(f)] = 'Ö' if sum(g.art == 'Ausschnitt' for g in flaechen) == 1 else 'Ö{}'.format(n_aus)
        else:
            n_nut += 1
            kennung_f[id(f)] = 'N{}'.format(n_nut)
    for f in flaechen:
        (fx0, fy1), (fx1, fy0) = P(f.X0, f.Y0), P(f.X1, f.Y1)
        if f.art == 'Ausschnitt':
            # weiß ausfüllen, an der Bauteilkante über die Kontur hinaus
            e = 0.6
            ax0 = fx0 - (e if f.X0 <= 1e-6 else 0)
            ax1 = fx1 + (e if f.X1 >= L - 1e-6 else 0)
            ay0 = fy0 - (e if f.Y1 >= H - 1e-6 else 0)
            ay1 = fy1 + (e if f.Y0 <= 1e-6 else 0)
            svg.rechteck(ax0, ay0, ax1 - ax0, ay1 - ay0, w=0, fuellung='#fff')
            if f.X0 > 1e-6:
                svg.linie(fx0, fy0, fx0, fy1, w=DICK)
            if f.X1 < L - 1e-6:
                svg.linie(fx1, fy0, fx1, fy1, w=DICK)
            if f.Y0 > 1e-6:
                svg.linie(fx0, fy1, fx1, fy1, w=DICK)
            if f.Y1 < H - 1e-6:
                svg.linie(fx0, fy0, fx1, fy0, w=DICK)
        elif f.seite == 'vorn':
            svg.rechteck(fx0, fy0, fx1 - fx0, fy1 - fy0, w=MITTEL, fuellung='#cfcfcf')
        else:
            svg.rechteck(fx0, fy0, fx1 - fx0, fy1 - fy0, w=MITTEL, strich='1 0.6')
        # Kennung
        kenn = kennung_f[id(f)]
        bw, bh = fx1 - fx0, fy1 - fy0
        if bw > 12 and bh > 6:
            svg.text((fx0 + fx1) / 2, (fy0 + fy1) / 2 + 1.1, kenn, groesse=3.0, fett=True,
                     anker='middle')
        elif bw < bh:
            links = (f.X0 + f.X1) / 2 > L / 2
            svg.text(fx0 - 0.8 if links else fx1 + 0.8, (fy0 + fy1) / 2 + 0.8, kenn, groesse=2.2,
                     fett=True, anker='end' if links else 'start')
        else:
            svg.text(fx0 + 0.35 * bw, fy0 - 0.8, kenn, groesse=2.2, fett=True, anker='middle')

    # Nur angedeutet: Bearbeitung, die auf einem anderen Blatt bemaßt ist
    grau = '#8a8a8a'
    for e in nur_angedeutet:
        if isinstance(e, Flaeche):
            (fx0, fy1), (fx1, fy0) = P(e.X0, e.Y0), P(e.X1, e.Y1)
            svg.rechteck(fx0, fy0, fx1 - fx0, fy1 - fy0, w=DUENN, farbe=grau, strich='0.8 0.5')
        elif isinstance(e, Ringnut):
            px, py = P(e.X, e.Y)
            for d in (e.d_aussen, e.d_innen):
                svg.kreis(px, py, d / 2 / s, w=DUENN, farbe=grau, strich='0.8 0.5')
        else:
            px, py = P(e.X, e.Y)
            svg.kreis(px, py, e.d / 2 / s, w=DUENN, farbe=grau)

    # Kreisnuten: Band, Mittellinien, Durchmesser der Nutmitte
    kennung_r = {id(r): 'K' if len(ringe) == 1 else 'K{}'.format(k + 1) for k, r in enumerate(ringe)}
    for r in ringe:
        px, py = P(r.X, r.Y)
        ra, ri, rm = r.d_aussen / 2 / s, r.d_innen / 2 / s, r.d / 2 / s
        strich = None
        if r.seite == 'vorn':
            svg.kreis(px, py, rm, w=ra - ri, farbe='#cfcfcf')
        else:
            strich = '1 0.6'
        svg.kreis(px, py, ra, w=DUENN, strich=strich)
        svg.kreis(px, py, ri, w=DUENN, strich=strich)
        c = ra + 2.5
        svg.linie(px - c, py, px + c, py, w=0.1, farbe='#555', strich='4 0.8 0.5 0.8')
        svg.linie(px, py - c, px, py + c, w=0.1, farbe='#555', strich='4 0.8 0.5 0.8')
        winkel = 35
        dx, dy = math.cos(math.radians(winkel)), -math.sin(math.radians(winkel))
        svg.linie(px - rm * dx, py - rm * dy, px + rm * dx, py + rm * dy)
        svg.pfeil(px + rm * dx, py + rm * dy, dx, dy)
        svg.pfeil(px - rm * dx, py - rm * dy, -dx, -dy)
        svg.text(px + 0.5 * rm * dx + 0.9 * dy, py + 0.5 * rm * dy - 0.9 * dx, 'Ø {}'.format(z(r.d)),
                 anker='middle', drehung=-winkel)
        svg.text(px - 0.72 * ra - 1.2, py - 0.72 * ra - 1.0, kennung_r[id(r)], groesse=3.0, fett=True,
                 anker='end')

    # Nullpunkt
    svg.kreis(x0, y1, 1.2, w=DUENN, fuellung='#fff')
    svg.linie(x0 - 1.2, y1, x0 + 1.2, y1)
    svg.linie(x0, y1 - 1.2, x0, y1 + 1.2)

    # Kennungen: Bohrungen und Kantenbohrungen A, B, ...; beim Einbau E (mehrere: E1, E2)
    kennung = {}
    alle_gruppen = gr + kgr
    einbau = [g for g in alle_gruppen if g[0].einbau]
    buchstabe = 0
    for g in alle_gruppen:
        if g[0].einbau:
            kennung[id(g)] = 'E' if len(einbau) == 1 else 'E{}'.format(einbau.index(g) + 1)
        else:
            kennung[id(g)] = chr(ord('A') + buchstabe)
            buchstabe += 1

    # Bohrungen
    for k, g in enumerate(gr):
        for h in g:
            px, py = P(h.X, h.Y)
            r = h.d / 2 / s
            strich, fuellung, farbe, w = lochstil(h, k == 0)
            svg.kreis(px, py, r, w=w, fuellung=fuellung, strich=strich, farbe=farbe)
            c = r + 0.9
            svg.linie(px - c, py, px + c, py, w=0.1, farbe='#555')
            svg.linie(px, py - c, px, py + c, w=0.1, farbe='#555')
            if k > 0 or h.einbau or h.tiefe is not None:
                svg.text(px + r + 0.4, py - r - 0.3, kennung[id(g)], groesse=2.2, fett=True,
                         farbe='#666' if h.einbau else '#000')

    # Kantenbohrungen: verdeckt (gestrichelt) mit Mittellinie
    for g in kgr:
        for kl in g:
            if kl.achse == 'Y':
                (px0, py1), (px1, py0) = P(kl.pos - kl.d / 2, kl.von), P(kl.pos + kl.d / 2, kl.bis)
                cx = (px0 + px1) / 2
                svg.linie(cx, py0 - 1.2, cx, py1 + 1.2, w=0.1, farbe='#555', strich='2 0.6 0.4 0.6')
            else:
                (px0, py1), (px1, py0) = P(kl.von, kl.pos - kl.d / 2), P(kl.bis, kl.pos + kl.d / 2)
                cy = (py0 + py1) / 2
                svg.linie(px0 - 1.2, cy, px1 + 1.2, cy, w=0.1, farbe='#555', strich='2 0.6 0.4 0.6')
            farbe = '#666' if kl.einbau else '#000'
            svg.rechteck(px0, py0, px1 - px0, py1 - py0, w=DUENN, strich='0.8 0.5', farbe=farbe)
            svg.text(px1 + 0.5, py0 + 0.6, kennung[id(g)], groesse=2.2, fett=True, farbe=farbe)

    # Koordinatenbemaßung zeichnen
    zx, zy = (lambda w: x0 + w / s), (lambda w: y1 - w / s)
    tief_u = tief_l = 0
    if seiten['unten']:
        tief_u = ordinaten(svg, [(w, zy(st)) for w, st in seiten['unten'].items()] + [(0.0, y1)],
                           'unten', y1, zx)
    if seiten['links']:
        tief_l = ordinaten(svg, [(w, zx(st)) for w, st in seiten['links'].items()] + [(0.0, x0)],
                           'links', x0, zy)
    if seiten['oben']:
        ordinaten(svg, [(w, zy(st)) for w, st in seiten['oben'].items()], 'oben', y0, zx)
    if seiten['rechts']:
        ordinaten(svg, [(w, zx(st)) for w, st in seiten['rechts'].items()], 'rechts', x1, zy)

    # Gesamtmaße
    yl = massketten_gesamt(svg, x0, y0, x1, y1, max(tief_u, 2) + 4, 'unten', z(L))
    xl = massketten_gesamt(svg, x0, y0, x1, y1, max(tief_l, 2) + 4, 'links', z(H))

    # Kanten beschriften
    beschriftung = cfg.get('kanten', {})
    if 'unten' in beschriftung:
        svg.text((x0 + x1) / 2, yl + 5, beschriftung['unten'], groesse=2.5, anker='middle', kursiv=True)
    if 'oben' in beschriftung:
        svg.text((x0 + x1) / 2, y0 - (rand_o - 3.5), beschriftung['oben'], groesse=2.5, anker='middle',
                 kursiv=True)
    if 'links' in beschriftung:
        svg.text(xl - 4.5, (y0 + y1) / 2, beschriftung['links'], groesse=2.5, anker='middle',
                 drehung=-90, kursiv=True)
    if 'rechts' in beschriftung:
        xr = x1 + rand_r - 2.5
        svg.text(xr, (y0 + y1) / 2, beschriftung['rechts'], groesse=2.5, anker='middle', drehung=90,
                 kursiv=True)

    # Bearbeitung und Hinweise unter oder neben der Zeichnung
    if seitlich:
        tx = x1 + rand_r + 8
        ty, tb = RAND + 12, W - RAND - 4 - tx
        ende = SCHRIFTFELD_OBEN - 3
    else:
        ty = max(yl + 10, y1 + 30)
        tx, tb = RAND + 3, W - 2 * RAND - 118
        ende = H_SEITE - RAND - 2
    if flaechen or ringe:
        kopf = 'Bearbeitung'
    else:
        kopf = 'Bohrungen (alle durchgehend)' if loecher else 'Bohrungen'
    svg.text(tx, ty, kopf, groesse=3.0, fett=True)
    ty += 5
    if not flaechen and not ringe and not kanten and not [h for h in loecher if not h.einbau]:
        svg.text(tx, ty, 'keine zu bestellen', groesse=2.5)
        ty += 4.5

    def zeilen_schreiben(zeilen, grau=False, fett_erste=True):
        nonlocal ty
        for k, zeile in enumerate(zeilen):
            svg.text(tx + 6, ty, zeile, groesse=2.5, fett=(k == 0 and fett_erste and not grau),
                     farbe='#666' if grau else '#000')
            ty += 3.8
        ty += 1.2

    for r in ringe:
        if r.seite == 'vorn':
            svg.kreis(tx + 2, ty - 0.9, 1.3, w=0.7, farbe='#cfcfcf')
        for radius in (0.95, 1.65):
            svg.kreis(tx + 2, ty - 0.9, radius, w=DUENN, strich=None if r.seite == 'vorn' else '0.6 0.4')
        kopf = '{}  Kreisnut Ø {} (Nutmitte), {} breit, {} tief, {}, {}'.format(
            kennung_r[id(r)], z(r.d), z(r.breite), z(r.tiefe), seiten_text.get(r.seite, r.seite), r.zweck)
        zeilen_schreiben(umbrechen(kopf, (tb - 8) / FETT, 2.5) + umbrechen(
            'Lage: Mitte X {} | Y {}. Fräszirkel: Radius {} bis Fräsermitte, Fräser Ø {}. Außen Ø {}, '
            'innen Ø {}, darüber bleiben {} mm stehen.'.format(
                z(r.X), z(r.Y), z(r.d / 2), z(r.breite), z(r.d_aussen), z(r.d_innen),
                z(dicke - r.tiefe)), tb - 8, 2.5))

    for f in flaechen:
        kenn = kennung_f[id(f)]
        if f.art == 'Ausschnitt':
            svg.rechteck(tx + 0.6, ty - 2.3, 2.8, 2.8, w=DICK, fuellung='#fff')
            kopf = '{}  Ausschnitt {} × {}, {}'.format(kenn, z(f.X1 - f.X0), z(f.Y1 - f.Y0), f.zweck)
        else:
            if f.seite == 'vorn':
                svg.rechteck(tx + 0.6, ty - 2.3, 2.8, 2.8, w=MITTEL, fuellung='#cfcfcf')
            else:
                svg.rechteck(tx + 0.6, ty - 2.3, 2.8, 2.8, w=MITTEL, strich='0.8 0.5')
            breite = min(f.X1 - f.X0, f.Y1 - f.Y0)
            kopf = '{}  {} {} breit, {} tief, {}, {}'.format(
                kenn, f.art, z(breite), z(f.tiefe), seiten_text.get(f.seite, f.seite), f.zweck)
        zeilen_schreiben(umbrechen(kopf, (tb - 8) / FETT, 2.5) +
                         umbrechen('Lage: ' + lage_flaeche(f, L, H), tb - 8, 2.5))

    for g in gr:
        h0 = g[0]
        kenn = kennung[id(g)]
        r = min(max(h0.d / 2 / s, 1.2), 1.8)
        strich, fuellung, farbe, w = lochstil(h0, g is gr[0])
        svg.kreis(tx + 2, ty - 0.9, r, w=w, fuellung=fuellung, strich=strich, farbe=farbe)
        if h0.tiefe is None:
            kopf = '{}  {} × Ø {}  {}'.format(kenn, len(g), z(h0.d), h0.zweck)
        else:
            kopf = '{}  {} × Ø {} × {} tief, von {}. {}'.format(
                kenn, len(g), z(h0.d), z(h0.tiefe), seiten_text.get(h0.seite, h0.seite), h0.zweck)
        zeilen = umbrechen(kopf, (tb - 8) / (1 if h0.einbau else FETT), 2.5)
        if h0.einbau:
            if abs(h0.X - L / 2) < 1e-6:
                zeilen += umbrechen('Lage: Mitte, {} mm über der Unterkante'.format(z(h0.Y)), tb - 8, 2.5)
            else:
                zeilen += umbrechen('Lage: X {} | Y {}'.format(z(h0.X), z(h0.Y)), tb - 8, 2.5)
        else:
            zeilen += umbrechen('Lage: ' + lage(g), tb - 8, 2.5)
        zeilen_schreiben(zeilen, grau=h0.einbau)

    for g in kgr:
        k0 = g[0]
        farbe = '#666' if k0.einbau else '#000'
        svg.rechteck(tx + 1.4, ty - 2.6, 1.2, 3.4, w=DUENN, strich='0.6 0.4', farbe=farbe)
        dicke_text = ('mittig in der Dicke' if abs(k0.dicke_pos - dicke / 2) < 1e-6
                      else '{} mm von der Ansichtsseite'.format(z(k0.dicke_pos)))
        kopf = '{}  {} × Ø {} × {} tief in {}, {}. {}'.format(
            kennung[id(g)], len(g), z(k0.d), z(k0.tiefe), KANTE_TEXT[k0.kante], dicke_text, k0.zweck)
        zeilen = umbrechen(kopf, (tb - 8) / FETT, 2.5)
        zeilen += umbrechen('Lage: {} = {}'.format('X' if k0.achse == 'Y' else 'Y',
                                                  folge([k.pos for k in g])), tb - 8, 2.5)
        zeilen_schreiben(zeilen, grau=k0.einbau)

    if nur_angedeutet and cfg.get('ohne_text'):
        svg.rechteck(tx + 0.6, ty - 2.3, 2.8, 2.8, w=DUENN, farbe=grau, strich='0.8 0.5')
        zeilen_schreiben(umbrechen(cfg['ohne_text'], tb - 8, 2.5), grau=True)

    ty += 1.5
    svg.text(tx, ty, 'Hinweise', groesse=3.0, fett=True)
    ty += 4.6
    for hinweis in cfg.get('hinweise', []):
        hinweis = hinweis(b, ev) if callable(hinweis) else tw(hinweis)
        for k, zeile in enumerate(umbrechen(hinweis, tb - 4, 2.5)):
            svg.text(tx + (0 if k == 0 else 2.5), ty, ('– ' if k == 0 else '') + zeile, groesse=2.5)
            ty += 3.6
    if ty > ende:
        raise ValueError('Blatt {}: Text läuft über den Rand ({:.0f} mm)'.format(cfg['teil'], ty))

    titel = cfg.get('titel', cfg['teil'].replace('_', ' '))
    schriftfeld(svg, [
        (satz['kopf'], True),
        ('Teil: {}   ·   Stück: {}'.format(titel, cfg['stueck']), True),
        ('{} × {} × {} mm, {}'.format(z(L), z(H), z(dicke), satz['material_kurz']), False),
        ('Ansicht {}, Maßstab 1:{} auf A4'.format(cfg['blick'], s) if len(cfg['blick']) < 30
         else 'Ansicht {}'.format(cfg['blick']), False),
        _zeile_masse(cfg, flaechen or ringe, s),
    ], blatt, n_blatt)
    return svg.svg(), dict(teil=cfg['teil'], titel=titel, stueck=cfg['stueck'], L=L, H=H, dicke=dicke,
                           loecher=alles['loecher'], flaechen=alles['flaechen'], ringe=alles['ringe'],
                           gruppen=gruppen(alles['loecher']), kanten_gruppen=kgr,
                           seiten=seiten_text, zusatz=cfg.get('zusatz', False))


def _zeile_masse(cfg, flaechen, s):
    text = 'Maße in mm, Lochmitten ab Nullpunkt ⊕' if not flaechen else 'Maße in mm ab Nullpunkt ⊕'
    if len(cfg['blick']) >= 30:
        text += ', 1:{} auf A4'.format(s)
    return (text, False)


def bearbeitung_kurz(satz, info):
    """Bearbeitung je Stück für die Übersicht."""
    texte = []
    for f in info['flaechen']:
        if f.art == 'Ausschnitt':
            texte.append('Ausschnitt {} × {}'.format(z(f.X1 - f.X0), z(f.Y1 - f.Y0)))
    for seite in ('vorn', 'hinten'):
        teile = ['Kreisnut Ø {}'.format(z(r.d)) for r in info['ringe'] if r.seite == seite]
        nuten = [f for f in info['flaechen'] if f.art not in ('Ausschnitt', 'Falz') and f.seite == seite]
        falze = [f for f in info['flaechen'] if f.art == 'Falz' and f.seite == seite]
        if nuten:
            teile.append('{} Nut{}'.format(len(nuten), 'en' if len(nuten) > 1 else ''))
        if falze:
            teile.append('{} Falz{}'.format(len(falze), 'e' if len(falze) > 1 else ''))
        if teile and seite == 'hinten':
            teile[0] = '{} {}'.format(info['seiten'].get('hinten', 'Rückseite'), teile[0])
        if teile:
            texte.append(' und '.join(teile))
    einbau = []
    for g in info['gruppen']:
        h = g[0]
        if h.einbau:
            einbau.append('{} × Ø {}'.format(len(g), z(h.d)))
        elif h.tiefe is None:
            texte.append('{} × Ø {}'.format(len(g), z(h.d)))
        else:
            texte.append('{} × Ø {} × {} tief'.format(len(g), z(h.d), z(h.tiefe)))
    for g in info['kanten_gruppen']:
        k = g[0]
        if k.einbau:
            einbau.append('{} × Ø {} in die Kante'.format(len(g), z(k.d)))
        else:
            texte.append('{} × Ø {} × {} in die Kante'.format(len(g), z(k.d), z(k.tiefe)))
    if einbau and satz['einbau_in_liste']:
        texte.append('beim Einbau ' + ', '.join(einbau))
    return ', '.join(texte) if texte else 'keine'


def blatt_uebersicht(satz, b, ev, infos, n_blatt):
    svg = Svg()
    rahmen(svg)
    x, y = RAND + 6, RAND + 14
    svg.text(x, y, satz['titel'], groesse=5.0, fett=True)
    y += 7
    svg.text(x, y, tw(satz['material_lang']), groesse=3.0)
    y += 10
    spalten = [('Pos.', 12), ('Teil', 46), ('Stück', 14), ('Maß (B × H × D)', 36),
               satz['spalte_bearbeitung'], ('Blatt', 13), ('Fläche', 18)]
    xs = [x]
    for _, b_ in spalten:
        xs.append(xs[-1] + b_)
    if xs[-1] > W - RAND - 2:
        raise ValueError('Übersicht zu breit')
    zh = 7.0
    svg.rechteck(x, y - 5, xs[-1] - x, zh, w=DUENN, fuellung='#e8e8e8')
    for (kopf, _), xx in zip(spalten, xs):
        svg.text(xx + 1.5, y, kopf, groesse=2.8, fett=True)
    flaeche = 0.0
    loecher_ges = 0
    teile = [(k, info) for k, info in enumerate(infos) if not info['zusatz']]
    for pos, (k, info) in enumerate(teile):
        y += zh
        bestellt = [h for h in info['loecher'] if not h.einbau]
        a = info['L'] * info['H'] / 1e6 * info['stueck']
        flaeche += a
        loecher_ges += len(bestellt) * info['stueck']
        blaetter = [k + 2] + [j + 2 for j, i2 in enumerate(infos)
                              if i2['zusatz'] and i2['teil'] == info['teil']]
        werte = [str(pos + 1), info['titel'], str(info['stueck']),
                 '{} × {} × {}'.format(z(info['L']), z(info['H']), z(info['dicke'])),
                 bearbeitung_kurz(satz, info), ', '.join(map(str, blaetter)),
                 '{:.3f} m²'.format(a).replace('.', ',')]
        svg.rechteck(x, y - 5, xs[-1] - x, zh, w=DUENN)
        for wert, xx, (_, breite) in zip(werte, xs, spalten):
            if textbreite(wert, 2.8) > breite - 2:
                raise ValueError('Übersicht: "{}" passt nicht in die Spalte'.format(wert))
            svg.text(xx + 1.5, y, wert, groesse=2.8)
    for xx in xs:
        svg.linie(xx, y - 5 - zh * len(teile), xx, y - 5 + zh, w=DUENN)
    y += zh
    stueck = sum(i['stueck'] for _, i in teile)
    svg.text(x + 1.5, y, satz['summe'].format(stueck=stueck, flaeche=flaeche, loecher=loecher_ges)
             .replace('.', ','), groesse=2.8, fett=True)
    y += 12
    svg.text(x, y, 'Für alle Teile', groesse=3.4, fett=True)
    y += 6
    for hinweis in satz['allgemein'](b, ev):
        for k, zeile in enumerate(umbrechen(hinweis, W - 2 * RAND - 20, 2.8)):
            svg.text(x + (0 if k == 0 else 3), y, ('– ' if k == 0 else '') + zeile, groesse=2.8)
            y += 4.4
    y += 2
    svg.text(x, y, 'Erzeugt aus cad/Kastenfalle/Kastenfalle.py (Rev. {}) mit zuschnitt.py. '
             'Nach Änderungen am Modell neu erzeugen.'.format(REVISION), groesse=2.4, farbe='#555')
    if y > SCHRIFTFELD_OBEN - 2:
        raise ValueError('Übersicht: Text läuft ins Schriftfeld ({:.1f} > {:.1f})'.format(y, SCHRIFTFELD_OBEN - 2))
    schriftfeld(svg, [(satz['kopf'], True), (satz['schriftfeld'][0], True)] +
                [(tw(t), False) for t in satz['schriftfeld'][1:]], 1, n_blatt)
    return svg.svg()


# --- DXF ------------------------------------------------------------------------

def dxf(pfad, L, H, loecher):
    """R12-DXF in mm: Kontur (Layer KONTUR) und bestellte Bohrungen (BOHRUNGEN)."""
    z_ = ['0', 'SECTION', '2', 'HEADER', '9', '$ACADVER', '1', 'AC1009',
          '9', '$INSUNITS', '70', '4', '0', 'ENDSEC', '0', 'SECTION', '2', 'ENTITIES']
    ecken = [(0, 0), (L, 0), (L, H), (0, H), (0, 0)]
    for (xa, ya), (xb, yb) in zip(ecken, ecken[1:]):
        z_ += ['0', 'LINE', '8', 'KONTUR', '10', '%.4f' % xa, '20', '%.4f' % ya, '30', '0',
               '11', '%.4f' % xb, '21', '%.4f' % yb, '31', '0']
    for h in loecher:
        if h.einbau:
            continue
        z_ += ['0', 'CIRCLE', '8', 'BOHRUNGEN', '10', '%.4f' % h.X, '20', '%.4f' % h.Y, '30', '0',
               '40', '%.4f' % (h.d / 2)]
    z_ += ['0', 'ENDSEC', '0', 'EOF']
    with open(pfad, 'w') as f:
        f.write('\n'.join(z_) + '\n')


# --- Ablauf ---------------------------------------------------------------------

REVISION = None


def satz_schreiben(satz, b, ev):
    n_blatt = len(satz['blaetter']) + 1
    seiten, infos = [], []
    for k, cfg in enumerate(satz['blaetter']):
        svg, info = blatt_teil(satz, b, ev, cfg, k + 2, n_blatt)
        seiten.append(svg)
        infos.append(info)
        if satz['dxf']:
            if info['flaechen'] or info['kanten_gruppen'] or info['ringe']:
                raise NotImplementedError('DXF nur für Platten mit Bohrungen')
            dxf(os.path.join(AUSGABE, cfg['teil'] + '.dxf'), info['L'], info['H'], info['loecher'])
    seiten.insert(0, blatt_uebersicht(satz, b, ev, infos, n_blatt))
    titel = satz['kopf'].replace(' · ', ' ')
    html = ['<!DOCTYPE html><html lang="de"><head><meta charset="utf-8">',
            '<title>{}</title>'.format(esc(titel)),
            '<style>@page { size: A4 landscape; margin: 0 } html, body { margin: 0; background: #888 }',
            '.seite { width: 297mm; height: 210mm; margin: 0 auto 8mm; background: #fff; '
            'page-break-after: always; break-after: page }',
            '.seite svg { display: block }',
            '@media print { body { background: #fff } .seite { margin: 0 } }</style></head><body>']
    for s in seiten:
        html.append('<div class="seite">{}</div>'.format(s))
    html.append('</body></html>')
    with open(os.path.join(AUSGABE, satz['datei'] + '.html'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(html))
    print(satz['titel'])
    for info in infos:
        if info['zusatz']:
            continue
        print('  {:30s} {} × {:>5} × {:>5} × {:>2}  {}'.format(
            info['titel'], info['stueck'], z(info['L']), z(info['H']), z(info['dicke']),
            bearbeitung_kurz(satz, info)))


def main():
    global REVISION
    kf = skript_laden()
    REVISION = kf.REVISION
    b, ev = modell_aufzeichnen(kf)
    TEXTWERTE.update(
        spax_leiste='4 × {}'.format(z(ev('spax_l_leiste'))), spax_fuss='4 × {}'.format(z(ev('spax_l_fuss'))),
        span=z(ev('span_d')),
        innen='{} × {} × {} mm'.format(z(ev('innen_l')), z(ev('innen_b')), z(ev('innen_h'))))
    os.makedirs(AUSGABE, exist_ok=True)
    for satz in SAETZE:
        satz_schreiben(satz, b, ev)
    print('->', AUSGABE)


if __name__ == '__main__':
    main()
