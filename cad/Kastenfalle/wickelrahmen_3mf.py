"""Alle Druckteile des Wickelrahmens der Napfspule in einer 3MF für Bambu Studio, ohne Fusion.

Baut das Modell wie pruefen.py mit dem Aufzeichner nach (Kastenfalle.py bleibt die
einzige Quelle der Maße), macht aus den Quadern, Zylindern und Prismen jedes Teils per
CSG ein Netz (manifold3d), dreht es in Drucklage und verteilt alles auf Druckplatten
des Bambu Lab A1 (256 × 256 mm). Ergebnis:

  druck/Wickelrahmen_Druckteile.3mf   Bambu-Studio-Projekt mit Platten (PLATTEN):
                                      1 vordere Lage, Abdeckstreifen, Stifte,
                                        Klötze der Seitenschrauben (Rev. 42)
                                      2 hintere Lage und Bohrlehre (Rev. 38: wer
                                        die vordere Lage nach Rev. 37 schon hat,
                                        druckt nur diese Platte)
  druck/Wickelrahmen_Platten.svg      Draufsicht der Platten zum Nachsehen

Drucklage (wie in pruefen.py geprüft, keine Stützen):
  Wickelrahmen_vorn_*       Vorderseite (zum Stirnbrett) auf dem Bett, 17,4 mm hoch
  Wickelrahmen_hinten_*     Rückseite (zum Heckbrett) auf dem Bett, 7,2 mm hoch
  Wickelrahmen_Stift_*      liegend auf einer Fläche des Achtkants, dazu Reserve
  Wickelrahmen_Abdeckung_*  Außenseite auf dem Bett, Rippe oben
  Wickelrahmen_Klotz_*      Vorderseite auf dem Bett, Loch senkrecht (Rev. 42)
  Bohrlehre_Wickelrahmen    Oberseite auf dem Bett, Zapfen oben (Rev. 38)

Nur echte Drehungen, nie gespiegelt (Schwalbenschwänze und Ecken sind links und rechts
verschieden). Auf der Platte werden die Teile nur um die senkrechte Achse gedreht.

Aufruf:  python3 wickelrahmen_3mf.py          (braucht: pip install manifold3d numpy)
         python3 wickelrahmen_3mf.py --innen-h 300
           zweiter Rahmen für eine Spule 5 cm höher (15.12.2026, Teststand): das Modell
           mit innen_h = 300 statt 249 mm (bis Rev. 41 250), nur der Rahmen wird
           ausgegeben, als druck/Wickelrahmen_30cm_Druckteile.3mf und …_30cm_Platten.svg.
           Passt nicht in die Falle (innen 25 cm hoch). Was länger ist als die Platte
           breit, liegt diagonal; die Abdeckstreifen (279/271,5 mm) kommen dann auf eine
           eigene dritte Platte (AUSLAGERN), damit jede Lage auf eine Platte passt. So
           breit wie der Rahmen der Falle (seit Rev. 42 aus der gefrästen Nut).
         python3 wickelrahmen_3mf.py --breiter 10
           Rahmen so viele mm breiter als im Modell (sr_breiter, je Seite die Hälfte
           weiter außen); weicht der Wert vom Modell ab (seit Rev. 42 0, Rev. 41 23),
           steht er im Dateinamen (z. B. Wickelrahmen_10mm_breiter_Druckteile.3mf).
Nach jeder Änderung am Wickelrahmen neu erzeugen. Öffnen in Bambu Studio mit
Datei > Projekt öffnen (oder Doppelklick), dann bleiben die Platten erhalten. Die Datei
enthält keine Drucker- oder Filamenteinstellungen, nur je Objekt die Abweichungen in
OBJEKT_EINSTELLUNGEN (Stifte und Klötze 100 % Füllung).

Prüfungen: jedes Netz geschlossen (manifold), an Stichproben gleich dem Aufzeichner
(im_teil), Maße gleich der Hülle aus pruefen.py, in Drucklage nichts flacher als 45°
außer den Brückenschichten über der Mutterntasche und den Stufen der Senkung (Rev. 38,
BRUECKEN; beides prüft pruefen.py genauer),
kein Teil über den Plattenrand, keine zwei Teile näher als LUFT; danach die
geschriebene Datei wieder lesen (Netze dicht, Volumen, jedes Teil auf seiner Platte).
"""
import argparse
import contextlib
import io
import itertools
import math
import os
import random
import sys
import uuid
import zipfile
from xml.sax.saxutils import escape

import numpy as np

try:
    import manifold3d as mf
except ImportError:
    sys.exit('manifold3d fehlt: pip install manifold3d')

import pruefen

HIER = os.path.dirname(os.path.abspath(__file__))
AUSGABE = os.path.join(HIER, 'druck')
DATEI = 'Wickelrahmen_Druckteile.3mf'
VORSCHAU = 'Wickelrahmen_Platten.svg'

BETT = 256.0            # Bambu Lab A1, Druckfläche 256 × 256 mm
RAND = 6.0              # Abstand zum Plattenrand
LUFT = 5.0              # Abstand zwischen zwei Teilen
RASTER = 0.5            # Raster für die Anordnung (mm)
KONTAKT = 1.0           # Ring um ein Teil, in dem Nachbarn als Kontakt zählen (mm)
RESERVE_STIFTE = 2      # zusätzliche Steckstifte
SEHNE = 0.01            # größte Abweichung der Kreise im Netz vom echten Kreis (mm)
STICHPROBEN = 20000     # Punkte je Teil für den Vergleich mit dem Aufzeichner
# Bambu Studio legt Platte i (ab 0) bei (Spalte, -Zeile) × Plattenbreite × 1,2 ab
PLATTEN_ABSTAND = BETT * 1.2

# Platten: Name und Teile (Präfixe in der Reihenfolge, in der sie gesetzt werden; je
# Präfix das größte Teil zuerst). Was keinen Platz findet, kommt auf eine weitere
# Platte derselben Gruppe. Die langen Abdeckstreifen zuerst an den Rand, dann
# schachteln sich die Ecken daneben.
PLATTEN = [
    ('Vordere Lage', ['Wickelrahmen_Abdeckung_', 'Wickelrahmen_vorn_', 'Wickelrahmen_Stift_',
                      'Wickelrahmen_Klotz_']),
    ('Hintere Lage', ['Wickelrahmen_hinten_', 'Bohrlehre_Wickelrahmen']),
]
# Kleinteile als Block zusammen setzen: Präfix -> Spalten
BLOECKE = {'Wickelrahmen_Stift_': 4, 'Wickelrahmen_Klotz_': 2}
# Teile, die eine eigene Platte bekommen, wenn sonst eine Lage nicht auf eine Platte passt
AUSLAGERN = ('Wickelrahmen_Abdeckung_', 'Abdeckstreifen')
# Einstellungen je Objekt (Schlüssel wie in Bambu Studio), der Rest kommt aus den
# Voreinstellungen des Entwicklers. Stifte und Klötze (Rev. 42, auf Druck belastet) mit 100 % Füllung (docs/07).
OBJEKT_EINSTELLUNGEN = {'stift': {'sparse_infill_density': '100%'}, 'klotz': {'sparse_infill_density': '100%'}}

# Drehung in Drucklage: Zeilen = neue Achsen (x, y, z) aus den Modellachsen (x, y, z).
# Alle mit Determinante +1.
DREHUNG = {
    'vorn': ((0, 1, 0), (0, 0, 1), (1, 0, 0)),          # +x (nach hinten) wird oben
    'hinten': ((0, 1, 0), (0, 0, -1), (-1, 0, 0)),      # -x (nach vorn) wird oben
    'lehre': ((0, 1, 0), (0, 0, -1), (-1, 0, 0)),       # wie hinten: Oberseite aufs Bett, Zapfen oben
    'stift': ((1, 0, 0), (0, 1, 0), (0, 0, 1)),         # Achse waagerecht, Fläche unten
    'klotz': ((0, 1, 0), (0, 0, 1), (1, 0, 0)),         # wie vorn: Loch senkrecht (Rev. 42)
    'abdeckung_links': ((0, 0, 1), (-1, 0, 0), (0, -1, 0)),
    'abdeckung_rechts': ((0, 0, 1), (1, 0, 0), (0, 1, 0)),
}


# --- Netze aus dem Aufzeichner ------------------------------------------------------

def segmente(d):
    """Anzahl Strecken eines Kreises Ø d, Sehnenabstand höchstens SEHNE."""
    r = d / 2
    if r <= SEHNE:
        return 8
    return max(16, int(math.ceil(math.pi / math.acos(1 - SEHNE / r))))


def achsen_matrix(achse, quer):
    """3 × 4-Matrix, die (u, v, w) eines Körpers längs z nach (quer[0], quer[1], achse)
    legt."""
    m = np.zeros((3, 4))
    m['xyz'.index(quer[0]), 0] = 1
    m['xyz'.index(quer[1]), 1] = 1
    m['xyz'.index(achse), 2] = 1
    return m


def form_netz(form, grenze):
    """Ein Quader, Zylinder (auch Rohr) oder Prisma als Manifold, Maße in mm.
    grenze: (lo, hi) des Teils, begrenzt durchgehende Löcher."""
    art = form[0]
    if art == 'box':
        _, bx, by, bz = form
        return mf.Manifold.cube([bx[1] - bx[0], by[1] - by[0], bz[1] - bz[0]]).translate(
            [bx[0], by[0], bz[0]])
    if art == 'zyl':
        _, achse, mitte, d, di, (a0, a1) = form
        a0, a1 = max(a0, grenze[0][achse] - 1), min(a1, grenze[1][achse] + 1)
        if a1 <= a0:
            return None
        quer = [m for m in 'xyz' if m != achse]
        k = mf.Manifold.cylinder(a1 - a0, d / 2, quality=segmente(d))
        if di:
            k = k - mf.Manifold.cylinder(a1 - a0, di / 2, quality=segmente(di))
        k = k.translate([mitte[quer[0]], mitte[quer[1]], a0])
        return k.transform(achsen_matrix(achse, quer))
    _, achse, quer, poly, (a0, a1) = form
    flaeche = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(poly, poly[1:] + poly[:1]))
    pts = poly if flaeche > 0 else poly[::-1]
    k = mf.Manifold.extrude(mf.CrossSection([pts]), a1 - a0).translate([0, 0, a0])
    return k.transform(achsen_matrix(achse, quer))


def teil_netz(teil):
    """Vereinigen und Abziehen in der Reihenfolge des Skripts, wie im_teil()."""
    grenze = pruefen.aabb(teil)
    k = None
    for op, form, name in teil.ops:
        f = form_netz(form, grenze)
        if f is None:
            continue
        if op in ('NEU', 'DAZU'):
            k = f if k is None else k + f
        elif k is not None:
            k = k - f
    if k is None or k.status() != mf.Error.NoError or k.is_empty():
        sys.exit('{}: Netz ungültig ({})'.format(teil.name, None if k is None else k.status()))
    return k


def vergleichen(teil, k):
    """Stichproben: liegt ein Punkt im Netz genau dann, wenn er im Teil liegt?
    Punkte näher als 0,02 mm an einer Fläche zählen nicht (Kreise sind Vielecke)."""
    lo, hi = pruefen.aabb(teil)
    zufall = random.Random(teil.name)
    pts = [{m: zufall.uniform(lo[m] - 0.5, hi[m] + 0.5) for m in 'xyz'}
           for _ in range(STICHPROBEN)]
    feld = np.array([[p['x'], p['y'], p['z']] for p in pts])
    wn = k.winding_number(feld)
    falsch = 0
    for p, w in zip(pts, wn):
        if (w != 0) != pruefen.im_teil(teil, p):
            nah = any((pruefen.im_teil(teil, {**p, m: p[m] + s}) != pruefen.im_teil(teil, p))
                      for m in 'xyz' for s in (-0.02, 0.02))
            if not nah:
                falsch += 1
    if falsch:
        sys.exit('{}: {} von {} Stichproben weichen vom Modell ab'
                 .format(teil.name, falsch, STICHPROBEN))


def art(name):
    if name.startswith('Wickelrahmen_vorn_'):
        return 'vorn'
    if name.startswith('Wickelrahmen_hinten_'):
        return 'hinten'
    if name.startswith('Wickelrahmen_Stift_'):
        return 'stift'
    if name.startswith('Wickelrahmen_Klotz_'):
        return 'klotz'
    if name.startswith('Wickelrahmen_Abdeckung_'):
        return 'abdeckung_' + ('links' if name.endswith('links') else 'rechts')
    if name == 'Bohrlehre_Wickelrahmen':
        return 'lehre'
    return None


def in_drucklage(name, k):
    """Gedreht, Unterseite auf z = 0, Mitte der Grundfläche im Nullpunkt. Gibt das Netz
    und die Abbildung von Modellpunkten (n × 3) in die Drucklage zurück."""
    r = np.array(DREHUNG[art(name)], dtype=float)
    assert abs(np.linalg.det(r) - 1) < 1e-9, name
    k = k.transform(np.hstack([r, np.zeros((3, 1))]))
    (x0, y0, z0, x1, y1, z1) = k.bounding_box()
    t = np.array([-(x0 + x1) / 2, -(y0 + y1) / 2, -z0])
    return k.translate(list(t)), lambda p: np.asarray(p, dtype=float) @ r.T + t


# Ausnahmen beim Überhang (Rev. 38): Brückenschichten über der Mutterntasche (5,8 mm) und die
# Stufen der Senkung (je Schicht 0,2 mm, also 45°). Beides prüft pruefen.py, verschraubung()
BRUECKEN = ('_Mutter', '_Bruecke', '_Senkung_')


def erlaubt(teil, abbildung):
    """Quader (lo, hi) in Drucklage um die Schritte des Teils, deren Name auf eine Ausnahme
    in BRUECKEN zeigt."""
    out = []
    for op, form, name in teil.ops:
        if op != 'WEG' or not any(b in name for b in BRUECKEN):
            continue
        h = pruefen.huelle(form)
        ecken = abbildung([[x, y, z] for x in h['x'] for y in h['y'] for z in h['z']])
        out.append((ecken.min(axis=0) - 0.01, ecken.max(axis=0) + 0.01))
    return out


def ueberhang(k, ausnahmen=()):
    """Fläche (mm²) nach unten zeigender Dreiecke, die flacher als 45° sind und nicht
    ganz auf dem Bett liegen (45° selbst ist erlaubt, wie in pruefen.py), ohne und mit den
    Dreiecken in den Quadern `ausnahmen` (Brücken, Senkung): (Fehler, Ausnahmen)."""
    m = k.to_mesh64()
    v = np.asarray(m.vert_properties)[:, :3]
    t = np.asarray(m.tri_verts)
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
    n = np.cross(b - a, c - a)
    laenge = np.maximum(np.linalg.norm(n, axis=1), 1e-12)
    oben = np.maximum(np.maximum(a[:, 2], b[:, 2]), c[:, 2])
    sel = (n[:, 2] / laenge < -math.cos(math.radians(45)) - 1e-6) & (oben > 1e-6)
    mitte = (a + b + c) / 3
    aus = np.zeros(len(t), dtype=bool)
    for lo, hi in ausnahmen:
        aus |= np.all((mitte >= lo) & (mitte <= hi), axis=1)
    return float((laenge[sel & ~aus] / 2).sum()), float((laenge[sel & aus] / 2).sum())


# --- Anordnung auf den Platten ------------------------------------------------------

class Lage:
    """Ein Teil in Drucklage, um die senkrechte Achse gedreht (0, 90, 180, 270°)."""

    def __init__(self, name, k, grad):
        self.name, self.grad = name, grad
        k = k.rotate([0, 0, grad])
        (x0, y0, z0, x1, y1, z1) = k.bounding_box()
        self.k = k.translate([-(x0 + x1) / 2, -(y0 + y1) / 2, -z0])
        self.b, self.t, self.h = x1 - x0, y1 - y0, z1 - z0
        self.umriss = self.k.project()
        self._maske = None

    def maske(self):
        """Zellen (Raster), die der um LUFT/2 vergrößerte Umriss berührt, und ein Ring
        von KONTAKT mm darum. Ursprung: linke untere Ecke des Umrisses minus rand."""
        if self._maske is None:
            rand = LUFT / 2 + KONTAKT + RASTER
            n = (int(math.ceil((self.t + 2 * rand) / RASTER)),
                 int(math.ceil((self.b + 2 * rand) / RASTER)))
            jj, ii = np.meshgrid(np.arange(n[1]), np.arange(n[0]))
            x = -self.b / 2 - rand + (jj + 0.5) * RASTER
            y = -self.t / 2 - rand + (ii + 0.5) * RASTER
            pts = np.column_stack([x.ravel(), y.ravel()])
            gross = self.umriss.offset(LUFT / 2 + RASTER * 0.75, mf.JoinType.Round)
            ring = self.umriss.offset(LUFT / 2 + RASTER * 0.75 + KONTAKT, mf.JoinType.Round)
            m = (np.asarray(gross.winding_number(pts)) != 0).reshape(n).astype(np.float64)
            r = (np.asarray(ring.winding_number(pts)) != 0).reshape(n).astype(np.float64) - m
            self._maske = m, r, rand
        return self._maske


class Platte:
    def __init__(self, name):
        self.name = name
        n = int(round(BETT / RASTER))
        self.belegt = np.zeros((n, n))
        # Rand der Platte als Wand, an die sich die Teile anlegen (berührt keine Maske)
        w = int((RAND - LUFT / 2 - RASTER) / RASTER)
        self.wand = np.zeros((n, n))
        self.wand[:w, :] = self.wand[-w:, :] = self.wand[:, :w] = self.wand[:, -w:] = 1
        self.teile = []         # (Lage, Mitte x, Mitte y) in Plattenkoordinaten

    def platz(self, lage):
        """Beste Stelle für das Teil oder None: möglichst viel Kontakt zu Rand und
        anderen Teilen (die L-Formen schachteln sich), dann vorn, dann links.
        Überdeckung und Kontakt für alle Verschiebungen auf einmal per FFT."""
        m, ring, rand = lage.maske()
        n = self.belegt.shape[0]
        if m.shape[0] > n or m.shape[1] > n:
            return None

        def korrelation(a, maske):
            fm = np.zeros((n, n))
            fm[:maske.shape[0], :maske.shape[1]] = maske
            return np.fft.irfft2(np.fft.rfft2(a) * np.conj(np.fft.rfft2(fm)), s=(n, n))
        ueber = korrelation(self.belegt, m)
        kontakt = korrelation(np.minimum(self.belegt + self.wand, 1), ring)
        # Verschiebung (i, j): Maskenzelle (a, b) liegt auf Plattenzelle (i + a, j + b)
        i = np.arange(n)[:, None]
        j = np.arange(n)[None, :]
        x0 = j * RASTER + rand            # linke Kante des Umrisses
        y0 = i * RASTER + rand
        ok = ((ueber < 0.5) & (x0 >= RAND) & (y0 >= RAND)
              & (x0 + lage.b <= BETT - RAND) & (y0 + lage.t <= BETT - RAND)
              & (i + m.shape[0] <= n) & (j + m.shape[1] <= n))
        if not ok.any():
            return None
        kand = np.argwhere(ok)
        k = kontakt[ok] / max(ring.sum(), 1)            # Anteil des Rings mit Kontakt
        wertung = -np.round(k, 3) * 1e6 + (kand[:, 0] * RASTER + lage.t) * 300 + kand[:, 1] * RASTER
        best = np.argmin(wertung)
        return wertung[best], tuple(kand[best])

    def setzen(self, lage, stelle):
        m, _, rand = lage.maske()
        i, j = stelle
        self.belegt[i:i + m.shape[0], j:j + m.shape[1]] += m
        self.teile.append((lage, j * RASTER + rand + lage.b / 2, i * RASTER + rand + lage.t / 2))


def block(namen, netze, spalten):
    """Kleinteile im Raster als ein Netz für die Anordnung, dazu die Mitte jedes Teils
    relativ zur Mitte des Blocks."""
    bb = [netze[n].bounding_box() for n in namen]
    b = max(x[3] - x[0] for x in bb) + LUFT
    t = max(x[4] - x[1] for x in bb) + LUFT
    zeilen = int(math.ceil(len(namen) / spalten))
    mitten = {n: ((k % spalten - (spalten - 1) / 2) * b, (k // spalten - (zeilen - 1) / 2) * t)
              for k, n in enumerate(namen)}
    k = mf.Manifold.batch_boolean([netze[n].translate([mitten[n][0], mitten[n][1], 0])
                                   for n in namen], mf.OpType.Add)
    return k, mitten


def anordnen(netze):
    """Verteilt die Teile (Name -> Netz in Drucklage) auf Platten.

    Je Gruppe aus PLATTEN legt sie die Teile nacheinander dorthin, wo sie am
    meisten Kontakt haben. Das Ergebnis hängt von der Reihenfolge ab: Sie
    probiert deshalb die Reihenfolgen innerhalb jedes Präfixes durch (Blöcke
    bleiben ein Teil) und nimmt die mit den wenigsten Platten, bei Gleichstand
    die erste, also die nach Fläche absteigend. Braucht eine Lage mehr als
    eine Platte, die ohne die Teile aus AUSLAGERN aber nicht, kommen diese auf
    eine eigene Platte (beim 30-cm-Rahmen die langen Abdeckstreifen)."""
    gedreht = {}

    def lagen(name, k):
        if name not in gedreht:
            (x0, y0, _, x1, y1, _) = k.bounding_box()
            winkel = (0, 90, 180, 270)
            if max(x1 - x0, y1 - y0) > BETT - 2 * RAND:
                winkel += (45, 135, 225, 315)       # zu lang für gerade: diagonal
            gedreht[name] = [Lage(name, k, g) for g in winkel]
        return gedreht[name]

    def setzen(gruppe, titel, name, k, mitglieder):
        for neu in (False, True):
            if neu:
                gruppe.append(Platte(titel if not gruppe else '{} {}'.format(titel, len(gruppe) + 1)))
            for p in (gruppe[-1:] if neu else gruppe):
                bestes = None
                for lage in lagen(name, k):
                    r = p.platz(lage)
                    if r and (bestes is None or r[0] < bestes[0]):
                        bestes = (r[0], lage, r[1])
                if bestes:
                    p.setzen(bestes[1], bestes[2])
                    if mitglieder:
                        aufloesen(p, mitglieder)
                    return
        sys.exit('{} passt auf keine Platte'.format(name))

    def aufloesen(p, mitglieder):
        """Den eben gesetzten Block durch seine Teile ersetzen."""
        lage, cx, cy = p.teile.pop()
        w = math.radians(lage.grad)
        for n, (dx, dy) in mitglieder.items():
            p.teile.append((Lage(n, netze[n], lage.grad),
                            cx + dx * math.cos(w) - dy * math.sin(w),
                            cy + dx * math.sin(w) + dy * math.cos(w)))

    def flaeche(name):
        (x0, y0, _, x1, y1, _) = netze[name].bounding_box()
        return (x1 - x0) * (y1 - y0)

    def suchen(titel, folgen):
        beste = []
        for kombi in itertools.product(*(itertools.permutations(f) for f in folgen)):
            gruppe = []
            for teil in itertools.chain(*kombi):
                setzen(gruppe, titel, *teil)
            if not beste or len(gruppe) < len(beste):
                beste = gruppe
            if len(beste) == 1:
                break
        return beste

    platten = []
    ausgelagert = []
    for titel, praefixe in PLATTEN:
        folgen = []                 # je Präfix die Teile (Name, Netz, Blockmitglieder)
        for praefix in praefixe:
            namen = sorted((n for n in netze if n.startswith(praefix)), key=flaeche, reverse=True)
            if praefix in BLOECKE:
                namen.sort(key=lambda n: (flaeche(n), n))
                k, mitten = block(namen, netze, BLOECKE[praefix])
                folgen.append([(praefix + 'Block', k, mitten)])
            elif namen:
                folgen.append([(n, netze[n], None) for n in namen])
        beste = suchen(titel, folgen)
        aus = [f for f in folgen if f[0][0].startswith(AUSLAGERN[0])]
        if len(beste) > 1 and aus:
            # Ohne die Streifen passt die Lage vielleicht auf eine Platte
            ohne = suchen(titel, [f for f in folgen if f not in aus])
            if len(ohne) < len(beste):
                beste = ohne
                ausgelagert += aus
        platten += beste
    if ausgelagert:
        platten += suchen(AUSLAGERN[1], ausgelagert)
    fehlt = [n for n in netze if not any(n.startswith(x) for _, pr in PLATTEN for x in pr)]
    if fehlt:
        sys.exit('keiner Platte zugeordnet: ' + ', '.join(fehlt))
    return platten


def anordnung_pruefen(platten):
    """Exakt mit den Umrissen: im Plattenrand, Abstand zwischen den Teilen."""
    for p in platten:
        umrisse = []
        for lage, cx, cy in p.teile:
            u = lage.umriss.translate([cx, cy])
            x0, y0, x1, y1 = u.bounds()
            if x0 < RAND - 1e-6 or y0 < RAND - 1e-6 or x1 > BETT - RAND + 1e-6 or y1 > BETT - RAND + 1e-6:
                sys.exit('{}: {} ragt über den Rand'.format(p.name, lage.name))
            umrisse.append((lage.name, u.offset(LUFT / 2 - 0.01, mf.JoinType.Round)))
        for a in range(len(umrisse)):
            for b in range(a + 1, len(umrisse)):
                if (umrisse[a][1] ^ umrisse[b][1]).area() > 1e-6:
                    sys.exit('{}: {} und {} näher als {} mm'
                             .format(p.name, umrisse[a][0], umrisse[b][0], LUFT))


def vorschau(platten, pfad, titel):
    """Draufsicht aller Platten als SVG (mm, y nach oben = nach hinten auf dem Bett)."""
    s = 1.6                     # px je mm
    sp = 2 if len(platten) > 1 else 1
    zeilen = int(math.ceil(len(platten) / sp))
    feld = BETT * s + 60
    teile = ['<svg xmlns="http://www.w3.org/2000/svg" width="{:.0f}" height="{:.0f}" '
             'font-family="sans-serif" font-size="11">'.format(sp * feld + 20, zeilen * (feld + 30) + 40),
             '<rect width="100%" height="100%" fill="#fff"/>',
             '<text x="20" y="24" font-size="15">{} – Druckplatten Bambu Lab A1 '
             '(256 × 256 mm, Draufsicht, vorn = unten)</text>'.format(escape(titel))]
    farben = {'vorn': '#7fb3d5', 'hinten': '#f0b27a', 'stift': '#82e0aa', 'klotz': '#48c9b0',
              'abdeckung_links': '#c39bd3', 'abdeckung_rechts': '#c39bd3', 'lehre': '#f7dc6f'}
    for nr, p in enumerate(platten):
        ox = 20 + (nr % sp) * feld
        oy = 50 + (nr // sp) * (feld + 30)
        teile.append('<text x="{}" y="{}" font-size="13" font-weight="bold">Platte {}: {}</text>'
                     .format(ox, oy + 12, nr + 1, escape(p.name)))
        oy += 22
        teile.append('<rect x="{}" y="{}" width="{}" height="{}" fill="#f4f4f4" stroke="#444"/>'
                     .format(ox, oy, BETT * s, BETT * s))
        teile.append('<rect x="{}" y="{}" width="{}" height="{}" fill="none" stroke="#bbb" '
                     'stroke-dasharray="4 3"/>'.format(ox + RAND * s, oy + RAND * s,
                                                      (BETT - 2 * RAND) * s, (BETT - 2 * RAND) * s))
        for lage, cx, cy in p.teile:
            u = lage.umriss.translate([cx, cy])
            d = ''
            for poly in u.to_polygons():
                d += 'M' + ' L'.join('{:.1f},{:.1f}'.format(ox + x * s, oy + (BETT - y) * s)
                                     for x, y in poly) + ' Z '
            teile.append('<path d="{}" fill="{}" fill-rule="evenodd" stroke="#333" '
                         'stroke-width="0.6"/>'.format(d, farben[art(lage.name)]))
            if art(lage.name) in ('vorn', 'hinten'):
                kurz = lage.name.replace('Wickelrahmen_', '').replace('_', ' ')
                tx, ty, grad = text_stelle(u, len(kurz))
                px, py = ox + tx * s, oy + (BETT - ty) * s
                teile.append('<text x="{0:.1f}" y="{1:.1f}" text-anchor="middle" '
                             'dominant-baseline="central" transform="rotate({2} {0:.1f} {1:.1f})">'
                             '{3}</text>'.format(px, py, grad, escape(kurz)))
        arten = [art(lage.name) for lage, _, _ in p.teile]
        zusatz = []
        if 'stift' in arten:
            zusatz.append('{} Steckstifte (grün)'.format(arten.count('stift')))
        if 'klotz' in arten:
            zusatz.append('{} Klötze der Seitenschrauben (türkis)'.format(arten.count('klotz')))
        if any(a.startswith('abdeckung') for a in arten):
            zusatz.append('2 Abdeckstreifen (violett)')
        if 'lehre' in arten:
            zusatz.append('Bohrlehre (gelb)')
        hoch = max(lage.h for lage, _, _ in p.teile)
        zusatz.append('höchstes Teil {:.1f} mm'.format(hoch).replace('.', ','))
        teile.append('<text x="{}" y="{}">{}</text>'.format(ox, oy + BETT * s + 16,
                                                          escape(', '.join(zusatz))))
    teile.append('</svg>')
    with open(pfad, 'w', encoding='utf-8') as f:
        f.write('\n'.join(teile))


def text_stelle(u, zeichen):
    """Stelle für eine Beschriftung im Umriss: Mitte des längsten waagerechten Stücks
    mindestens 4 mm vom Rand, sonst des längsten senkrechten (dann gedreht).
    Gibt (x, y, Grad) zurück."""
    kern = u.offset(-4, mf.JoinType.Miter)
    if kern.is_empty():
        kern = u
    x0, y0, x1, y1 = kern.bounds()
    xs = np.arange(x0, x1 + 1, 1.0)
    ys = np.arange(y0, y1 + 1, 1.0)
    gx, gy = np.meshgrid(xs, ys)
    innen = (np.asarray(kern.winding_number(np.column_stack([gx.ravel(), gy.ravel()]))) != 0
             ).reshape(gx.shape)

    def laengster(feld):
        best = (0, 0, 0)        # Länge, Zeile, Mitte
        for z, zeile in enumerate(feld):
            lauf = 0
            for k, v in enumerate(list(zeile) + [False]):
                if v:
                    lauf += 1
                else:
                    if lauf > best[0]:
                        best = (lauf, z, k - lauf / 2 - 0.5)
                    lauf = 0
        return best
    lw, zw, mw = laengster(innen)
    ls, zs, ms = laengster(innen.T)
    if lw >= zeichen * 3.8 or lw >= ls:
        return xs[0] + mw, ys[zw], 0
    return xs[zs], ys[0] + ms, -90


# --- 3MF für Bambu Studio -----------------------------------------------------------

def spalten(anzahl):
    """Spalten des Plattenrasters wie in Bambu Studio (PartPlateList::compute_colum_count)."""
    wert = math.sqrt(anzahl)
    gerundet = round(wert)
    return int(gerundet + 1 if wert > gerundet else gerundet)


def platten_ursprung(nr, anzahl):
    """Lage der Platte nr (ab 0) in Weltkoordinaten, wie Bambu Studio sie anordnet."""
    sp = spalten(anzahl)
    return (nr % sp) * PLATTEN_ABSTAND, -(nr // sp) * PLATTEN_ABSTAND


def kennung(*teile):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, 'chipread/kastenfalle/' + '/'.join(map(str, teile))))


KOPF = ('<?xml version="1.0" encoding="UTF-8"?>\n'
        '<model unit="millimeter" xml:lang="en-US" '
        'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" '
        'xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" '
        'xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" '
        'requiredextensions="p">\n')
EINHEIT = '1 0 0 0 1 0 0 0 1 0 0 0'


def netz_xml(nr, k):
    m = k.to_mesh64()
    v = np.asarray(m.vert_properties)[:, :3]
    t = np.asarray(m.tri_verts)
    zeilen = [KOPF, ' <metadata name="BambuStudio:3mfVersion">1</metadata>\n <resources>\n',
              '  <object id="{}" p:UUID="{}" type="model">\n   <mesh>\n    <vertices>\n'
              .format(nr, kennung('netz', nr))]
    zeilen += ['     <vertex x="{:.5f}" y="{:.5f}" z="{:.5f}"/>\n'.format(*p) for p in v]
    zeilen.append('    </vertices>\n    <triangles>\n')
    zeilen += ['     <triangle v1="{}" v2="{}" v3="{}"/>\n'.format(*d) for d in t]
    zeilen.append('    </triangles>\n   </mesh>\n  </object>\n </resources>\n <build/>\n</model>\n')
    return ''.join(zeilen)


def schreiben_3mf(pfad, platten, titel, beschreibung=None):
    """Bambu-Studio-Projekt: je Teil ein Objekt (Netz in 3D/Objects, Name, Platte).
    beschreibung: Text für die Metadaten (testbox_3mf.py), sonst der des Wickelrahmens."""
    if beschreibung is None:
        beschreibung = ('Druckteile des Wickelrahmens, erzeugt mit '
                        'cad/Kastenfalle/wickelrahmen_3mf.py aus Kastenfalle.py')
    objekte = []        # (id Netz, id Objekt, Lage, Transformation, Platte)
    for nr, p in enumerate(platten):
        ox, oy = platten_ursprung(nr, len(platten))
        for lage, cx, cy in p.teile:
            n = len(objekte) + 1
            objekte.append((2 * n - 1, 2 * n, lage,
                            '1 0 0 0 1 0 0 0 1 {:.4f} {:.4f} 0'.format(ox + cx, oy + cy), nr))
    modell = [KOPF,
              ' <metadata name="Application">BambuStudio-01.09.00.00</metadata>\n',
              ' <metadata name="BambuStudio:3mfVersion">1</metadata>\n',
              ' <metadata name="Title">{}</metadata>\n'.format(escape(titel)),
              ' <metadata name="Description">{}</metadata>\n'.format(escape(beschreibung)),
              ' <resources>\n']
    for nid, oid, lage, _, _ in objekte:
        modell.append('  <object id="{}" p:UUID="{}" type="model">\n   <components>\n'
                      '    <component p:path="/3D/Objects/object_{}.model" objectid="{}" '
                      'p:UUID="{}" transform="{}"/>\n   </components>\n  </object>\n'
                      .format(oid, kennung('objekt', lage.name), nid, nid,
                              kennung('komponente', lage.name), EINHEIT))
    modell.append(' </resources>\n <build p:UUID="{}">\n'.format(kennung('build', titel)))
    for nid, oid, lage, tr, _ in objekte:
        modell.append('  <item objectid="{}" p:UUID="{}" transform="{}"/>\n'
                      .format(oid, kennung('item', lage.name), tr))
    modell.append(' </build>\n</model>\n')

    rels = ['<?xml version="1.0" encoding="UTF-8"?>\n<Relationships '
            'xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n']
    rels += [' <Relationship Target="/3D/Objects/object_{0}.model" Id="rel-{0}" '
             'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n'.format(nid)
             for nid, _, _, _, _ in objekte]
    rels.append('</Relationships>\n')

    cfg = ['<?xml version="1.0" encoding="UTF-8"?>\n<config>\n']
    for nid, oid, lage, _, _ in objekte:
        name = escape(lage.name, {'"': '&quot;'})
        extra = ''.join('    <metadata key="{}" value="{}"/>\n'.format(k, v)
                        for k, v in OBJEKT_EINSTELLUNGEN.get(art(lage.name), {}).items())
        cfg.append('  <object id="{0}">\n    <metadata key="name" value="{1}"/>\n'
                   '    <metadata key="extruder" value="1"/>\n{3}'
                   '    <part id="{2}" subtype="normal_part">\n'
                   '      <metadata key="name" value="{1}"/>\n'
                   '      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n'
                   '      <mesh_stat edges_fixed="0" degenerate_facets="0" facets_removed="0" '
                   'facets_reversed="0" backwards_edges="0"/>\n'
                   '    </part>\n  </object>\n'.format(oid, name, nid, extra))
    for nr, p in enumerate(platten):
        cfg.append('  <plate>\n    <metadata key="plater_id" value="{}"/>\n'
                   '    <metadata key="plater_name" value="{}"/>\n'
                   '    <metadata key="locked" value="false"/>\n'
                   .format(nr + 1, escape(p.name, {'"': '&quot;'})))
        for nid, oid, lage, _, pnr in objekte:
            if pnr == nr:
                cfg.append('    <model_instance>\n      <metadata key="object_id" value="{}"/>\n'
                           '      <metadata key="instance_id" value="0"/>\n'
                           '      <metadata key="identify_id" value="{}"/>\n'
                           '    </model_instance>\n'.format(oid, 100 + oid))
        cfg.append('  </plate>\n')
    cfg.append('  <assemble>\n')
    cfg += ['   <assemble_item object_id="{}" instance_id="0" transform="{}" offset="0 0 0" />\n'
            .format(oid, tr) for _, oid, _, tr, _ in objekte]
    cfg.append('  </assemble>\n</config>\n')

    typen = ('<?xml version="1.0" encoding="UTF-8"?>\n<Types '
             'xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n'
             ' <Default Extension="rels" '
             'ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n'
             ' <Default Extension="model" '
             'ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>\n'
             ' <Default Extension="png" ContentType="image/png"/>\n</Types>\n')
    wurzel = ('<?xml version="1.0" encoding="UTF-8"?>\n<Relationships '
              'xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
              ' <Relationship Target="/3D/3dmodel.model" Id="rel-1" '
              'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n'
              '</Relationships>\n')
    # feste Zeitstempel, damit die Datei bei gleichem Modell gleich bleibt
    def eintrag(z, name, text):
        info = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
        info.compress_type = zipfile.ZIP_DEFLATED
        z.writestr(info, text.encode('utf-8'))
    with zipfile.ZipFile(pfad, 'w') as z:
        eintrag(z, '[Content_Types].xml', typen)
        eintrag(z, '_rels/.rels', wurzel)
        eintrag(z, '3D/3dmodel.model', ''.join(modell))
        eintrag(z, '3D/_rels/3dmodel.model.rels', ''.join(rels))
        for nid, _, lage, _, _ in objekte:
            eintrag(z, '3D/Objects/object_{}.model'.format(nid), netz_xml(nid, lage.k))
        eintrag(z, 'Metadata/model_settings.config', ''.join(cfg))
    return objekte


def lesen_pruefen(pfad, objekte, platten):
    """Die geschriebene Datei wieder lesen: XML gültig, Netze geschlossen und gleich groß
    wie vorher, jedes Objekt auf seiner Platte."""
    import xml.etree.ElementTree as ET
    ns = {'m': 'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'}
    with zipfile.ZipFile(pfad) as z:
        haupt = ET.fromstring(z.read('3D/3dmodel.model'))
        ET.fromstring(z.read('Metadata/model_settings.config'))
        ET.fromstring(z.read('3D/_rels/3dmodel.model.rels'))
        items = {int(i.get('objectid')): [float(x) for x in i.get('transform').split()]
                 for i in haupt.find('m:build', ns)}
        for nid, oid, lage, _, pnr in objekte:
            obj = ET.fromstring(z.read('3D/Objects/object_{}.model'.format(nid)))
            mesh = obj.find('m:resources/m:object/m:mesh', ns)
            v = np.array([[float(p.get(a)) for a in 'xyz'] for p in mesh.find('m:vertices', ns)])
            t = np.array([[int(d.get(a)) for a in ('v1', 'v2', 'v3')]
                          for d in mesh.find('m:triangles', ns)])
            kanten = {}
            for d in t:
                for a in range(3):
                    kanten[(d[a], d[(a + 1) % 3])] = kanten.get((d[a], d[(a + 1) % 3]), 0) + 1
            offen = sum(1 for (a, b), n in kanten.items() if n != 1 or kanten.get((b, a)) != 1)
            vol = np.einsum('ij,ij->i', v[t[:, 0]], np.cross(v[t[:, 1]], v[t[:, 2]])).sum() / 6
            if offen or abs(vol - lage.k.volume()) > 1e-3 * lage.k.volume():
                sys.exit('{}: in der 3MF {} offene Kanten, Volumen {:.1f} statt {:.1f}'
                         .format(lage.name, offen, vol, lage.k.volume()))
            tr = items[oid]
            ox, oy = platten_ursprung(pnr, len(platten))
            x = v[:, 0] + tr[9] - ox
            y = v[:, 1] + tr[10] - oy
            if (x.min() < RAND - 1e-3 or y.min() < RAND - 1e-3 or x.max() > BETT - RAND + 1e-3
                    or y.max() > BETT - RAND + 1e-3 or abs(v[:, 2].min()) > 1e-6):
                sys.exit('{}: liegt in der 3MF nicht auf Platte {}'.format(lage.name, pnr + 1))


def rahmen_pruefen(kf, b, ev, werte):
    """Die Prüfungen des Rahmens aus pruefen.py (Überhang in Schnitten, Feder in Nut,
    Klebeflächen, Schwalbenschwänze und Stifte, seit 17.12.2026 auch Schrauben und
    Bohrlehre). Ausgabe nur bei Fehlern."""
    text = io.StringIO()
    with contextlib.redirect_stdout(text):
        fehler = (pruefen.wickelrahmen_druck(b, werte) + pruefen.klebeflaechen(b, werte)
                  + pruefen.steckverbindungen(kf, b, ev) + pruefen.verschraubung(kf, b, ev))
    if fehler:
        print(text.getvalue())
        sys.exit('{} Fehler in den Prüfungen des Wickelrahmens'.format(fehler))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--innen-h', type=float, default=None,
                    help='Innenhöhe in mm, aus der der Rahmen folgt (Modell: innen_h = 250). '
                         'Für einen zweiten, höheren Rahmen außerhalb der Falle, z. B. 300')
    ap.add_argument('--breiter', type=float, default=None,
                    help='Rahmen so viele mm breiter als im Modell (sr_breiter, je Seite die Hälfte weiter '
                         'außen in der Vertiefung; Modell seit Rev. 42: 0, Rev. 41: 23)')
    arg = ap.parse_args()
    kf = pruefen.laden()

    def setzen(name, wert):
        basis = next(e for e in kf.PARAMETER if e[0] == name)
        if wert is None or abs(wert - float(basis[1].split()[0])) <= 1e-9:
            return False
        kf.PARAMETER = [(name, '{:g} mm'.format(wert)) + tuple(e[2:]) if e[0] == name else e
                        for e in kf.PARAMETER]
        return True

    marken, zusatz = [], ''
    if setzen('innen_h', arg.innen_h):
        marken.append('{:g}cm'.format(arg.innen_h / 10).replace('.', ','))
        zusatz += ' ' + marken[-1].replace('cm', ' cm')
    if setzen('sr_breiter', arg.breiter):
        marken.append('{:g}mm_breiter'.format(arg.breiter).replace('.', ','))
        zusatz += '{} {:g} mm breiter'.format(',' if zusatz else '', arg.breiter).replace('.', ',')
    datei, vorschau_datei = DATEI, VORSCHAU
    if marken:
        datei = DATEI.replace('Wickelrahmen_', 'Wickelrahmen_{}_'.format('_'.join(marken)))
        vorschau_datei = VORSCHAU.replace('Wickelrahmen_', 'Wickelrahmen_{}_'.format('_'.join(marken)))
    ev, werte = pruefen.auswerter(kf)
    b = pruefen.modell(kf, ev)
    titel = 'Wickelrahmen{} Napfspule Rev. {}'.format(zusatz, kf.REVISION)
    rahmen_pruefen(kf, b, ev, werte)
    netze = {}
    print('{}: innen_h {:g} mm, sr_breiter {:g} mm, Netze aus dem Modell'.format(
        titel, werte['innen_h'], werte['sr_breiter']))
    for name, teil in b.teile.items():
        if not art(name):
            continue
        k = teil_netz(teil)
        vergleichen(teil, k)
        lo, hi = pruefen.aabb(teil)
        bb = k.bounding_box()
        if max(max(abs(bb[i] - lo[m]), abs(bb[3 + i] - hi[m])) for i, m in enumerate('xyz')) > 1e-3:
            sys.exit('{}: Maße weichen von der Hülle in pruefen.py ab'.format(name))
        p, abbildung = in_drucklage(name, k)
        u, bruecke = ueberhang(p, erlaubt(teil, abbildung))
        if u > 0.01:
            sys.exit('{}: {:.1f} mm² hängen in Drucklage über'.format(name, u))
        netze[name] = p
        x0, y0, z0, x1, y1, z1 = p.bounding_box()
        print('  {:34s} {:6.1f} × {:5.1f} × {:4.1f} mm, {:5.1f} cm³, {} Dreiecke{}'
              .format(name, x1 - x0, y1 - y0, z1 - z0, p.volume() / 1000, p.num_tri(),
                      ', {:.0f} mm² Brücken/Senkung'.format(bruecke) if bruecke > 0.01 else ''))
    stifte = sorted(n for n in netze if art(n) == 'stift')
    for r in range(RESERVE_STIFTE):
        netze['Wickelrahmen_Stift_Reserve_{}'.format(r + 1)] = netze[stifte[0]]
    print('  dazu {} Steckstifte als Reserve'.format(RESERVE_STIFTE))
    nw = werte['ns_w']
    print('  Drahtmitte {:.1f} × {:.1f} mm, lichte Öffnung {:.1f} × {:.1f} mm, Wickelbrett {:g} × {:g} mm'
          .format(2 * werte['nw_yi'] + nw, werte['nw_oi'] - werte['nw_ui'] + nw,
                  2 * werte['sr_iy'], werte['sr_oi'] - werte['sr_ui'], *kf.wickelbrett(b)))
    platten = anordnen(netze)
    if zusatz:
        for p in platten:
            p.name += zusatz
    anordnung_pruefen(platten)
    os.makedirs(AUSGABE, exist_ok=True)
    pfad = os.path.join(AUSGABE, datei)
    objekte = schreiben_3mf(pfad, platten, titel)
    lesen_pruefen(pfad, objekte, platten)
    vorschau(platten, os.path.join(AUSGABE, vorschau_datei), titel)
    print('Platten (Bambu Lab A1, {:.0f} × {:.0f} mm, {:.0f} mm Rand, {:.0f} mm Abstand):'
          .format(BETT, BETT, RAND, LUFT))
    for nr, p in enumerate(platten):
        vol = sum(lage.k.volume() for lage, _, _ in p.teile) / 1000
        hoch = max(lage.h for lage, _, _ in p.teile)
        schraeg = [lage.name for lage, _, _ in p.teile if lage.grad % 90]
        print('  Platte {}: {} – {} Teile, {:.0f} cm³ Volumen, bis {:.1f} mm hoch{}'
              .format(nr + 1, p.name, len(p.teile), vol, hoch,
                      ', diagonal: ' + ', '.join(schraeg) if schraeg else ''))
    print('geschrieben: {} ({:.0f} kB) und {}'.format(
        os.path.relpath(pfad, HIER), os.path.getsize(pfad) / 1024, os.path.join('druck', vorschau_datei)))


if __name__ == '__main__':
    main()
