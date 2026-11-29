#!/usr/bin/env python3
"""Hält die Standardblöcke der Fusion-Skripte gleich und testet sie ohne Fusion.

Jedes Fusion-Skript unter cad/<Name>/<Name>.py enthält Blöcke, die so beginnen:

    # --- Materialien (Standardblock, in jedem Skript identisch) -----...

und mit der nächsten Zeile aus "# ----..." enden (zur Zeit Materialien und
Validierung). Sie sollen überall Zeichen für Zeichen gleich sein.

Aufruf:
    python3 cad/standardbloecke.py              prüft, ob alle Blöcke gleich sind,
                                                und testet sie mit nachgebautem Fusion
    python3 cad/standardbloecke.py --von cad/Napfstation/Napfstation.py
                                                übernimmt die Blöcke dieses Skripts in
                                                alle anderen, danach Prüfung und Test

Der Test baut die Teile der Fusion-API nach, die die Blöcke benutzen
(Materialbibliotheken, Materialien mit Dichte, Körper mit Masse und Volumen), und
spielt mehrere Fälle durch: englische und deutsche Bibliotheksnamen, eine fehlende
Bibliothek, ein Material ohne Dichte. Er prüft die Massen der Körper und dass
jedes Problem im Validierungsbericht mit "!" steht. Er ersetzt nicht den Lauf in
Fusion: Echte Namen und IDs der Bibliotheken zeigt erst der Bericht dort.

Rückgabe 1, wenn etwas nicht passt. Nur Python 3, keine Pakete.
"""
import glob
import os
import re
import sys
import types

CAD = os.path.dirname(os.path.abspath(__file__))
ANFANG = re.compile(r'^# --- (\w+) \(Standardblock, in jedem Skript identisch\) -+$')
ENDE = re.compile(r'^# -{20,}$')


# =============================================================================
# Blöcke finden, vergleichen, übernehmen
# =============================================================================

def skripte():
    """Alle Fusion-Skripte (cad/<Name>/<Name>.py) mit mindestens einem Standardblock."""
    pfade = []
    for p in sorted(glob.glob(os.path.join(CAD, '*', '*.py'))):
        if os.path.basename(p)[:-3] == os.path.basename(os.path.dirname(p)) and bloecke(lesen(p)):
            pfade.append(p)
    return pfade


def lesen(pfad):
    with open(pfad, encoding='utf-8') as f:
        return f.read()


def bloecke(text):
    """{Name: (erste Zeile, letzte Zeile + 1, Text)} der Standardblöcke, Zeilen ab 0."""
    zeilen = text.split('\n')
    gefunden, i = {}, 0
    while i < len(zeilen):
        m = ANFANG.match(zeilen[i])
        if m:
            j = i + 1
            while j < len(zeilen) and not ENDE.match(zeilen[j]):
                j += 1
            if j == len(zeilen):
                raise ValueError('Block {} ab Zeile {} ohne Ende'.format(m.group(1), i + 1))
            gefunden[m.group(1)] = (i, j + 1, '\n'.join(zeilen[i:j + 1]))
            i = j
        i += 1
    return gefunden


def uebernehmen(quelle):
    """Schreibt die Blöcke von `quelle` in alle anderen Skripte. Gibt Fehlerzeilen zurück."""
    vorlage = {n: b[2] for n, b in bloecke(lesen(quelle)).items()}
    fehler = []
    for pfad in skripte():
        if os.path.abspath(pfad) == os.path.abspath(quelle):
            continue
        text = lesen(pfad)
        alt = bloecke(text)
        zeilen = text.split('\n')
        # von hinten ersetzen, damit die Zeilennummern davor gültig bleiben
        for name, (a, e, inhalt) in sorted(alt.items(), key=lambda x: -x[1][0]):
            if name in vorlage and inhalt != vorlage[name]:
                zeilen[a:e] = vorlage[name].split('\n')
        fehlt = sorted(set(vorlage) - set(alt))
        if fehlt:
            fehler.append('{}: Block {} fehlt, bitte von Hand einfügen'.format(kurz(pfad), ', '.join(fehlt)))
        neu = '\n'.join(zeilen)
        if neu != text:
            with open(pfad, 'w', encoding='utf-8') as f:
                f.write(neu)
            print('übernommen:', kurz(pfad))
    return fehler


def vergleichen():
    """Fehlerzeilen, wenn ein Block nicht in allen Skripten gleich ist."""
    pfade = skripte()
    alle = {p: {n: b[2] for n, b in bloecke(lesen(p)).items()} for p in pfade}
    fehler = []
    for name in sorted(set(n for b in alle.values() for n in b)):
        fassungen = {}
        for p in pfade:
            fassungen.setdefault(alle[p].get(name), []).append(kurz(p))
        if len(fassungen) > 1:
            fehler.append('Block {} ist nicht überall gleich:'.format(name))
            for inhalt, wo in fassungen.items():
                fehler.append('  {} Fassung in: {}'.format('keine' if inhalt is None else '{} Zeilen,'.format(
                    inhalt.count('\n') + 1), ', '.join(wo)))
    for p in pfade:
        rest = re.findall(r'\bEIGENE_MATERIALIEN\b', lesen(p))
        if rest:
            fehler.append('{}: EIGENE_MATERIALIEN gibt es nicht mehr, Materialien stehen in MATERIALIEN'.format(kurz(p)))
    return fehler


def kurz(pfad):
    return os.path.relpath(pfad, os.path.dirname(CAD))


# =============================================================================
# Nachgebautes Fusion (nur, was die Blöcke benutzen)
# =============================================================================

class Sammlung:
    def __init__(self, elemente=(), fehler_bei_name=False):
        self.elemente = elemente if isinstance(elemente, list) else list(elemente)   # Liste wird geteilt
        self.fehler_bei_name = fehler_bei_name

    @property
    def count(self):
        return len(self.elemente)

    def item(self, i):
        return self.elemente[i]

    def itemByName(self, name):
        for e in self.elemente:
            if e.name == name:
                return e
        if self.fehler_bei_name:            # manche Fusion-Fassungen werfen statt None
            raise RuntimeError('item not found')
        return None

    def itemById(self, id_):
        for e in self.elemente:
            if e.id == id_:
                return e
        return None


class Eigenschaft:
    """FloatProperty. Der Wert steht in `units`, wie in Fusion nicht unbedingt g/cm³."""
    FAKTOR = {'g/cm^3': 1e-3, 'kg/m^3': 1e-6, 'kg/cm^3': 1.0}     # -> kg/cm³

    def __init__(self, id_, name, value, units):
        self.id, self.name, self.value, self.units = id_, name, value, units

    def kg_cm3(self):
        return self.value * self.FAKTOR[self.units]


class Material:
    def __init__(self, name, eigenschaften):
        self.name, self.id = name, 'Mat-' + name
        self.materialProperties = Sammlung(eigenschaften)

    def kopie(self, name):
        return Material(name, [Eigenschaft(p.id, p.name, p.value, p.units) for p in self.materialProperties.elemente])

    def dichte(self):
        """kg/cm³ wie in Fusion: aus der Dichte-Eigenschaft, ohne sie Stahl (Fusion-Standard)."""
        for p in self.materialProperties.elemente:
            if 'density' in p.id.lower():
                return p.kg_cm3()
        return 7.85e-3


class Bibliothek:
    def __init__(self, name, materialien, nativ=True):
        self.name, self.isNative = name, nativ
        self.materials = Sammlung(materialien)


class DesignMaterialien(Sammlung):
    def addByCopy(self, mat, name):
        neu = mat.kopie(name)
        self.elemente.append(neu)
        return neu


class Punkt:
    def __init__(self, x, y, z):
        self.x, self.y, self.z = x, y, z


class Koerper:
    def __init__(self, name, volumen_cm3, material):
        self.name, self.volumen, self.material = name, volumen_cm3, material
        self.isLightBulbOn = True
        self.boundingBox = types.SimpleNamespace(minPoint=Punkt(0, 0, 0), maxPoint=Punkt(1, 1, 1))

    @property
    def physicalProperties(self):       # Masse in kg, Volumen in cm³ (wie in der API)
        return types.SimpleNamespace(mass=self.volumen * self.material.dichte(), volume=self.volumen)


class Fusion:
    """Ein Fall: Bibliotheken, Standardmaterial des Designs und die Körper."""

    def __init__(self, bibliotheken, standard, fehler_bei_name=False):
        if isinstance(bibliotheken, Exception):
            fehler = bibliotheken

            class Kaputt:
                @property
                def materialLibraries(self):
                    raise fehler
            self.app = Kaputt()
        else:
            self.app = types.SimpleNamespace(materialLibraries=Sammlung(bibliotheken))
        self.standard = standard
        self.koerper = []
        mats = DesignMaterialien([standard], fehler_bei_name)
        komp = types.SimpleNamespace(name='Root', bRepBodies=Sammlung(self.koerper))
        self.design = types.SimpleNamespace(materials=mats, allComponents=Sammlung([komp]))
        self.meldungen = []
        self.ui = types.SimpleNamespace(messageBox=lambda text, titel='': self.meldungen.append(text))

    def koerper_neu(self, name, volumen):
        k = Koerper(name, volumen, self.standard)
        self.koerper.append(k)
        return k


def dichte(id_='structural_Density', name='Density', wert=1.06, units='g/cm^3'):
    return Eigenschaft(id_, name, wert * {'g/cm^3': 1.0, 'kg/m^3': 1000.0}[units], units)


def mat(name, d, units='g/cm^3', dichte_name='Density', dichte_id='structural_Density'):
    return Material(name, [Eigenschaft('structural_YoungModulus', 'Young', 2e9, 'Pa'),
                           dichte(dichte_id, dichte_name, d, units)])


def bibliothek_englisch():
    return [Bibliothek('Fusion Material Library', [
                mat('PC/ABS', 1.15, 'kg/m^3'), mat('ABS Plastic', 1.06, 'kg/m^3'), mat('Acrylic', 1.19, 'kg/m^3'),
                mat('Copper Alloy', 8.5, 'kg/m^3'), mat('Copper', 8.93, 'kg/m^3'), mat('Steel', 7.85, 'kg/m^3'),
                mat('Aluminum 6061', 2.70, 'kg/m^3'), mat('Glass', 2.5, 'kg/m^3')]),     # ohne Ceramic
            Bibliothek('Fusion Appearance Library', []),
            Bibliothek('Eigene', [mat('ABS', 0.5)], nativ=False)]                       # darf nicht gewinnen


def bibliothek_deutsch():
    d = dict(units='g/cm^3', dichte_name='Dichte')
    return [Bibliothek('Fusion-Materialbibliothek', [
        mat('ABS-Kunststoff', 1.05, **d), mat('Kupfer', 8.93, **d), mat('Keramik', 3.9, **d),
        mat('Stahl', 7.85, **d), mat('Aluminium 6061', 2.70, **d), mat('Glas', 2.5, **d)])]


# Körper wie in den Skripten: Name, Volumen cm³, Material laut MATERIAL_PRAEFIX
KOERPER = [('Seitenwand_links', 360.0, 'PETG'), ('Sockel_ring', 200.0, 'PLA'),
           ('REF_ESP32', 27.5, 'ABS Plastic'), ('REF_Antenne', 1.02, 'Copper'),
           ('REF_Napf', 80.0, 'Ceramic'), ('REF_Chip', 0.04, 'Glass'), ('Riegelstift', 5.0, 'Steel'),
           ('REF_Napf_Alu', 40.0, 'Aluminum 6061'), ('Dach', 1000.0, 'Polycarbonat'),
           ('Boden', 2000.0, 'Spanplatte')]


def block_laden(pfad):
    """Führt nur die Standardblöcke eines Skripts aus, mit nachgebautem adsk."""
    adsk = types.ModuleType('adsk')
    adsk.core = types.SimpleNamespace(FloatProperty=types.SimpleNamespace(cast=lambda x: x))
    ns = {'adsk': adsk, 'SKRIPT_NAME': 'Test', 'REVISION': 0, '__name__': 'block'}
    for name, (_, _, inhalt) in bloecke(lesen(pfad)).items():
        exec(compile(inhalt, '{} [{}]'.format(kurz(pfad), name), 'exec'), ns)
    return ns


def fall(ns, fusion, koerper=KOERPER, ohne=()):
    """Weist allen Körpern ihr Material zu (außer `ohne`), gibt (Massen in g, Bericht) zurück."""
    for name, vol, m in koerper:
        k = fusion.koerper_neu(name, vol)
        if name not in ohne:
            ns['material_zuweisen'](fusion.app, fusion.design, k, m)
    ns['validierungs_bericht'](fusion.app, fusion.design, fusion.ui, hinweise=['Hinweis aus dem Skript'])
    massen = {k.name: k.physicalProperties.mass * 1000 for k in fusion.koerper}
    return massen, (fusion.meldungen[0] if fusion.meldungen else '')


def testen(pfad):
    """Fehlerzeilen für die Blöcke eines Skripts."""
    fehler = []
    ns = block_laden(pfad)
    for name in ('material_zuweisen', 'validierungs_bericht', 'MATERIALIEN'):
        if name not in ns:
            return ['{} fehlt im Standardblock'.format(name)]
    tabelle = ns['MATERIALIEN']

    def soll(name):
        vol, m = [(v, m) for n, v, m in KOERPER if n == name][0]
        return vol * tabelle[m][0]

    def pruefe(fallname, massen, bericht, ausnahmen=(), warnungen=(), keine_warnung=False):
        if not bericht:
            fehler.append('{}: kein Validierungsbericht'.format(fallname))
            return
        for name, _, _ in KOERPER:
            if name in ausnahmen:
                continue
            if abs(massen[name] / soll(name) - 1) > 0.01:
                fehler.append('{}: {} wiegt {:.2f} g statt {:.2f} g'.format(fallname, name, massen[name], soll(name)))
        kopf = bericht.split('\n\n')[1] if '\n\n' in bericht else ''
        for w in warnungen:
            if w not in bericht:
                fehler.append('{}: im Bericht fehlt "{}"'.format(fallname, w))
        if keine_warnung and '!' in bericht:
            fehler.append('{}: unerwartete Warnung im Bericht:\n{}'.format(fallname, bericht))
        if warnungen and '!' in ''.join(warnungen) and not kopf.startswith('!'):
            fehler.append('{}: Warnungen stehen nicht oben im Bericht:\n{}'.format(fallname, bericht))
        if 'Hinweis aus dem Skript' not in bericht:
            fehler.append('{}: Hinweise des Skripts fehlen im Bericht'.format(fallname))

    # 1) englische Bibliothek, Dichte in kg/m³, Ceramic fehlt -> Kopie von ABS, Masse stimmt
    f = Fusion(bibliothek_englisch(), mat('Steel', 7.85, 'kg/m^3'))
    massen, bericht = fall(ns, f)
    pruefe('englisch', massen, bericht, warnungen=['Ceramic nicht in der Bibliothek', "'ABS Plastic' aus",
                                                   "Copper = 'Copper' aus", 'PETG 1.27 g/cm³'])
    if '!' in bericht:
        fehler.append('englisch: unerwartete Warnung im Bericht:\n' + bericht)

    # 2) deutsche Oberfläche: Namen und Dichte-Eigenschaft übersetzt, Fusion wirft bei unbekanntem Namen
    f = Fusion(bibliothek_deutsch(), mat('Stahl', 7.85, dichte_name='Dichte'), fehler_bei_name=True)
    massen, bericht = fall(ns, f)
    pruefe('deutsch', massen, bericht, keine_warnung=True,
           warnungen=["Kopie von 'ABS-Kunststoff'", "Copper = 'Kupfer'", 'Dichte 3.90 -> 2.40'])

    # 3) Bibliotheken leer: alles als Kopie des Fusion-Standards, Masse stimmt trotzdem, Warnung oben
    f = Fusion([], mat('Steel', 7.85))
    massen, bericht = fall(ns, f)
    pruefe('ohne Bibliothek', massen, bericht, warnungen=['! ABS Plastic nicht in der Bibliothek gefunden'])

    # 4) materialLibraries wirft: wie 3)
    f = Fusion(RuntimeError('kaputt'), mat('Steel', 7.85))
    massen, bericht = fall(ns, f)
    pruefe('Bibliothek wirft', massen, bericht, warnungen=['materialLibraries nicht lesbar: kaputt'])

    # 5) Dichte-Eigenschaft mit anderer ID: wird über den Namen gefunden
    f = Fusion([Bibliothek('Lib', [mat('ABS Plastic', 1.06, dichte_id='physmat_Density')])],
               mat('Steel', 7.85, dichte_id='physmat_Density'))
    massen, bericht = fall(ns, f, koerper=KOERPER[:2])
    if abs(massen['Seitenwand_links'] / soll('Seitenwand_links') - 1) > 0.01:
        fehler.append('andere Dichte-ID: Seitenwand_links wiegt {:.1f} g'.format(massen['Seitenwand_links']))

    # 6) Material ohne Dichte: Masse falsch, das muss oben im Bericht stehen
    ohne_dichte = Material('ABS Plastic', [Eigenschaft('structural_YoungModulus', 'Young', 2e9, 'Pa')])
    f = Fusion([Bibliothek('Lib', [ohne_dichte])], mat('Steel', 7.85))
    massen, bericht = fall(ns, f, koerper=KOERPER[:1])
    for w in ('! PETG: Dichte nicht einstellbar', '! 1 Körper mit falscher Dichte', 'Seitenwand_links: Dichte 7.85'):
        if w not in bericht:
            fehler.append('ohne Dichte: im Bericht fehlt "{}":\n{}'.format(w, bericht))

    # 7) Körper ohne Zuweisung und unbekanntes Material: beides als Warnung
    f = Fusion(bibliothek_englisch(), mat('Steel', 7.85, 'kg/m^3'))
    massen, bericht = fall(ns, f, koerper=KOERPER[:2] + [('Holz', 10.0, 'Birke')], ohne=('Sockel_ring',))
    for w in ('! Birke: weder in MATERIALIEN noch in der Bibliothek', 'Sockel_ring: kein Material zugewiesen',
              'Holz: kein Material zugewiesen'):
        if w not in bericht:
            fehler.append('ohne Zuweisung: im Bericht fehlt "{}":\n{}'.format(w, bericht))

    # 8) zweiter Lauf beginnt frisch (keine Warnungen aus Lauf 7)
    f = Fusion(bibliothek_deutsch(), mat('Stahl', 7.85, dichte_name='Dichte'))
    massen, bericht = fall(ns, f)
    if 'Birke' in bericht or '!' in bericht:
        fehler.append('zweiter Lauf: Reste aus dem Lauf davor:\n' + bericht)
    return fehler


def main(argv):
    fehler = []
    if '--von' in argv:
        quelle = os.path.abspath(argv[argv.index('--von') + 1])
        fehler += uebernehmen(quelle)
    pfade = skripte()
    fehler += vergleichen()
    getestet = set()
    for p in pfade:
        inhalt = tuple(b[2] for _, b in sorted(bloecke(lesen(p)).items()))
        if inhalt in getestet:
            continue
        getestet.add(inhalt)
        fehler += ['{}: {}'.format(kurz(p), z) for z in testen(p)]
    print('{} Skripte: {}'.format(len(pfade), ', '.join(kurz(p) for p in pfade)))
    if fehler:
        print('\n'.join(fehler))
        print('Prüfung NICHT bestanden')
        return 1
    print('Standardblöcke gleich, Test mit nachgebautem Fusion bestanden ({} Fassung{}).'.format(
        len(getestet), '' if len(getestet) == 1 else 'en'))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
