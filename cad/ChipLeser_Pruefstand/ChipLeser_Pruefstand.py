# ChipLeser_Pruefstand.py – Prüfstand für 134,2-kHz-FDX-B-Lesemodule
#
# Erzeugt ein neues Dokument (Bauteil, drei Druckkörper + ausgeblendete Lehre):
#   - Pruefstand: Grundplatte mit
#       * stehendem Antennenhalter (Nut 100,5 mm lang, Antennendicke angenommen),
#       * Messschiene mit eingravierter mm-Skala bis 200 mm.
#   - Elektroniktraeger: freistehende Platte hinter der Antenne, so weit die
#     Zuleitung reicht. So bleiben die Leiterplatten aus dem Feld, und die
#     Schiene nutzt die ganze Druckfläche. Darauf:
#       * Halter für ein Lesemodul der WL-134-Bauart: vier Eckauflagen,
#         Bauteilseite oben, mit Klebeband fixiert,
#       * vier Domen für den ESP32 von ideaspark (58,4 x 31,4 mm, Löcher Ø 3).
#   - Schlitten: läuft in der Schiene und trägt den Test-Transponder in einer
#     Kreuznut (längs oder quer zur Antennenachse) auf Höhe der Antennenmitte.
#     Abgelesen wird an der Hinterkante des Zeigers, sie liegt genau über der
#     Chipmitte. Der Skalenwert ist der Abstand Chipmitte bis Antennenebene.
#   - Bohrlehre_ESP32 (ausgeblendet): Lochbild des ESP32 zum Probedruck, bevor
#     die große Platte gedruckt wird.
#
# Koordinaten: Antennenebene bei x = 0, der Schlitten fährt in +x weg,
# Antennenachse = x-Achse, z = 0 ist die Plattenunterseite.
#
# Alle Maße sind User-Parameter (Ändern -> Parameter). Lage und Höhe der
# Quader und Zylinder hängen über Skizzenbemaßungen an den Parametern und
# bauen sich live um. Ausnahme: Skalenstriche und -zahlen werden beim
# Skriptlauf gesetzt, nach Änderungen an Kanal oder Skala neu ausführen.
#
# Daneben gehört die gleichnamige .manifest-Datei.

import adsk.core, adsk.fusion, traceback, math

SKRIPT_NAME = 'ChipLeser_Pruefstand'   # = Dateiname des Skripts
REVISION = 7                           # bei jeder Änderung hochzählen
# r2: ESP32-Lochbild als eigene Mittenabstände; r1 (27,0 x 54,0) war laut
#     Bohrlehre ca. 0,2 mm zu groß, die Platine wurde verspannt.
# r3: Lesemodul rastet ein. Stiftleisten J1 (6-polig) und J3 (2-polig) zeigen
#     nach oben und liegen an den Kanten ±x, die Rastarme an den freien
#     Kanten ±y. Modul tiefer (12 mm), Eckauflagen 1,5 mm.
# r4: Umbau auf die 100 x 100-mm-Antenne. Halter und Pfosten größer, Schlitten
#     länger, Elektronik auf eigenem Träger, Skala bis 200 mm statt 145 mm.
# r5: Antenne 97 x 97 mm laut Bestellung. Modul ist WL-134-Bauart: Tantal-Elkos
#     und Quarz reichen bis an die Kanten, darum Bauteilseite oben und keine
#     Rastarme. Eckauflagen 3 mm, die Rückseite ist dort frei.
# r6: Antennennut 100,5 mm statt 97,4 mm lang (Vorgabe 08.11.2026, sonst biegt
#     sich die Antenne). Modulplatine laut Nutzer 33 x 33 mm statt 36 mm.
# r7: Neuer Materialblock (27.11.2026, gleich in allen Skripten, cad/standardbloecke.py).
#     In Fusion fand der alte Block kein Material, alle Körper blieben Stahl (Napfstation
#     Rev. 20). Jetzt Suche mit englischen und deutschen Namen, Dichte auf den Tabellenwert
#     gestellt und am Körper nachgemessen, Probleme mit "!" oben im Validierungsbericht,
#     Material und Dichte je Körper. Geometrie unverändert, nichts neu drucken.

BAURAUM_MM = 256.0                     # Bambu Lab A1
EPS = 1e-6                             # cm

# (Name, Ausdruck, Einheit, Kommentar). Kaufteilmaße sind Händler- bzw.
# Nutzerangaben und ungeprüft, bis sie am realen Teil gemessen sind.
PARAMETER = [
    # Spiele (druckgerecht.md), diametral
    ('spiel_press',  '0.05 mm', 'mm', 'Presspassung, diametral'),
    ('spiel_gleit',  '0.2 mm',  'mm', 'Gleitpassung, diametral'),
    ('spiel_locker', '0.4 mm',  'mm', 'Montagespiel: Antennennut, Modultasche, Schlitten im Kanal'),
    # Antenne (Händler, Nutzerangabe, ungemessen)
    ('nut_l', '100.5 mm', 'mm', 'Antennennut innen, Pfosten bis Pfosten (Vorgabe, bei 97,4 mm bog sich die Antenne)'),
    ('ant_h', '97 mm', 'mm', 'Antenne außen, senkrecht eingesetzt (bestimmt die Chiphöhe, nachmessen)'),
    ('ant_d', '3 mm',  'mm', 'Antenne Dicke (Annahme, nachmessen)'),
    # Lesemodul WL-134-Bauart (Händler: Text 35 x 36 mm, Foto 33 x 33 mm)
    ('mod_b',       '33 mm',  'mm', 'Lesemodul Platine, Kantenlänge (Nutzerangabe 33 x 33 mm)'),
    ('modul_hoehe', '12 mm',  'mm', 'Plattenoberseite bis Unterseite Modulplatine'),
    ('mod_wand',    '2 mm',   'mm', 'Wand der Eckauflagen außen um die Platine'),
    ('mod_auflage', '3 mm',   'mm', 'Eckauflage unter der Platine (Rückseite liegt unten)'),
    ('mod_kragen',  '2.5 mm', 'mm', 'Eckwand über der Auflage (Platine 1,6 mm)'),
    # ESP32 ideaspark (Nutzerangabe)
    ('esp_l',         '58.4 mm', 'mm', 'ESP32-Platine lang (liegt quer zur Schiene)'),
    ('esp_b',         '31.4 mm', 'mm', 'ESP32-Platine breit'),
    ('esp_loch_d',    '3 mm',    'mm', 'ESP32 Bohrungs-Ø'),
    ('esp_abst_l',    '53.8 mm', 'mm', 'Lochmitte–Lochmitte lange Seite (per Bohrlehre bestätigt)'),
    ('esp_abst_b',    '26.8 mm', 'mm', 'Lochmitte–Lochmitte kurze Seite (per Bohrlehre bestätigt)'),
    ('esp_hoehe',     '20 mm',   'mm', 'Plattenoberseite bis Unterseite ESP32 (Platz für Dupont-Buchsen)'),
    ('esp_dom_d',     '5.5 mm',  'mm', 'Dom-Ø'),
    ('esp_kernloch',  '2.2 mm',  'mm', 'Kernloch M2,5 selbstschneidend (M3: 2,6 mm)'),
    ('esp_schraub_t', '8 mm',    'mm', 'Tiefe des Kernlochs'),
    # Grundplatte
    ('platte_d',    '3 mm',   'mm', 'Plattendicke'),
    ('platte_rand', '4 mm',   'mm', 'Plattenrand seitlich neben dem Antennenhalter'),
    ('gesamt_l',    '250 mm', 'mm', 'Länge des Prüfstands (A1-Bauraum 256 mm)'),
    ('bahn_rand',   '20 mm',  'mm', 'Platte hinter dem Antennenhalter, gegen Kippen'),
    # Elektronikträger
    ('elek_abst',   '120 mm', 'mm', 'Abstand hinter dem Prüfstand (nur Lage im Modell, nicht verbunden)'),
    ('elek_b',      '66 mm',  'mm', 'Breite des Elektronikträgers'),
    ('elek_rand',   '3 mm',   'mm', 'Plattenrand vor dem Modulhalter'),
    ('rand_hinten', '3 mm',   'mm', 'Plattenrand hinter dem ESP32'),
    ('abst_esp',    '6 mm',   'mm', 'Modulhalter bis ESP32-Platine'),
    # Antennenhalter
    ('halter_t',  '10 mm', 'mm', 'Dicke des Antennenhalters in Achsrichtung'),
    ('sockel_h',  '8 mm',  'mm', 'Sockelhöhe über der Platte'),
    ('nut_t',     '4 mm',  'mm', 'Tiefe der Antennennut in Sockel und Pfosten'),
    ('pfosten_b', '6 mm',  'mm', 'Pfostenbreite außerhalb der Antenne'),
    ('pfosten_h', '50 mm', 'mm', 'Pfostenhöhe ab Antennenunterkante (oben bleibt die Spule frei)'),
    # Messschiene
    ('kanal_b',  '36 mm',  'mm', 'Kanalbreite für den Schlitten'),
    ('wand_b',   '4 mm',   'mm', 'Führungswand hinten'),
    ('skala_b',  '14 mm',  'mm', 'Skalenleiste vorne'),
    ('wand_h',   '6 mm',   'mm', 'Höhe der Führungswände'),
    ('gravur_t', '0.6 mm', 'mm', 'Tiefe der Skalengravur'),
    # Schlitten
    ('schlitten_l', '30 mm',  'mm', 'Schlittenlänge (Fuß), lang genug für den hohen Mast'),
    ('fuss_h',      '5 mm',   'mm', 'Fußhöhe (unter der Wandoberkante)'),
    ('mast_b',      '14 mm',  'mm', 'Mastbreite quer'),
    ('zeiger_l',    '7 mm',   'mm', 'Schlittenfront bis Chipmitte = Zeigerbreite'),
    ('zeiger_d',    '3 mm',   'mm', 'Zeigerdicke'),
    ('zeiger_luft', '0.6 mm', 'mm', 'Luft zwischen Zeiger und Skalenleiste'),
    ('chip_d',      '2 mm',   'mm', 'Transponder-Ø (2 x 12; 1,4 x 8 passt auch)'),
    ('chip_nut_b',  '2.4 mm', 'mm', 'Breite der Kreuznut'),
    ('chip_nut_t',  '2.4 mm', 'mm', 'Tiefe der Kreuznut'),
    ('messabstand', '100 mm', 'mm', 'Schlittenstellung im Modell: Chipmitte bis Antennenebene'),
]

# Abgeleitete Größen – nicht direkt ändern, sie folgen den Parametern oben.
ABGELEITET = [
    ('ant_unten',   'platte_d + sockel_h - nut_t',      'Antennenunterkante (z)'),
    ('ant_mitte',   'ant_unten + ant_h / 2',            'Antennenmitte = Chipmitte (z)'),
    ('nut_y',       'nut_l / 2',                        'halbe Nutlänge'),
    ('platte_b',    '2 * (nut_y + pfosten_b + platte_rand)', 'Plattenbreite am Antennenhalter'),
    ('x_min',       '-(halter_t / 2 + bahn_rand)',      'Plattenende hinten (x)'),
    ('x_max',       'x_min + gesamt_l',                 'Plattenende vorne (x)'),
    ('x_uebergang', 'halter_t / 2 + 6 mm',              'Übergang breite/schmale Platte (x)'),
    ('elek_x1',     'x_min - elek_abst',                'Elektronikträger, antennenseitige Kante (x)'),
    ('mod_x1',      'elek_x1 - elek_rand - mod_wand',   'Modultasche, antennenseitig (x)'),
    ('mod_x0',      'mod_x1 - (mod_b + spiel_locker)',  'Modultasche, hinten (x)'),
    ('mod_y',       '(mod_b + spiel_locker) / 2',       'halbe Modultasche (y)'),
    ('esp_x1',      'mod_x0 - mod_wand - abst_esp',     'ESP32-Kante, antennenseitig (x)'),
    ('esp_x0',      'esp_x1 - esp_b',                   'ESP32-Kante, hinten (x)'),
    ('esp_xm',      'esp_x1 - esp_b / 2',               'ESP32-Mitte (x), Lochbild symmetrisch dazu'),
    ('elek_x0',     'esp_x0 - rand_hinten',             'Elektronikträger, hintere Kante (x)'),
    ('wand_oben',   'platte_d + wand_h',                'Oberkante Führungswände (z)'),
    ('zeiger_unten', 'wand_oben + zeiger_luft',         'Unterkante Zeiger (z)'),
    ('mast_oben',   'ant_mitte + chip_nut_t - chip_d / 2', 'Oberkante Mast (z)'),
    ('schlitten_x', 'messabstand - zeiger_l',           'Schlittenfront (x)'),
    ('schlitten_y', 'kanal_b / 2 - spiel_locker / 2',   'halbe Schlittenbreite'),
]

NEU = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
DAZU = adsk.fusion.FeatureOperations.JoinFeatureOperation
WEG = adsk.fusion.FeatureOperations.CutFeatureOperation

KOERPER_BASIS = 'Pruefstand'
KOERPER_ELEKTRONIK = 'Elektroniktraeger'
KOERPER_SCHLITTEN = 'Schlitten'


def P(x_cm, y_cm):
    return adsk.core.Point3D.create(x_cm, y_cm, 0)


def VI(ausdruck):
    return adsk.core.ValueInput.createByString(ausdruck)


# --- Materialien (Standardblock, in jedem Skript identisch) ------------------
# Material im Design -> (Dichte in g/cm³, Suchnamen in den Fusion-Bibliotheken).
# Fusion zeigt Material- und Eigenschaftsnamen in der Sprache der Oberfläche,
# deshalb englische und deutsche Suchnamen (Reihenfolge = Vorrang). Leere Liste:
# eigenes Material als Kopie von MATERIAL_BASIS (PLA, PETG, ...). Wird ein
# Bibliotheksmaterial nicht gefunden, entsteht es ebenso als Kopie. Die Dichte
# wird immer auf den Tabellenwert gestellt und am ersten Körper nachgemessen
# (Masse / Volumen, beides in der API in kg und cm³ dokumentiert). Damit stimmt
# die Masse auch dann, wenn die Optik nicht passt. Alles, was nicht wie geplant
# lief, steht im Validierungsbericht mit "!" ganz oben.
# Ändern nur über `python3 cad/standardbloecke.py --von <Skript>` (übernimmt den
# Block in alle Skripte und testet ihn ohne Fusion).
MATERIALIEN = {
    'PLA':           (1.24, []),
    'PETG':          (1.27, []),
    'Polycarbonat':  (1.20, []),
    'Spanplatte':    (0.65, []),
    'Birke-Multiplex': (0.70, []),
    'GFK':           (1.90, []),
    'ABS Plastic':   (1.06, ['ABS Plastic', 'ABS-Kunststoff', 'Kunststoff ABS', 'Plastic ABS', 'ABS']),
    'Copper':        (8.96, ['Copper', 'Kupfer']),
    'Ceramic':       (2.40, ['Ceramic', 'Keramik', 'Porcelain', 'Porzellan']),
    'Glass':         (2.50, ['Glass', 'Glas']),
    'Aluminum 6061': (2.70, ['Aluminum 6061', 'Aluminium 6061', 'Aluminum', 'Aluminium']),
    'Steel':         (7.85, ['Steel', 'Stahl']),
}
MATERIAL_BASIS = 'ABS Plastic'        # Vorlage für Kopien
DICHTE_ID = 'structural_Density'      # ID der Dichte (ihr Name ist übersetzt)
_MAT = {'index': None, 'bibliotheken': '', 'status': {}, 'warnungen': []}


def material_zuweisen(app, design, ziel, name):
    """Setzt das Material `name` (Schlüssel aus MATERIALIEN oder ein Name aus der
    Bibliothek) auf `ziel` (BRepBody oder Component). Gibt das Material zurück,
    None nur, wenn gar keins zugewiesen werden konnte. Bricht nie ab, Probleme
    stehen im Validierungsbericht."""
    try:
        mat = _mat_im_design(design, name)
        neu = mat is None
        if neu:
            mat = _material_anlegen(app, design, ziel, name)
            if mat is None:
                return None
        elif name not in _MAT['status']:
            _MAT['status'][name] = 'war schon im Design'
        ziel.material = mat
        if neu:
            _dichte_einstellen(mat, ziel, name)
        return mat
    except Exception as e:
        _mat_warnung('! {}: Zuweisung gescheitert ({}), Fusion-Standard bleibt'.format(name, e))
        return None


def _material_anlegen(app, design, ziel, name):
    """Kopiert das Material aus der Bibliothek ins Design, sonst eine Kopie der Vorlage."""
    dichte, suchnamen = MATERIALIEN.get(name, (None, [name]))
    if suchnamen:
        treffer = _bibliotheksmaterial(app, suchnamen)
        if treffer:
            _MAT['status'][name] = "'{}' aus {}".format(treffer[0].name, treffer[1])
            return design.materials.addByCopy(treffer[0], name)
        if dichte is None:
            _mat_warnung('! {}: weder in MATERIALIEN noch in der Bibliothek, Fusion-Standard bleibt. '
                         'Bibliotheken: {}'.format(name, _MAT['bibliotheken']))
            return None
    vorlage = _bibliotheksmaterial(app, MATERIALIEN[MATERIAL_BASIS][1])
    if vorlage:
        herkunft = "Kopie von '{}' aus {}".format(vorlage[0].name, vorlage[1])
        vorlage = vorlage[0]
    else:
        vorlage = ziel.material         # Bibliothek unbrauchbar: bisheriges Material kopieren
        herkunft = "Kopie von '{}' (Material des Körpers)".format(vorlage.name)
        _mat_warnung('! {} nicht in der Bibliothek gefunden, Kopien entstehen aus dem Fusion-Standard '
                     '(Masse stimmt, Optik nicht). Bibliotheken: {}'.format(MATERIAL_BASIS, _MAT['bibliotheken']))
    if suchnamen:
        _mat_warnung('{} nicht in der Bibliothek (gesucht: {}), stattdessen {}. Masse stimmt, Optik nicht.'.format(
            name, ', '.join(suchnamen), herkunft))
        if _MAT['index']:
            _mat_warnung('   Bibliotheken: {}. Materialnamen z. B.: {}'.format(_MAT['bibliotheken'], _mat_beispiele()))
    _MAT['status'][name] = herkunft
    return design.materials.addByCopy(vorlage, name)


def _dichte_einstellen(mat, ziel, name):
    """Stellt die Dichte auf den Tabellenwert: am Körper messen, dann im Verhältnis
    skalieren. So ist die Einheit der Eigenschaft egal."""
    soll = MATERIALIEN.get(name, (None,))[0]
    if soll is None:
        return
    try:
        prop, ist = _dichte_eigenschaft(mat), _dichte(ziel.physicalProperties)
        if prop is None or not ist:
            raise ValueError('keine Dichte-Eigenschaft' if prop is None else 'Körper ohne Masse oder Volumen')
        if abs(ist / soll - 1) > 0.005:
            prop.value = prop.value * soll / ist
            _MAT['status'][name] += ', Dichte {:.2f} -> {:.2f} g/cm³'.format(ist, soll)
    except Exception as e:
        _mat_warnung('! {}: Dichte nicht einstellbar ({}), Masse prüfen'.format(name, e))


def _dichte_eigenschaft(mat):
    props = mat.materialProperties
    try:
        p = props.itemById(DICHTE_ID)
    except Exception:
        p = None
    for i in range(0 if p else props.count):
        q = props.item(i)
        if 'density' in (q.id or '').lower() or (q.name or '').lower() in ('density', 'dichte'):
            p = q
            break
    return adsk.core.FloatProperty.cast(p) if p else None


def _dichte(pp):
    """Dichte in g/cm³ aus den physikalischen Eigenschaften (Masse kg, Volumen cm³)."""
    return pp.mass * 1000.0 / pp.volume if pp.volume > 1e-9 else None


def _mat_im_design(design, name):
    try:
        return design.materials.itemByName(name)
    except Exception:
        return None


def _mat_norm(text):
    """Kleinbuchstaben, Satzzeichen als Leerzeichen: 'ABS-Kunststoff' -> 'abs kunststoff'."""
    return ' '.join(''.join(c if c.isalnum() else ' ' for c in str(text).lower()).split())


def _bibliotheksindex(app):
    """Alle Materialien aller geladenen Bibliotheken, einmal je Lauf gelesen."""
    if _MAT['index'] is None:
        _MAT['index'], info = [], []
        try:
            libs = app.materialLibraries
            for k in range(libs.count):
                lib = libs.item(k)
                try:
                    mats, nativ = lib.materials, bool(lib.isNative)
                    for i in range(mats.count):
                        m = mats.item(i)
                        _MAT['index'].append((_mat_norm(m.name), m, "'{}'".format(lib.name), nativ))
                    info.append("'{}' ({} Materialien{})".format(lib.name, mats.count,
                                                                ', mitgeliefert' if nativ else ''))
                except Exception as e:
                    info.append("'{}' (nicht lesbar: {})".format(lib.name, e))
        except Exception as e:
            info.append('materialLibraries nicht lesbar: {}'.format(e))
        _MAT['bibliotheken'] = ', '.join(info) or 'keine geladen'
    return _MAT['index']


def _bibliotheksmaterial(app, suchnamen):
    """(Material, Bibliothek) zum ersten passenden Suchnamen oder None. Je Suchname:
    gleicher Name (ohne Groß-/Kleinschreibung und Satzzeichen), dann alle Wörter
    enthalten, dann (ab 5 Zeichen) als Teilwort. Mitgelieferte Bibliotheken und
    kürzere Namen gehen vor ('Copper' vor 'Copper Alloy')."""
    index = _bibliotheksindex(app)
    for s in suchnamen:
        n = _mat_norm(s)
        w = set(n.split())
        for passt in (lambda m: m == n, lambda m: w <= set(m.split()), lambda m: len(n) >= 5 and n in m):
            treffer = [e for e in index if passt(e[0])]
            if treffer:
                e = min(treffer, key=lambda e: (not e[3], len(e[0]), e[0]))
                return e[1], e[2]
    return None


def _mat_beispiele(anzahl=15):
    """Einige Materialnamen der Bibliotheken, damit man Sprache und Schreibweise sieht."""
    namen = sorted(set(e[1].name for e in _MAT['index']))
    return ', '.join(namen[:anzahl]) + (', ...' if len(namen) > anzahl else '')


def _mat_warnung(text):
    if text not in _MAT['warnungen']:
        _MAT['warnungen'].append(text)


def material_pruefen(koerper, pp):
    """Für den Validierungsbericht: ('Material Dichte', Problem oder None)."""
    try:
        name, dichte = koerper.material.name, _dichte(pp)
        text = '{} {}'.format(name, '(ohne Volumen)' if dichte is None else '{:.2f} g/cm³'.format(dichte))
        soll = MATERIALIEN.get(name, (None,))[0]
        if name not in _MAT['status']:
            return text, 'kein Material zugewiesen, Fusion-Standard'
        if soll and dichte is not None and abs(dichte / soll - 1) > 0.03:
            return text, 'Dichte {:.2f} statt {:.2f} g/cm³'.format(dichte, soll)
        return text, None
    except Exception as e:
        return 'Material ?', 'Material nicht lesbar ({})'.format(e)


def material_zusammenfassung(probleme):
    """(Warnzeilen für den Kopf, Herkunft für den Schluss) des Berichts. Setzt den
    Stand danach zurück, damit ein neuer Lauf frisch beginnt."""
    warnungen = list(_MAT['warnungen'])
    if probleme:
        warnungen.append('! {} Körper mit falscher Dichte oder ohne Material:'.format(len(probleme)))
        warnungen += ['   ' + p for p in probleme[:12]] + (['   ...'] if len(probleme) > 12 else [])
    herkunft = ['Materialien: ' + '; '.join('{} = {}'.format(n, t) for n, t in sorted(_MAT['status'].items()))
                ] if _MAT['status'] else []
    _MAT.update(index=None, bibliotheken='', status={}, warnungen=[])
    return warnungen, herkunft
# -----------------------------------------------------------------------------

# --- Validierung (Standardblock, in jedem Skript identisch) -------------------
def validierungs_bericht(app, design, ui, hinweise=None):
    """Meldet am Skriptende alle Körper mit Masse, Material, Dichte und Abmessungen
    per messageBox. Materialprobleme (Zeilen mit "!") stehen ganz oben, woher die
    Materialien kommen, ganz unten. Scheitert nie – Validierung darf das Skript
    nicht abbrechen."""
    try:
        zeilen, probleme = [], []
        comps = design.allComponents
        for k in range(comps.count):
            comp = comps.item(k)
            for i in range(comp.bRepBodies.count):
                b = comp.bRepBodies.item(i)
                bb = b.boundingBox
                gr = ((bb.maxPoint.x - bb.minPoint.x) * 10,
                      (bb.maxPoint.y - bb.minPoint.y) * 10,
                      (bb.maxPoint.z - bb.minPoint.z) * 10)
                praefix = '' if comps.count == 1 else comp.name + ' > '
                status = '' if b.isLightBulbOn else '  [ausgeblendet]'
                pp = b.physicalProperties
                mat, problem = material_pruefen(b, pp)
                if problem:
                    probleme.append('{}{}: {} ({})'.format(praefix, b.name, problem, mat))
                zeilen.append('{}{}: {:.1f} g, {}, {:.0f} x {:.0f} x {:.0f} mm{}'.format(
                    praefix, b.name, pp.mass * 1000, mat, gr[0], gr[1], gr[2], status))
        warnungen, herkunft = material_zusammenfassung(probleme)
        kopf = ['{} (Rev. {})'.format(SKRIPT_NAME, REVISION), '']
        if warnungen:
            kopf += warnungen + ['']
        zeilen = kopf + zeilen
        if hinweise:
            zeilen += [''] + list(hinweise)
        if herkunft:
            zeilen += [''] + herkunft
        ui.messageBox('\n'.join(zeilen), 'Validierung')
    except:
        pass
# -----------------------------------------------------------------------------

# --- Bohrlehre (Skill-Helper) -------------------------------------------------
def bohrlehre_erzeugen(app, design, root, ebene, punkte_xy_cm, name,
                       loch_mm=3.4, dicke_mm=3.0, rand_mm=8.0):
    """Dünne Lehrenplatte mit Durchgangslöchern an punkte_xy_cm
    (Liste von (x, y) in cm, im Koordinatensystem von `ebene`).
    Wird benannt, bekommt PLA und ist danach ausgeblendet."""
    sk = root.sketches.add(ebene)
    sk.name = 'Skizze_Bohrlehre_' + name
    kreise = sk.sketchCurves.sketchCircles
    for x, y in punkte_xy_cm:
        kreise.addByCenterRadius(
            adsk.core.Point3D.create(x, y, 0), loch_mm / 20.0)
    xs = [p[0] for p in punkte_xy_cm]
    ys = [p[1] for p in punkte_xy_cm]
    r = rand_mm / 10.0
    sk.sketchCurves.sketchLines.addTwoPointRectangle(
        adsk.core.Point3D.create(min(xs) - r, min(ys) - r, 0),
        adsk.core.Point3D.create(max(xs) + r, max(ys) + r, 0))
    prof = max((sk.profiles.item(i) for i in range(sk.profiles.count)),
               key=lambda p: p.areaProperties().area)   # Platte inkl. Löcher
    ext = root.features.extrudeFeatures.addSimple(
        prof, adsk.core.ValueInput.createByReal(dicke_mm / 10.0),
        adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    lehre = ext.bodies.item(0)
    lehre.name = 'Bohrlehre_' + name
    material_zuweisen(app, design, lehre, 'PLA')
    lehre.isLightBulbOn = False   # Konvention: standardmäßig ausgeblendet
    return lehre
# -----------------------------------------------------------------------------


class Bauer:
    """Baut achsparallele Quader und senkrechte Zylinder aus Parameter-
    Ausdrücken. Jede Skizze liegt auf XY; Lage und Größe hängen über
    Bemaßungen an den Ausdrücken, die Höhe über Startversatz und Tiefe."""

    def __init__(self, design, root):
        self.root = root
        self.um = design.unitsManager
        self.ungebunden = []        # Skizzen, deren Bemaßung nicht gesetzt werden konnte

    def wert(self, ausdruck):
        """Ausdruck -> interner Wert in cm."""
        return self.um.evaluateExpression(ausdruck, 'mm')

    def mm(self, ausdruck):
        return self.wert(ausdruck) * 10.0

    def koerper(self, name):
        return self.root.bRepBodies.itemByName(name)

    def quader(self, name, x0, x1, y0, y1, z0, z1, op, koerper):
        """op NEU: neuer Körper namens `koerper`; DAZU/WEG: wirkt nur auf `koerper`."""
        sk = self.root.sketches.add(self.root.xYConstructionPlane)
        sk.name = name
        x = [(x0, self.wert(x0)), (x1, self.wert(x1))]
        y = [(y0, self.wert(y0)), (y1, self.wert(y1))]
        linien = sk.sketchCurves.sketchLines.addTwoPointRectangle(
            P(x[0][1], y[0][1]), P(x[1][1], y[1][1]))
        try:
            self._rechteck_binden(sk, linien, x, y)
        except:
            self.ungebunden.append(name)
        return self.extrudieren(sk.profiles.item(0), name, z0, z1, op, koerper)

    def zylinder(self, name, cx, cy, d, z0, z1, op, koerper):
        sk = self.root.sketches.add(self.root.xYConstructionPlane)
        sk.name = name
        wx, wy, wd = self.wert(cx), self.wert(cy), self.wert(d)
        kreis = sk.sketchCurves.sketchCircles.addByCenterRadius(P(wx, wy), wd / 2)
        try:
            dd = sk.sketchDimensions.addDiameterDimension(
                kreis, P(wx + wd, wy + wd))
            dd.parameter.expression = d
            self._lage_binden(sk, kreis.centerSketchPoint, (cx, wx), (cy, wy))
        except:
            self.ungebunden.append(name)
        return self.extrudieren(sk.profiles.item(0), name, z0, z1, op, koerper)

    def extrudieren(self, profil, name, z0, z1, op, koerper):
        """profil: Profile, SketchText oder ObjectCollection von Profilen."""
        ext = self.root.features.extrudeFeatures
        ei = ext.createInput(profil, op)
        if abs(self.wert(z0)) > EPS:
            ei.startExtent = adsk.fusion.OffsetStartDefinition.create(VI(z0))
        ei.setDistanceExtent(False, VI('({}) - ({})'.format(z1, z0)))
        if op != NEU:
            ei.participantBodies = [self.koerper(koerper)]
        feature = ext.add(ei)
        try:
            feature.name = name
        except:
            pass
        if op == NEU:
            feature.bodies.item(0).name = koerper
        return feature

    def _rechteck_binden(self, sk, linien, x, y):
        H = adsk.fusion.DimensionOrientations.HorizontalDimensionOrientation
        V = adsk.fusion.DimensionOrientations.VerticalDimensionOrientation
        dims = sk.sketchDimensions
        waag = senk = None
        for i in range(linien.count):
            l = linien.item(i)
            a, b = l.startSketchPoint.geometry, l.endSketchPoint.geometry
            if waag is None and abs(a.y - b.y) < EPS:
                waag = l
            elif senk is None and abs(a.x - b.x) < EPS:
                senk = l
        (x0, wx0), (x1, wx1) = x
        (y0, wy0), (y1, wy1) = y
        d = dims.addDistanceDimension(waag.startSketchPoint, waag.endSketchPoint,
                                      H, P((wx0 + wx1) / 2, wy0 - 0.5))
        d.parameter.expression = '({}) - ({})'.format(x1, x0)
        d = dims.addDistanceDimension(senk.startSketchPoint, senk.endSketchPoint,
                                      V, P(wx1 + 0.5, (wy0 + wy1) / 2))
        d.parameter.expression = '({}) - ({})'.format(y1, y0)
        # Eine Ecke, die auf keiner Achse liegt, gegen den Ursprung bemaßen
        ex = x[0] if abs(wx0) > EPS else x[1]
        ey = y[0] if abs(wy0) > EPS else y[1]
        ecke = None
        for i in range(linien.count):
            p = linien.item(i).startSketchPoint
            if abs(p.geometry.x - ex[1]) < EPS and abs(p.geometry.y - ey[1]) < EPS:
                ecke = p
        self._lage_binden(sk, ecke, ex, ey)

    def _lage_binden(self, sk, punkt, x, y):
        """Abstand Ursprung -> Punkt waagerecht und senkrecht an Ausdrücke binden.
        Bemaßungen sind immer positiv, negative Lagen bekommen ein Minus davor."""
        H = adsk.fusion.DimensionOrientations.HorizontalDimensionOrientation
        V = adsk.fusion.DimensionOrientations.VerticalDimensionOrientation
        dims = sk.sketchDimensions
        for (ausdruck, w), richtung, text in (
                (x, H, P(x[1] / 2, y[1] + 0.3)),
                (y, V, P(x[1] + 0.3, y[1] / 2))):
            if abs(w) < EPS:
                continue
            d = dims.addDistanceDimension(sk.originPoint, punkt, richtung, text)
            d.parameter.expression = ausdruck if w > 0 else '-({})'.format(ausdruck)


def pruefstand_bauen(b):
    B = KOERPER_BASIS
    # Grundplatte: breit am Antennenhalter, schmal entlang der Messschiene
    b.quader('Platte_hinten', 'x_min', 'x_uebergang', '-platte_b / 2', 'platte_b / 2',
             '0 mm', 'platte_d', NEU, B)
    b.quader('Platte_Schiene', 'x_uebergang', 'x_max',
             '-(kanal_b / 2 + skala_b + 2 mm)', 'kanal_b / 2 + wand_b + 2 mm',
             '0 mm', 'platte_d', DAZU, B)

    # Antennenhalter: Sockel + zwei Pfosten, darin eine U-förmige Nut.
    # Die Pfosten halten die Spule nur unten, oben bleibt Platz für die
    # Lötstelle der Zuleitung.
    b.quader('Antenne_Sockel', '-halter_t / 2', 'halter_t / 2',
             '-(nut_y + pfosten_b)', 'nut_y + pfosten_b',
             'platte_d', 'platte_d + sockel_h', DAZU, B)
    b.quader('Antenne_Pfosten_links', '-halter_t / 2', 'halter_t / 2',
             '-(nut_y + pfosten_b)', '-(nut_y - nut_t)',
             'platte_d', 'ant_unten + pfosten_h', DAZU, B)
    b.quader('Antenne_Pfosten_rechts', '-halter_t / 2', 'halter_t / 2',
             'nut_y - nut_t', 'nut_y + pfosten_b',
             'platte_d', 'ant_unten + pfosten_h', DAZU, B)
    b.quader('Antenne_Nut', '-(ant_d + spiel_locker) / 2', '(ant_d + spiel_locker) / 2',
             '-nut_y', 'nut_y', 'ant_unten', 'ant_unten + pfosten_h + 1 mm', WEG, B)

    # Messschiene: hintere Führungswand und vordere Skalenleiste
    b.quader('Wand_hinten', 'halter_t / 2', 'x_max', 'kanal_b / 2', 'kanal_b / 2 + wand_b',
             'platte_d', 'wand_oben', DAZU, B)
    b.quader('Skalenleiste', 'halter_t / 2', 'x_max', '-(kanal_b / 2 + skala_b)', '-kanal_b / 2',
             'platte_d', 'wand_oben', DAZU, B)


def elektronik_bauen(b):
    B = KOERPER_ELEKTRONIK
    b.quader('Platte_Elektronik', 'elek_x0', 'elek_x1', '-elek_b / 2', 'elek_b / 2',
             '0 mm', 'platte_d', NEU, B)

    # Modulhalter: vier Eckpfosten, oben die Tasche für die Platine ausgespart.
    # Die Platine liegt mit der flachen Rückseite nur auf den Ecken. Oben reichen
    # die Bauteile bis an die Kanten, Rastnasen hätten dort keinen Platz.
    x_seiten = [('mod_x0 - mod_wand', 'mod_x0 + mod_auflage'),
                ('mod_x1 - mod_auflage', 'mod_x1 + mod_wand')]
    y_seiten = [('-mod_y - mod_wand', '-mod_y + mod_auflage'),
                ('mod_y - mod_auflage', 'mod_y + mod_wand')]
    for i, (xa, xb) in enumerate(x_seiten):
        for j, (ya, yb) in enumerate(y_seiten):
            b.quader('Modul_Ecke_{}{}'.format(i + 1, j + 1), xa, xb, ya, yb,
                     'platte_d', 'platte_d + modul_hoehe + mod_kragen', DAZU, B)
    b.quader('Modul_Tasche', 'mod_x0', 'mod_x1', '-mod_y', 'mod_y',
             'platte_d + modul_hoehe', 'platte_d + modul_hoehe + mod_kragen + 1 mm', WEG, B)

    # ESP32: vier Dome mit Kernloch
    esp_x = ['esp_xm - esp_abst_b / 2', 'esp_xm + esp_abst_b / 2']
    esp_y = ['-esp_abst_l / 2', 'esp_abst_l / 2']
    n = 0
    for cx in esp_x:
        for cy in esp_y:
            n += 1
            b.zylinder('ESP_Dom_{}'.format(n), cx, cy, 'esp_dom_d',
                       'platte_d', 'platte_d + esp_hoehe', DAZU, B)
            b.zylinder('ESP_Kernloch_{}'.format(n), cx, cy, 'esp_kernloch',
                       'platte_d + esp_hoehe - esp_schraub_t',
                       'platte_d + esp_hoehe + 1 mm', WEG, B)
    return [(b.wert(cx), b.wert(cy)) for cx in esp_x for cy in esp_y]


def skala_gravieren(b, hinweise):
    """mm-Skala auf der Skalenleiste: Strich alle 5 mm, lang alle 10 mm,
    Zahl alle 20 mm. Strich bei d = Abstand Chipmitte bis Antennenebene."""
    root = b.root
    kanal = b.mm('kanal_b') / 2
    d_min = b.mm('halter_t / 2 + zeiger_l')            # Schlitten am Halter
    d_max = b.mm('x_max - schlitten_l + zeiger_l')     # Schlitten am Plattenende
    start = int(math.ceil(d_min / 5.0)) * 5
    ende = int(math.floor(d_max / 5.0)) * 5

    def pm(x_mm, y_mm):
        return P(x_mm / 10.0, y_mm / 10.0)

    sk = root.sketches.add(root.xYConstructionPlane)
    sk.name = 'Skala_Striche'
    linien = sk.sketchCurves.sketchLines
    y_innen = -(kanal + 0.5)
    for d in range(start, ende + 1, 5):
        laenge = 5.0 if d % 10 == 0 else 3.0
        linien.addTwoPointRectangle(pm(d - 0.4, y_innen), pm(d + 0.4, y_innen - laenge))
    striche = adsk.core.ObjectCollection.create()
    for i in range(sk.profiles.count):
        striche.add(sk.profiles.item(i))
    b.extrudieren(striche, 'Skala_Striche', 'wand_oben - gravur_t', 'wand_oben + 1 mm',
                  WEG, KOERPER_BASIS)

    try:
        sk_z = root.sketches.add(root.xYConstructionPlane)
        sk_z.name = 'Skala_Zahlen'
        y_text = -(kanal + 9.0)
        for d in range(start, ende + 1, 5):
            if d % 20:
                continue
            ti = sk_z.sketchTexts.createInput2(str(d), 0.5)        # 5 mm hoch
            ti.setAsMultiLine(pm(d - 7, y_text - 3.5), pm(d + 7, y_text + 3.5),
                              adsk.core.HorizontalAlignments.CenterHorizontalAlignment,
                              adsk.core.VerticalAlignments.MiddleVerticalAlignment, 0)
            ti.fontName = 'Arial'
            ti.textStyle = adsk.fusion.TextStyles.TextStyleBold   # Strich >= 0,8 mm
            text = sk_z.sketchTexts.add(ti)
            b.extrudieren(text, 'Skala_{}'.format(d), 'wand_oben - gravur_t',
                          'wand_oben + 1 mm', WEG, KOERPER_BASIS)
    except:
        hinweise.append('! Skalenzahlen konnten nicht graviert werden, nur die Striche.')
    return start, ende


def schlitten_bauen(b):
    S = KOERPER_SCHLITTEN
    b.quader('Schlitten_Fuss', 'schlitten_x', 'schlitten_x + schlitten_l',
             '-schlitten_y', 'schlitten_y', 'platte_d', 'platte_d + fuss_h', NEU, S)
    b.quader('Schlitten_Mast', 'schlitten_x', 'schlitten_x + 2 * zeiger_l',
             '-mast_b / 2', 'mast_b / 2', 'platte_d + fuss_h', 'mast_oben', DAZU, S)
    # Zeiger über die Skalenleiste; Steg verbindet ihn innerhalb des Kanals mit dem Fuß
    b.quader('Schlitten_Steg', 'schlitten_x', 'messabstand', '-schlitten_y', '-mast_b / 2',
             'platte_d + fuss_h', 'zeiger_unten + zeiger_d', DAZU, S)
    b.quader('Schlitten_Zeiger', 'schlitten_x', 'messabstand',
             '-(kanal_b / 2 + skala_b - 2 mm)', '-schlitten_y',
             'zeiger_unten', 'zeiger_unten + zeiger_d', DAZU, S)
    # Kreuznut für den Transponder, Kreuzungspunkt = Chipmitte
    b.quader('Chipnut_laengs', 'schlitten_x - 1 mm', 'schlitten_x + 2 * zeiger_l + 1 mm',
             '-chip_nut_b / 2', 'chip_nut_b / 2',
             'mast_oben - chip_nut_t', 'mast_oben + 1 mm', WEG, S)
    b.quader('Chipnut_quer', 'messabstand - chip_nut_b / 2', 'messabstand + chip_nut_b / 2',
             '-(mast_b / 2 + 1 mm)', 'mast_b / 2 + 1 mm',
             'mast_oben - chip_nut_t', 'mast_oben + 1 mm', WEG, S)


def frontfase(b, koerper, x_cm, fase):
    """Fase an der Stirnfläche bei x = x_cm (Druckbett-Seite, Elefantenfuß)."""
    for i in range(koerper.faces.count):
        f = koerper.faces.item(i)
        bb = f.boundingBox
        if (f.geometry.surfaceType == adsk.core.SurfaceTypes.PlaneSurfaceType
                and abs(bb.minPoint.x - x_cm) < 1e-4 and abs(bb.maxPoint.x - x_cm) < 1e-4):
            kanten = adsk.core.ObjectCollection.create()
            for k in range(f.edges.count):
                kanten.add(f.edges.item(k))
            ci = b.root.features.chamferFeatures.createInput2()
            ci.chamferEdgeSets.addEqualDistanceChamferEdgeSet(kanten, VI(fase), False)
            b.root.features.chamferFeatures.add(ci)
            return True
    return False


def run(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface

        # 1) Neues Dokument — nie ins aktive Dokument bauen
        doc = app.documents.add(
            adsk.core.DocumentTypes.FusionDesignDocumentType)
        try:
            doc.name = '{}_r{}'.format(SKRIPT_NAME, REVISION)   # rein kosmetisch
        except RuntimeError:
            pass

        design = adsk.fusion.Design.cast(app.activeProduct)
        design.designType = adsk.fusion.DesignTypes.ParametricDesignType
        root = design.rootComponent

        # 2) User-Parameter
        up = design.userParameters
        for name, ausdruck, einheit, kommentar in PARAMETER:
            up.add(name, VI(ausdruck), einheit, kommentar)
        for name, ausdruck, kommentar in ABGELEITET:
            up.add(name, VI(ausdruck), 'mm', 'abgeleitet: ' + kommentar)

        # 3) Geometrie
        b = Bauer(design, root)
        hinweise = []
        pruefstand_bauen(b)
        esp_punkte = elektronik_bauen(b)
        start, ende = skala_gravieren(b, hinweise)
        schlitten_bauen(b)
        try:
            if not frontfase(b, b.koerper(KOERPER_SCHLITTEN), b.wert('schlitten_x'), '0.4 mm'):
                hinweise.append('! Stirnfase am Schlitten nicht gefunden.')
        except:
            hinweise.append('! Stirnfase am Schlitten fehlgeschlagen (nur Elefantenfuß-Schutz).')

        # Bohrlehre mit dem ESP32-Lochbild, unter der Platte, ausgeblendet
        ebenen = root.constructionPlanes
        e_in = ebenen.createInput()
        e_in.setByOffset(root.xYConstructionPlane, VI('-15 mm'))
        ebene = ebenen.add(e_in)
        ebene.name = 'Ebene_Bohrlehre'
        ebene.isLightBulbOn = False
        bohrlehre_erzeugen(app, design, root, ebene, esp_punkte, 'ESP32',
                           loch_mm=b.mm('esp_loch_d'), dicke_mm=2.0, rand_mm=6.0)

        # 4) Material: Tischaufbau drinnen -> PLA
        for i in range(root.bRepBodies.count):
            material_zuweisen(app, design, root.bRepBodies.item(i), 'PLA')

        # 5) Ergebnis einpassen und Bericht ausgeben
        app.activeViewport.fit()
        gesamt = b.mm('gesamt_l')
        hinweise += [
            'Antennenmitte = Chipmitte: {:.1f} mm über der Plattenoberseite'.format(
                b.mm('ant_mitte - platte_d')),
            'Skala {}–{} mm (Chipmitte bis Antennenebene), '
            'ablesen an der Hinterkante des Zeigers'.format(start, ende),
            'ESP32-Lochbild Mitte–Mitte: {:.2f} x {:.2f} mm (per Bohrlehre bestätigt)'.format(
                b.mm('esp_abst_b'), b.mm('esp_abst_l')),
            'Dome: Kernloch Ø {:.1f} für M2,5 selbstschneidend, Höhe {:.0f} mm'.format(
                b.mm('esp_kernloch'), b.mm('esp_hoehe')),
            'Antennennut {:.1f} mm breit, {:.1f} mm lang; Modultasche {:.1f} x {:.1f} mm'.format(
                b.mm('ant_d + spiel_locker'), b.mm('nut_l'), b.mm('mod_b + spiel_locker'),
                b.mm('mod_b + spiel_locker')),
            '! Vor dem Druck am echten Teil messen: Antennendicke ant_d = {:.1f} mm, '
            'Antennenhöhe ant_h = {:.1f} mm'.format(b.mm('ant_d'), b.mm('ant_h')),
            'Lesemodul: Bauteilseite oben auf den Eckauflagen, mit Klebeband fixieren, '
            'ANT1/ANT2 zur Antenne',
            'Platte {:.0f} x {:.0f} mm{}'.format(
                gesamt, b.mm('platte_b'),
                ' – passt auf den A1' if max(gesamt, b.mm('platte_b')) <= BAURAUM_MM - 4
                else ' – ZU GROSS für den A1!'),
            'Elektronikträger {:.0f} x {:.0f} mm, freistehend'.format(
                b.mm('elek_x1 - elek_x0'), b.mm('elek_b')),
            'Druck: Prüfstand und Elektronikträger flach; Schlitten auf der Stirnseite '
            '(Antennenseite) liegend.',
            'Skalenstriche/-zahlen hängen nicht an Parametern: nach Änderung neu ausführen.',
        ]
        if b.ungebunden:
            hinweise.append('! Nicht parametrisch gebunden: ' + ', '.join(b.ungebunden))
        validierungs_bericht(app, design, ui, hinweise=hinweise)

    except:
        if ui:
            ui.messageBox('Skript fehlgeschlagen:\n{}'.format(
                traceback.format_exc()))
