#!/usr/bin/env python3
"""Trockenlauf von ChipLeser_Fraestest.py gegen eine Attrappe der Fusion-API.

pruefen.py ersetzt den Bauer des Skripts durch einen Aufzeichner und prüft die
Maße. Der Teil des Skripts, der mit Fusion spricht (Skizzen, Bemaßungen,
Extrusionen, Drehteil, Material, Bericht), läuft dabei nicht. Dieser Trockenlauf
führt run() vollständig aus, gegen eine Attrappe von adsk.core und adsk.fusion,
die nur die Aufrufe kennt, die das Skript braucht. Er findet:

  - Tippfehler und falsche Aufrufe im Fusion-Teil (unbekanntes Attribut,
    falsche Zahl der Argumente)
  - Ausdrücke, die Fusion nicht auswerten könnte (unbekannter Parameter)
  - Skizzen mit der falschen Zahl von Profilen
  - Abweichungen zwischen der Geometrie, die der Fusion-Teil erzeugt, und dem
    Modell aus pruefen.py: Jede Extrusion wird aus Skizze, Startversatz und
    Tiefe in Modellkoordinaten zurückgerechnet und verglichen. Das läuft mit
    beiden möglichen Lagen der XZ-Skizze (Normale +y oder -y).
  - Körper ohne Material, mit einem Material, das nicht in MATERIALIEN steht,
    oder mit einer anderen Dichte als dort, und jede Zeile mit "!" im
    Validierungsbericht (bis auf die festen Hinweise aus pruefen.py)

Die Attrappe ersetzt keinen Lauf in Fusion: Sie bildet ab, wie die API laut
Dokumentation arbeitet, nicht mehr. Die Bibliothek der Attrappe ist englisch
und vollständig. Andere Fälle (deutsche Namen, fehlende Bibliothek, Material
ohne Dichte) testet cad/standardbloecke.py am Materialblock selbst.

Aufruf:  python3 trockenlauf.py        (nur Python 3, keine Pakete)
"""
import importlib.util
import math
import os
import re
import sys
import types

import pruefen

EPS = 1e-6
STAHL = 7.85        # g/cm³, Fusion-Standard für Körper ohne Material


class Punkt:
    def __init__(self, x, y, z=0.0):
        self.x, self.y, self.z = float(x), float(y), float(z)


class Wert:
    """ValueInput: Ausdruck (Text) oder Zahl in cm."""

    def __init__(self, ausdruck=None, zahl=None):
        self.ausdruck, self.zahl = ausdruck, zahl


class Liste:
    """Sammlung der API: count, item(i), itemByName(name)."""

    def __init__(self, eintraege=None):
        self.e = list(eintraege or [])

    @property
    def count(self):
        return len(self.e)

    def item(self, i):
        return self.e[i]

    def itemByName(self, name):
        return next((x for x in self.e if x.name == name), None)

    def itemById(self, id_):
        return next((x for x in self.e if x.id == id_), None)


class Material:
    """Material mit Dichte-Eigenschaft wie in der Fusion-Bibliothek (Wert in kg/m³).
    Der Materialblock kennt die Einheit nicht, er misst die Dichte am Körper nach."""

    def __init__(self, name, dichte=1.06, eigenschaften=None):
        self.name, self.id = name, 'Mat-' + name
        self.materialProperties = Liste(eigenschaften or [types.SimpleNamespace(
            id='structural_Density', name='Density', value=dichte * 1000.0, units='kg/m^3')])

    def kopie(self, name):
        """addByCopy: eigene Eigenschaften, die Bibliothek bleibt unverändert."""
        return Material(name, eigenschaften=[types.SimpleNamespace(**vars(p))
                                             for p in self.materialProperties.e])

    def dichte(self):
        """g/cm³ aus der Dichte-Eigenschaft."""
        return self.materialProperties.itemById('structural_Density').value / 1000.0


class Koerper:
    VOLUMEN = 10.0      # cm³, gleich für alle Körper (die Masse zählt hier nur über die Dichte)

    def __init__(self, name):
        self.name, self.isLightBulbOn, self.material = name, True, None
        self.opacity, self.appearance = 1.0, None
        self.boundingBox = types.SimpleNamespace(minPoint=Punkt(0, 0, 0), maxPoint=Punkt(1, 1, 1))

    @property
    def physicalProperties(self):
        """Masse in kg und Volumen in cm³ wie in der API, ohne Material Stahl."""
        d = self.material.dichte() if self.material else STAHL
        return types.SimpleNamespace(mass=self.VOLUMEN * d / 1000.0, volume=self.VOLUMEN)


class Skizzenpunkt:
    def __init__(self, x, y):
        self.geometry = Punkt(x, y)


class Linie:
    def __init__(self, a, b):
        self.startSketchPoint, self.endSketchPoint = a, b
        self.isConstruction = False


class Kreis:
    def __init__(self, mitte, radius):
        self.centerSketchPoint, self.radius = Skizzenpunkt(mitte.x, mitte.y), radius


class Mass:
    def __init__(self, skizze, wert_cm):
        self._skizze, self._wert = skizze, wert_cm
        self.parameter = self

    @property
    def expression(self):
        return None

    @expression.setter
    def expression(self, ausdruck):
        soll = self._skizze.fusion.wert(ausdruck)
        # Die Geometrie ist mit den Zielmaßen gezeichnet: Die Bemaßung darf sie nicht verschieben
        assert abs(soll - self._wert) < 1e-6, 'Bemaßung {} = {} cm, gezeichnet {} cm ({})'.format(
            ausdruck, soll, self._wert, self._skizze.name)
        assert soll > 0, 'Bemaßung nicht positiv: {} ({})'.format(ausdruck, self._skizze.name)


class Profil:
    def __init__(self, art, daten, raender, flaeche):
        self.art, self.daten, self.flaeche = art, daten, flaeche
        self.profileLoops = types.SimpleNamespace(count=raender)

    def areaProperties(self):
        return types.SimpleNamespace(area=self.flaeche)


class Skizze:
    def __init__(self, fusion, ebene):
        self.fusion, self.ebene, self.name = fusion, ebene, ''
        self.linien, self.kreise, self.rechtecke = [], [], []
        self.originPoint = Skizzenpunkt(0, 0)
        s = self
        self.sketchCurves = types.SimpleNamespace(
            sketchLines=types.SimpleNamespace(addTwoPointRectangle=s._rechteck, addByTwoPoints=s._linie),
            sketchCircles=types.SimpleNamespace(addByCenterRadius=s._kreis))
        self.sketchDimensions = types.SimpleNamespace(addDistanceDimension=s._abstand,
                                                      addDiameterDimension=s._durchmesser)
        self.geometricConstraints = types.SimpleNamespace(addConcentric=s._konzentrisch)

    # Lage der Skizze: Modell -> Skizze
    def modelToSketchSpace(self, p):
        return self.ebene.zu_skizze(p)

    def _punkt(self, p):
        return p if isinstance(p, Skizzenpunkt) else Skizzenpunkt(p.x, p.y)

    def _rechteck(self, p1, p2):
        ecken = [Skizzenpunkt(p1.x, p1.y), Skizzenpunkt(p2.x, p1.y), Skizzenpunkt(p2.x, p2.y),
                 Skizzenpunkt(p1.x, p2.y)]
        linien = [Linie(ecken[i], ecken[(i + 1) % 4]) for i in range(4)]
        self.rechtecke.append((p1, p2))
        return Liste(linien)

    def _linie(self, a, b):
        l = Linie(self._punkt(a), self._punkt(b))
        self.linien.append(l)
        return l

    def _kreis(self, mitte, radius):
        assert radius > 0
        k = Kreis(mitte, radius)
        self.kreise.append(k)
        return k

    def _abstand(self, p1, p2, richtung, textpunkt, treibend=True):
        a, b = p1.geometry, p2.geometry
        d = abs(a.x - b.x) if richtung == 'H' else abs(a.y - b.y)
        return Mass(self, d)

    def _durchmesser(self, kreis, textpunkt, treibend=True):
        return Mass(self, 2 * kreis.radius)

    def _konzentrisch(self, a, b):
        ma, mb = a.centerSketchPoint.geometry, b.centerSketchPoint.geometry
        assert abs(ma.x - mb.x) < EPS and abs(ma.y - mb.y) < EPS

    @property
    def profiles(self):
        """Geschlossene Bereiche wie in Fusion: Rechteck, Vieleck, Kreise (auch ineinander)."""
        profile = []
        kreise = sorted(self.kreise, key=lambda k: k.radius)
        gleiche_mitte = len(kreise) == 2 and all(
            abs(getattr(kreise[0].centerSketchPoint.geometry, a)
                - getattr(kreise[1].centerSketchPoint.geometry, a)) < EPS for a in 'xy')
        if self.rechtecke:
            (p1, p2), = self.rechtecke
            flaeche = abs(p2.x - p1.x) * abs(p2.y - p1.y)
            for k in kreise:                    # Löcher im Rechteck (Bohrlehre)
                profile.append(Profil('kreis', (k, None), 1, math.pi * k.radius ** 2))
                flaeche -= math.pi * k.radius ** 2
            profile.append(Profil('rechteck', (p1, p2), 1 + len(kreise), flaeche))
        elif gleiche_mitte:
            innen, aussen = kreise
            profile.append(Profil('kreis', (innen, None), 1, math.pi * innen.radius ** 2))
            profile.append(Profil('kreis', (aussen, innen), 2,
                                  math.pi * (aussen.radius ** 2 - innen.radius ** 2)))
        elif kreise:
            assert len(kreise) == 1 and not self.linien
            profile.append(Profil('kreis', (kreise[0], None), 1, math.pi * kreise[0].radius ** 2))
        else:
            kanten = [l for l in self.linien if not l.isConstruction]
            ecken = [l.startSketchPoint.geometry for l in kanten]
            for l, n in zip(kanten, kanten[1:] + kanten[:1]):      # Kette muss geschlossen sein
                e, a = l.endSketchPoint.geometry, n.startSketchPoint.geometry
                assert abs(e.x - a.x) < EPS and abs(e.y - a.y) < EPS, 'Vieleck offen: ' + self.name
            profile.append(Profil('vieleck', ecken, 1, 0.0))
        for p in profile:
            p.skizze = self             # für die Lage der Extrusion
        return Liste(profile)


class Ebene:
    """Skizzenebene durch den Ursprung bzw. parallel zu XY. u, v, n: Modellachse
    und Vorzeichen von Skizzen-x, Skizzen-y und der Normalen."""

    def __init__(self, u, v, n, versatz=0.0):
        self.u, self.v, self.n, self.versatz = u, v, n, versatz
        self.name, self.isLightBulbOn = '', True

    def zu_skizze(self, p):
        w = {'x': p.x, 'y': p.y, 'z': p.z}
        return Punkt(*(vz * w[a] for a, vz in (self.u, self.v, self.n)))

    def zu_modell(self, su, sv, sn):
        m = {}
        for (a, vz), wert in zip((self.u, self.v, self.n), (su, sv, sn)):
            m[a] = vz * wert
        return m


class Eingabe:
    """ExtrudeFeatureInput und RevolveFeatureInput."""

    def __init__(self, profil, op, achse=None):
        self.profil, self.op, self.achse = profil, op, achse
        self.startExtent, self.participantBodies = None, None
        self.tiefe = self.winkel = None

    def setDistanceExtent(self, symmetrisch, tiefe):
        assert symmetrisch is False
        self.tiefe = tiefe

    def setAngleExtent(self, symmetrisch, winkel):
        assert symmetrisch is False and winkel.ausdruck == '360 deg'
        self.winkel = winkel


class Fusion:
    """Die Attrappe: Dokument, Parameter, Skizzen, Features, Materialien."""

    def __init__(self, normale_y):
        self.parameter, self.koerper, self.meldungen, self.features = {}, Liste(), [], []
        self.ebene_xy = Ebene(('x', 1), ('y', 1), ('z', 1))
        # XZ-Skizze: je nach Einstellung von Fusion zeigt die Normale nach +y oder -y
        self.ebene_xz = (Ebene(('x', 1), ('z', -1), ('y', 1)) if normale_y > 0
                         else Ebene(('x', 1), ('z', 1), ('y', -1)))
        self.materialien, self.optiken = Liste(), Liste()
        self.exporte = []

    # --- Ausdrücke ---
    def wert(self, ausdruck):
        """Ausdruck wie in Fusion auswerten, Ergebnis in cm (Winkel in Grad)."""
        a = re.sub(r'\b(mm|deg)\b', '', ausdruck)
        return float(eval(a, {'__builtins__': {}}, self.parameter)) / 10.0

    def zahl(self, w):
        return w.zahl if w.zahl is not None else self.wert(w.ausdruck)

    # --- Features ---
    def _extent(self, ebene, eingabe):
        """Bereich entlang der Modellachse der Normalen, in mm."""
        start = (self.zahl(eingabe.startExtent) if eingabe.startExtent is not None else 0.0) + ebene.versatz
        tiefe = self.zahl(eingabe.tiefe)
        assert tiefe > EPS, 'Tiefe nicht positiv'
        achse, vz = ebene.n
        a, b = vz * start * 10, vz * (start + tiefe) * 10
        return achse, (min(a, b), max(a, b))

    def _ziel(self, eingabe, name):
        if eingabe.op == 'NEU':
            k = Koerper(name)
            self.koerper.e.append(k)
            return k
        assert eingabe.participantBodies and len(eingabe.participantBodies) == 1, 'kein Zielkörper'
        assert eingabe.participantBodies[0] is not None, 'Zielkörper nicht gefunden'
        return eingabe.participantBodies[0]

    def extrudieren(self, eingabe):
        p, ebene = eingabe.profil, eingabe.profil.skizze.ebene
        achse, bereich = self._extent(ebene, eingabe)
        if p.art == 'rechteck':
            (p1, p2) = p.daten
            m1, m2 = ebene.zu_modell(p1.x, p1.y, 0), ebene.zu_modell(p2.x, p2.y, 0)
            assert achse == 'z'
            form = ('box', tuple(sorted((m1['x'] * 10, m2['x'] * 10))),
                    tuple(sorted((m1['y'] * 10, m2['y'] * 10))), bereich)
        elif p.art == 'kreis':
            aussen, innen = p.daten
            g = aussen.centerSketchPoint.geometry
            m = ebene.zu_modell(g.x, g.y, 0)
            if achse == 'z':
                form = ('zyl', m['x'] * 10, m['y'] * 10, aussen.radius * 20,
                        innen.radius * 20 if innen else None, bereich)
            else:
                assert achse == 'y' and innen is None
                form = ('zyl_y', m['x'] * 10, m['z'] * 10, aussen.radius * 20, bereich)
        else:
            assert achse == 'z'
            form = ('prisma', [(q.x * 10, q.y * 10) for q in p.daten], bereich)
        return self._feature(eingabe, form)

    def drehen(self, eingabe):
        p, ebene = eingabe.profil, eingabe.profil.skizze.ebene
        assert p.art == 'vieleck' and eingabe.achse.isConstruction and eingabe.winkel is not None
        a = ebene.zu_modell(eingabe.achse.startSketchPoint.geometry.x,
                            eingabe.achse.startSketchPoint.geometry.y, 0)
        e = ebene.zu_modell(eingabe.achse.endSketchPoint.geometry.x,
                            eingabe.achse.endSketchPoint.geometry.y, 0)
        assert abs(a['x'] - e['x']) < EPS, 'Drehachse nicht senkrecht'
        ecken = [ebene.zu_modell(q.x, q.y, 0) for q in p.daten]
        zs = [q['z'] for q in ecken]
        assert min(a['z'], e['z']) < min(zs) and max(a['z'], e['z']) > max(zs)
        form = ('dreh', a['x'] * 10, 0.0, [((q['x'] - a['x']) * 10, q['z'] * 10) for q in ecken])
        return self._feature(eingabe, form)

    def _feature(self, eingabe, form):
        feature = types.SimpleNamespace(name='', bodies=None)
        ziel = self._ziel(eingabe, '')
        feature.bodies = Liste([ziel])
        self.features.append((feature, ziel, eingabe.op, form))
        return feature

    def formen(self):
        """Körpername -> Liste (Operation, Form, Featurename), nach dem Lauf."""
        aus = {}
        for feature, ziel, op, form in self.features:
            aus.setdefault(ziel.name, []).append((op, form, feature.name))
        return aus


def attrappe(normale_y):
    """adsk.core und adsk.fusion als Attrappe, dazu das Fusion-Objekt dahinter."""
    f = Fusion(normale_y)
    core, fusion = types.ModuleType('adsk.core'), types.ModuleType('adsk.fusion')

    # --- adsk.core ---
    core.Point3D = types.SimpleNamespace(create=lambda x, y, z: Punkt(x, y, z))
    core.ValueInput = types.SimpleNamespace(createByString=lambda s: Wert(ausdruck=s),
                                            createByReal=lambda v: Wert(zahl=v))
    core.FloatProperty = types.SimpleNamespace(cast=lambda x: x)
    core.DocumentTypes = types.SimpleNamespace(FusionDesignDocumentType='Design')

    bibliothek = types.SimpleNamespace(
        name='Fusion Material Library', isNative=True,
        materials=Liste([Material('ABS Plastic', 1.06), Material('Copper', 8.93)]),
        appearances=Liste([types.SimpleNamespace(name='Oak')]))

    def material_kopie(vorlage, name):
        neu = vorlage.kopie(name)
        f.materialien.e.append(neu)
        return neu

    def optik_kopie(vorlage, name):
        neu = types.SimpleNamespace(name=name)
        f.optiken.e.append(neu)
        return neu

    f.materialien.addByCopy = material_kopie
    f.optiken.addByCopy = optik_kopie

    def extrude_input(profil, op):
        assert isinstance(profil, Profil), 'kein Profil'
        return Eingabe(profil, op)

    def extrude_simple(profil, tiefe, op):
        e = Eingabe(profil, op)
        e.setDistanceExtent(False, tiefe)
        return f.extrudieren(e)

    def revolve_input(profil, achse, op):
        assert isinstance(profil, Profil) and isinstance(achse, Linie)
        return Eingabe(profil, op, achse)

    def ebene_input():
        e = types.SimpleNamespace(basis=None, versatz=None)
        e.setByOffset = lambda basis, versatz: (setattr(e, 'basis', basis), setattr(e, 'versatz', versatz))
        return e

    def ebene_add(e):
        assert e.basis is f.ebene_xy
        return Ebene(('x', 1), ('y', 1), ('z', 1), versatz=f.zahl(e.versatz))

    root = types.SimpleNamespace(
        sketches=types.SimpleNamespace(add=lambda ebene: Skizze(f, ebene)),
        xYConstructionPlane=f.ebene_xy, xZConstructionPlane=f.ebene_xz,
        bRepBodies=f.koerper,
        constructionPlanes=types.SimpleNamespace(createInput=ebene_input, add=ebene_add),
        features=types.SimpleNamespace(
            extrudeFeatures=types.SimpleNamespace(createInput=extrude_input, add=f.extrudieren,
                                                  addSimple=extrude_simple),
            revolveFeatures=types.SimpleNamespace(createInput=revolve_input, add=f.drehen)),
        name='Root')

    def parameter_add(name, wert, einheit, kommentar):
        assert re.fullmatch(r'[A-Za-z][A-Za-z0-9_]*', name), 'Parametername: ' + name
        assert name not in f.parameter, 'Parameter doppelt: ' + name
        assert einheit == 'mm' and kommentar
        f.parameter[name] = f.wert(wert.ausdruck) * 10.0        # in mm ablegen

    def stl_options(koerper, pfad):
        assert isinstance(koerper, Koerper)
        return types.SimpleNamespace(koerper=koerper, pfad=pfad, meshRefinement=None)

    design = types.SimpleNamespace(
        designType=None, rootComponent=root,
        userParameters=types.SimpleNamespace(add=parameter_add),
        unitsManager=types.SimpleNamespace(evaluateExpression=lambda a, einheit: f.wert(a)),
        materials=f.materialien, appearances=f.optiken,
        allComponents=Liste([types.SimpleNamespace(name='Root', bRepBodies=f.koerper)]),
        exportManager=types.SimpleNamespace(createSTLExportOptions=stl_options,
                                            execute=lambda o: f.exporte.append(o.pfad)))
    dokument = types.SimpleNamespace(name='')
    app = types.SimpleNamespace(
        userInterface=types.SimpleNamespace(messageBox=lambda text, titel='': f.meldungen.append((titel, text))),
        documents=types.SimpleNamespace(add=lambda typ: dokument),
        activeProduct=design, activeViewport=types.SimpleNamespace(fit=lambda: None),
        materialLibraries=Liste([bibliothek]))
    core.Application = types.SimpleNamespace(get=lambda: app)

    # --- adsk.fusion ---
    fusion.FeatureOperations = types.SimpleNamespace(
        NewBodyFeatureOperation='NEU', JoinFeatureOperation='DAZU', CutFeatureOperation='WEG')
    fusion.Design = types.SimpleNamespace(cast=lambda x: x)
    fusion.DesignTypes = types.SimpleNamespace(ParametricDesignType='parametrisch')
    fusion.DimensionOrientations = types.SimpleNamespace(HorizontalDimensionOrientation='H',
                                                         VerticalDimensionOrientation='V')
    fusion.OffsetStartDefinition = types.SimpleNamespace(create=lambda w: w)
    fusion.MeshRefinementSettings = types.SimpleNamespace(MeshRefinementHigh='hoch')

    adsk = types.ModuleType('adsk')
    adsk.core, adsk.fusion = core, fusion
    return f, adsk


def skript_laden(adsk):
    sys.modules.update({'adsk': adsk, 'adsk.core': adsk.core, 'adsk.fusion': adsk.fusion})
    spec = importlib.util.spec_from_file_location('ChipLeser_Fraestest_Trockenlauf', pruefen.PFAD)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def gleich(a, b, tol=1e-6):
    """Formen vergleichen: gleiche Art, Zahlen bis auf tol gleich."""
    if isinstance(a, (tuple, list)) and isinstance(b, (tuple, list)):
        return len(a) == len(b) and all(gleich(x, y, tol) for x, y in zip(a, b))
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(a - b) <= tol
    return a == b


def lauf(normale_y, stl=False):
    """run() ausführen. Gibt (Fehlerliste, Fusion-Attrappe, Modul) zurück."""
    f, adsk = attrappe(normale_y)
    mod = skript_laden(adsk)
    mod.STL_EXPORT = stl
    if stl:
        mod.os = types.SimpleNamespace(makedirs=lambda *a, **k: None, path=os.path)    # nichts schreiben
    mod.run(None)
    fehler = []
    fehlgeschlagen = [t for titel, t in f.meldungen if t.startswith('Skript fehlgeschlagen')]
    if fehlgeschlagen:
        return ['run() bricht ab:\n' + fehlgeschlagen[0]], f, mod

    # Soll: das Modell aus pruefen.py
    ev, _ = pruefen.auswerter(mod)
    soll = {n: [(op, form, name) for op, form, name in t.ops] for n, t in pruefen.modell(mod, ev).teile.items()}
    ist = f.formen()
    lehre = ist.pop('Bohrlehre_Elektronikhalter', None)
    if lehre is None:
        fehler.append('Bohrlehre fehlt')
    for name in sorted(set(soll) | set(ist)):
        if name not in ist or name not in soll:
            fehler.append('Körper nur im {}: {}'.format('Prüfmodell' if name in soll else 'Trockenlauf', name))
            continue
        if len(soll[name]) != len(ist[name]):
            fehler.append('{}: {} Features, erwartet {}'.format(name, len(ist[name]), len(soll[name])))
            continue
        for (op_s, form_s, n_s), (op_i, form_i, n_i) in zip(soll[name], ist[name]):
            if op_s != op_i or n_s != n_i or not gleich(form_s, form_i):
                fehler.append('{} / {}: {} {} statt {} {}'.format(name, n_s, op_i, form_i, op_s, form_s))
    # Körper, Material (Name und Dichte laut MATERIALIEN), Sichtbarkeit
    for k in f.koerper.e:
        if k.material is None:
            fehler.append('ohne Material: ' + k.name)
        elif k.material.name not in mod.MATERIALIEN:
            fehler.append('{}: Material {} steht nicht in MATERIALIEN'.format(k.name, k.material.name))
        elif abs(k.material.dichte() / mod.MATERIALIEN[k.material.name][0] - 1) > 0.01:
            fehler.append('{}: {} mit {:.2f} statt {:.2f} g/cm³'.format(
                k.name, k.material.name, k.material.dichte(), mod.MATERIALIEN[k.material.name][0]))
    lehre_k = f.koerper.itemByName('Bohrlehre_Elektronikhalter')
    if lehre_k is not None and lehre_k.isLightBulbOn:
        fehler.append('Bohrlehre nicht ausgeblendet')
    if not any(titel == 'Validierung' for titel, _ in f.meldungen):
        fehler.append('kein Validierungsbericht')
    for titel, text in f.meldungen:
        for zeile in text.splitlines():
            if zeile.startswith('!') and not zeile.startswith(pruefen.FESTE_HINWEISE):
                fehler.append('Bericht: ' + zeile)
    if stl and len(f.exporte) != len(mod.DRUCKTEILE):
        fehler.append('STL-Export: {} Dateien, erwartet {}'.format(len(f.exporte), len(mod.DRUCKTEILE)))
    return fehler, f, mod


def main():
    gesamt = 0
    for normale_y, stl in ((1, False), (-1, True)):
        fehler, f, mod = lauf(normale_y, stl)
        gesamt += len(fehler)
        print('XZ-Skizze mit Normale {}y{}: {} Parameter, {} Körper, {} Features{}'.format(
            '+' if normale_y > 0 else '-', ', mit STL-Export' if stl else '', len(f.parameter),
            f.koerper.count, len(f.features), ', {} STL'.format(len(f.exporte)) if stl else ''))
        for zeile in fehler:
            print('  FEHLER', zeile)
    print('\n' + ('Trockenlauf ohne Fehler: Der Fusion-Teil erzeugt dieselbe Geometrie wie das Prüfmodell.'
                  if not gesamt else '{} Fehler.'.format(gesamt)))
    return 1 if gesamt else 0


if __name__ == '__main__':
    sys.exit(main())
