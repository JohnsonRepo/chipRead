#!/usr/bin/env python3
"""Trockenlauf von Messstativ.py gegen eine Attrappe der Fusion-API (wie cad/Leitwaende/trockenlauf.py).

Die Prüfung im Skript (python3 Messstativ.py) rechnet mit der Liste der
Extrusionen (Ops). Der Fusion-Teil (Ebenen, Skizzen, Profile, Extrusionen) läuft
dabei nicht. Dieser Trockenlauf führt run() vollständig aus, gegen eine Attrappe
von adsk.core und adsk.fusion, die nur die Aufrufe kennt, die das Skript braucht,
und rechnet jede Extrusion aus Ebene, Skizze, Profilen, Richtung und Tiefe in
Modellkoordinaten zurück. Verglichen werden Volumen und Hülle mit dem Op. Das
läuft mit allen Lagen der Skizzenachsen, die Fusion haben könnte (Normale der
XZ- und YZ-Ebene in + oder -). Er findet Tippfehler im Fusion-Teil, Skizzen
ohne Profil, falsche Richtungen und Ebenen am falschen Ort.

Material und Validierungsbericht (Standardblöcke) prüft cad/standardbloecke.py,
hier werden sie nur aufgezeichnet. Die Attrappe ersetzt keinen Lauf in Fusion.

Aufruf:  python3 trockenlauf.py        (nur Python 3, keine Pakete)
"""
import importlib.util
import math
import os
import sys
import types

HIER = os.path.dirname(os.path.abspath(__file__))


# =============================================================================
# Attrappe
# =============================================================================

class Punkt:
    def __init__(self, x, y, z=0.0):
        self.x, self.y, self.z = float(x), float(y), float(z)

    @staticmethod
    def create(x=0.0, y=0.0, z=0.0):
        return Punkt(x, y, z)

    def t(self):
        return (self.x, self.y, self.z)

    def vectorTo(self, p):
        return Vektor(p.x - self.x, p.y - self.y, p.z - self.z)


class Vektor(Punkt):
    @staticmethod
    def create(x=0.0, y=0.0, z=0.0):
        return Vektor(x, y, z)

    def dotProduct(self, v):
        return self.x * v.x + self.y * v.y + self.z * v.z


def _add(a, b, s=1.0):
    return tuple(a[i] + s * b[i] for i in range(3))


def _dot(a, b):
    return sum(a[i] * b[i] for i in range(3))


class Liste:
    def __init__(self, e=None):
        self.e = list(e or [])

    @property
    def count(self):
        return len(self.e)

    def item(self, i):
        return self.e[i]

    def add(self, x):
        self.e.append(x)


class Wert:
    def __init__(self, v):
        self.v = float(v)

    @staticmethod
    def createByReal(v):
        return Wert(v)


class Ebene:
    """Konstruktionsebene: Ursprung o (cm), Skizzenachsen u, v, Normale n = u x v."""

    def __init__(self, o, u, v):
        self.o, self.u, self.v = o, u, v
        self.n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
        self.geloescht = False

    @property
    def geometry(self):
        return types.SimpleNamespace(origin=Punkt(*self.o), normal=Vektor(*self.n))

    def deleteMe(self):
        self.geloescht = True


class EbenenEingabe:
    def setByOffset(self, basis, wert):
        self.basis, self.wert = basis, wert.v


class Ebenen:
    def __init__(self):
        self.alle = []

    def createInput(self):
        return EbenenEingabe()

    def add(self, e):
        b = e.basis
        pl = Ebene(_add(b.o, b.n, e.wert), b.u, b.v)
        self.alle.append(pl)
        return pl


class Skizzenpunkt:
    def __init__(self, p):
        self.p = p


class Linien:
    def __init__(self, sk):
        self.sk = sk

    def addByTwoPoints(self, a, b):
        sk = self.sk
        a_neu = not isinstance(a, Skizzenpunkt)
        a = a if isinstance(a, Skizzenpunkt) else Skizzenpunkt(sk.pruefe(a))
        ende = b if isinstance(b, Skizzenpunkt) else Skizzenpunkt(sk.pruefe(b))
        if a_neu:
            sk.kette = [a, ende]
        else:
            if sk.kette is None or a is not sk.kette[-1]:
                sk.fehler.append('Linie beginnt nicht am Ende der vorigen')
            if ende is sk.kette[0]:
                sk.schleifen.append([q.p for q in sk.kette])
                sk.kette = None
            else:
                sk.kette.append(ende)
        return types.SimpleNamespace(startSketchPoint=a, endSketchPoint=ende)


class Kreise:
    def __init__(self, sk):
        self.sk = sk

    def addByCenterRadius(self, m, r):
        m = self.sk.pruefe(m)
        self.sk.schleifen.append([(m[0] + r * math.cos(2 * math.pi * i / 72), m[1] + r * math.sin(2 * math.pi * i / 72))
                                  for i in range(72)])
        return None


def _im_polygon(x, y, poly):
    drin = False
    j = len(poly) - 1
    for i in range(len(poly)):
        (xi, yi), (xj, yj) = poly[i], poly[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            drin = not drin
        j = i
    return drin


def _flaeche(p):
    return abs(sum(p[i][0] * p[i - 1][1] - p[i - 1][0] * p[i][1] for i in range(len(p)))) / 2.0


class Profil:
    def __init__(self, aussen, innen):
        self.aussen, self.innen = aussen, innen
        self.profileLoops = Liste([None] * (1 + len(innen)))


class Skizze:
    def __init__(self, ebene):
        self.e = ebene
        self.name = ''
        self.isComputeDeferred = False
        self.schleifen, self.kette, self.fehler = [], None, []
        self.sketchCurves = types.SimpleNamespace(sketchLines=Linien(self), sketchCircles=Kreise(self))

    def modelToSketchSpace(self, p):
        d = _add(p.t(), self.e.o, -1.0)
        return Punkt(_dot(d, self.e.u), _dot(d, self.e.v), _dot(d, self.e.n))

    def sketchToModelSpace(self, p):
        q = _add(_add(_add(self.e.o, self.e.u, p.x), self.e.v, p.y), self.e.n, p.z)
        return Punkt(*q)

    def pruefe(self, p):
        if abs(p.z) > 1e-7:
            self.fehler.append('Punkt liegt {:.4f} cm neben der Skizzenebene'.format(p.z))
        return (p.x, p.y)

    @property
    def profiles(self):
        """Wie Fusion: jede Schleife ist ein Profil, ohne die direkt darin liegenden Schleifen."""
        s = self.schleifen
        if getattr(self, '_cache', (None,))[0] == len(s):
            return self._cache[1]
        fl = [_flaeche(q) for q in s]
        hb = [(min(p[0] for p in q), max(p[0] for p in q), min(p[1] for p in q), max(p[1] for p in q)) for q in s]

        def enthaelt(a, b):
            return (fl[a] > fl[b] and hb[a][0] <= hb[b][0] and hb[b][1] <= hb[a][1] and hb[a][2] <= hb[b][2]
                    and hb[b][3] <= hb[a][3] and _im_polygon(s[b][0][0], s[b][0][1], s[a]))

        drin = {i: [j for j in range(len(s)) if j != i and enthaelt(i, j)] for i in range(len(s))}
        profile = []
        for i in range(len(s)):
            kinder = [j for j in drin[i] if not any(k != j and j in drin[k] for k in drin[i])]
            pr = Profil(s[i], [s[j] for j in kinder])
            pr.skizze = self
            profile.append(pr)
        self._cache = (len(s), Liste(profile))
        return self._cache[1]


class Koerper:
    def __init__(self, name=''):
        self.name = name


class ExtrusionsEingabe:
    def __init__(self, profile, op):
        self.profile, self.op = profile, op
        self.participantBodies = None

    def setOneSideExtent(self, d, richtung):
        self.tiefe, self.richtung = d.v, richtung


class Extrusionen:
    def __init__(self, comp, protokoll):
        self.comp, self.protokoll = comp, protokoll

    def createInput(self, profile, op):
        return ExtrusionsEingabe(profile, op)

    def add(self, e):
        if e.profile.count == 0:
            raise RuntimeError('Extrusion ohne Profil')
        sk = e.profile.item(0).skizze
        n = sk.e.n
        s = 1.0 if e.richtung == 'pos' else -1.0
        flaeche, punkte = 0.0, []
        for i in range(e.profile.count):
            pr = e.profile.item(i)
            flaeche += _flaeche(pr.aussen) - sum(_flaeche(q) for q in pr.innen)
            for x, y in pr.aussen:
                p = sk.sketchToModelSpace(Punkt(x, y, 0.0)).t()
                punkte += [p, _add(p, n, s * e.tiefe)]
        box = tuple((min(p[i] for p in punkte) * 10, max(p[i] for p in punkte) * 10) for i in range(3))
        self.protokoll.append({'comp': self.comp.name, 'skizze': sk.name, 'op': e.op, 'volumen': flaeche * e.tiefe,
                               'box': box, 'fehler': sk.fehler})
        koerper = Liste()
        if e.op == 'neu':
            k = Koerper()
            self.comp.bRepBodies.add(k)
            koerper.add(k)
        return types.SimpleNamespace(bodies=koerper)


class Komponente:
    def __init__(self, varianten, protokoll):
        xz_u, xz_v, yz_u, yz_v = varianten
        self.name = ''
        self.opacity = 1.0
        self.xYConstructionPlane = Ebene((0, 0, 0), (1, 0, 0), (0, 1, 0))
        self.xZConstructionPlane = Ebene((0, 0, 0), xz_u, xz_v)
        self.yZConstructionPlane = Ebene((0, 0, 0), yz_u, yz_v)
        self.constructionPlanes = Ebenen()
        self.bRepBodies = Liste()
        self.sketches = types.SimpleNamespace(add=self._skizze)
        self.features = types.SimpleNamespace(extrudeFeatures=Extrusionen(self, protokoll))

    def _skizze(self, ebene):
        if getattr(ebene, 'geloescht', False):
            raise RuntimeError('Skizze auf gelöschter Ebene')
        return Skizze(ebene)


def attrappe(varianten, protokoll, meldungen):
    core = types.ModuleType('adsk.core')
    fusion = types.ModuleType('adsk.fusion')
    core.Point3D, core.Vector3D, core.ValueInput = Punkt, Vektor, Wert
    core.ObjectCollection = types.SimpleNamespace(create=Liste)
    core.Matrix3D = types.SimpleNamespace(create=lambda: object())
    core.DocumentTypes = types.SimpleNamespace(FusionDesignDocumentType=1)
    fusion.FeatureOperations = types.SimpleNamespace(NewBodyFeatureOperation='neu', JoinFeatureOperation='dazu',
                                                     CutFeatureOperation='weg')
    fusion.ExtentDirections = types.SimpleNamespace(PositiveExtentDirection='pos', NegativeExtentDirection='neg')
    fusion.DistanceExtentDefinition = types.SimpleNamespace(create=lambda w: w)
    fusion.DesignTypes = types.SimpleNamespace(ParametricDesignType=1)
    fusion.Design = types.SimpleNamespace(cast=lambda x: x)
    fusion.MeshRefinementSettings = types.SimpleNamespace(MeshRefinementHigh=1)

    def neue_komponente(_matrix):
        c = Komponente(varianten, protokoll)
        occ = types.SimpleNamespace(component=c, isLightBulbOn=True)
        root.komponenten.append(c)
        return occ

    root = types.SimpleNamespace(komponenten=[], occurrences=types.SimpleNamespace(addNewComponent=neue_komponente))
    design = types.SimpleNamespace(designType=None, rootComponent=root)
    ui = types.SimpleNamespace(messageBox=lambda text, *a: meldungen.append(text))
    app = types.SimpleNamespace(userInterface=ui, activeProduct=design,
                                documents=types.SimpleNamespace(add=lambda typ: types.SimpleNamespace(name='')),
                                activeViewport=types.SimpleNamespace(fit=lambda: None))
    core.Application = types.SimpleNamespace(get=lambda: app)
    adsk = types.ModuleType('adsk')
    adsk.core, adsk.fusion = core, fusion
    return adsk, root


# =============================================================================
# Lauf
# =============================================================================

def lauf(varianten):
    protokoll, meldungen, bericht, material = [], [], [], []
    adsk, root = attrappe(varianten, protokoll, meldungen)
    sys.modules['adsk'], sys.modules['adsk.core'], sys.modules['adsk.fusion'] = adsk, adsk.core, adsk.fusion
    try:
        spec = importlib.util.spec_from_file_location('messstativ_trocken', os.path.join(HIER, 'Messstativ.py'))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
    finally:
        for k in ('adsk', 'adsk.core', 'adsk.fusion'):
            sys.modules.pop(k, None)
    mod.material_zuweisen = lambda app, design, koerper, name: material.append((koerper.name, name))
    mod.validierungs_bericht = lambda app, design, ui, hinweise=None: bericht.extend(hinweise or [])
    mod.run(None)

    fehler = list(meldungen)
    fehler += [z for z in bericht if z.startswith('!')]
    ops = [(name, op) for name, teil in mod.teile().items() for op in teil['ops']]
    if len(ops) != len(protokoll):
        fehler.append('{} Ops, aber {} Extrusionen'.format(len(ops), len(protokoll)))
    for (name, op), ex in zip(ops, protokoll):
        wo = '{} / {}'.format(name, ex['skizze'])
        fehler += ['{}: {}'.format(wo, f) for f in ex['fehler']]
        if ex['comp'] != name or ex['op'] != op['op']:
            fehler.append('{}: falsche Komponente oder Art'.format(wo))
        soll_v = mod.op_volumen(op) / 1000.0
        if abs(ex['volumen'] - soll_v) > 1e-3 * max(1.0, soll_v):
            fehler.append('{}: Volumen {:.3f} statt {:.3f} cm³'.format(wo, ex['volumen'], soll_v))
        soll_b = mod.op_box(op)
        if any(abs(ex['box'][i][j] - soll_b[i][j]) > 0.01 for i in range(3) for j in range(2)):
            fehler.append('{}: Hülle {} statt {}'.format(wo, ex['box'], soll_b))
    namen = [c.name for c in root.komponenten]
    if namen != list(mod.teile().keys()):
        fehler.append('Komponenten {} statt {}'.format(namen, list(mod.teile().keys())))
    for c in root.komponenten:
        if c.bRepBodies.count != 1:
            fehler.append('{}: {} Körper statt 1'.format(c.name, c.bRepBodies.count))
        elif c.bRepBodies.item(0).name != c.name:
            fehler.append('{}: Körper heißt {}'.format(c.name, c.bRepBodies.item(0).name))
    ohne = [c.name for c in root.komponenten if not any(k == c.name for k, _ in material)]
    if ohne:
        fehler.append('ohne Material: {}'.format(', '.join(ohne)))
    return fehler, len(protokoll), len(root.komponenten)


def main():
    x, y, z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
    mx, my, mz = (-1, 0, 0), (0, -1, 0), (0, 0, -1)
    varianten = {
        'XZ-Normale +y, YZ-Normale +x': (x, mz, y, z),
        'XZ-Normale -y, YZ-Normale +x': (x, z, y, z),
        'XZ-Normale +y, YZ-Normale -x': (x, mz, z, y),
        'XZ-Normale -y, YZ-Normale -x': (x, z, mz, my),
    }
    alle = []
    for name, v in varianten.items():
        fehler, n_ext, n_comp = lauf(v)
        print('{}: {} Komponenten, {} Extrusionen, {}'.format(name, n_comp, n_ext,
                                                             'in Ordnung' if not fehler else '{} Fehler'.format(len(fehler))))
        alle += ['  ' + f for f in fehler[:15]]
    print('\n'.join(alle) if alle else 'Trockenlauf bestanden')
    return 1 if alle else 0


if __name__ == '__main__':
    sys.exit(main())
