"""Kleine Hilfen zum Lesen von KiCad-Bibliotheken (S-Ausdrücke).

Nur Standardbibliothek. Wird von erzeugen.py benutzt.
"""
import os
import re

KICAD = "/Applications/KiCad/KiCad.app/Contents/SharedSupport"
SYM_DIR = os.path.join(KICAD, "symbols")
FP_DIR = os.path.join(KICAD, "footprints")

_TOKEN = re.compile(r'\(|\)|"(?:[^"\\]|\\.)*"|[^\s()]+')


class Q(str):
    """Zeichenkette, die beim Schreiben in Anführungszeichen steht."""


def parse(text):
    """S-Ausdruck -> verschachtelte Listen. Strings in Anführungszeichen werden Q."""
    stack = [[]]
    for tok in _TOKEN.findall(text):
        if tok == "(":
            stack.append([])
        elif tok == ")":
            done = stack.pop()
            stack[-1].append(done)
        elif tok.startswith('"'):
            stack[-1].append(Q(tok[1:-1].replace('\\"', '"').replace("\\\\", "\\")))
        else:
            stack[-1].append(tok)
    return stack[0]


def dump(node, indent=0):
    """Listen -> S-Ausdruck mit Tabs wie KiCad."""
    if not isinstance(node, list):
        if isinstance(node, Q):
            return '"' + node.replace("\\", "\\\\").replace('"', '\\"') + '"'
        return str(node)
    if not any(isinstance(c, list) for c in node):
        return "(" + " ".join(dump(c) for c in node) + ")"
    tab = "\t" * (indent + 1)
    head = []
    rest = []
    for c in node:
        if isinstance(c, list) or rest:
            rest.append(c)
        else:
            head.append(c)
    out = "(" + " ".join(dump(c) for c in head)
    for c in rest:
        out += "\n" + tab + dump(c, indent + 1)
    return out + "\n" + "\t" * indent + ")"


def find(node, key):
    return [c for c in node if isinstance(c, list) and c and c[0] == key]


def first(node, key):
    r = find(node, key)
    return r[0] if r else None


_lib_cache = {}


def load_symbol_lib(lib):
    if lib not in _lib_cache:
        path = os.path.join(SYM_DIR, lib + ".kicad_sym")
        tree = parse(open(path, encoding="utf-8").read())[0]
        _lib_cache[lib] = {s[1]: s for s in find(tree, "symbol")}
    return _lib_cache[lib]


def get_symbol(lib_id):
    """Symbol als Baum, 'extends' aufgelöst, Name = lib_id (wie im Schaltplan)."""
    import copy
    lib, name = lib_id.split(":", 1)
    syms = load_symbol_lib(lib)
    sym = copy.deepcopy(syms[name])
    ext = first(sym, "extends")
    if ext is not None:
        parent = get_symbol(lib + ":" + ext[1])
        pname = ext[1]
        # Eigenschaften des Kindes übernehmen, Rest vom Elternteil
        child_props = {p[1]: p for p in find(sym, "property")}
        merged = [Q(lib_id)]
        for c in parent[2:]:
            if isinstance(c, list) and c[0] == "property" and c[1] in child_props:
                merged.append(child_props.pop(c[1]))
            elif isinstance(c, list) and c[0] == "symbol":
                c = copy.deepcopy(c)
                c[1] = Q(c[1].replace(pname.split(":")[-1], name, 1))
                merged.append(c)
            else:
                merged.append(c)
        for p in child_props.values():
            merged.insert(len(merged) - 1, p)
        return ["symbol"] + merged
    sym[1] = Q(lib_id)
    return sym


def symbol_pins(sym, unit=1):
    """Liste (nummer, name, typ, x, y, winkel) der Pins für Einheit 'unit' (plus 0)."""
    pins = []
    for sub in find(sym, "symbol"):
        m = re.match(r".*_(\d+)_(\d+)$", sub[1])
        if not m:
            continue
        u, style = int(m.group(1)), int(m.group(2))
        if u not in (0, unit) or style not in (0, 1):
            continue
        for p in find(sub, "pin"):
            at = first(p, "at")
            num = first(p, "number")[1]
            nam = first(p, "name")[1]
            pins.append((str(num), str(nam), p[1], float(at[1]), float(at[2]),
                         float(at[3]) if len(at) > 3 else 0.0))
    return pins


def footprint_pads(fp_id):
    lib, name = fp_id.split(":", 1)
    path = os.path.join(FP_DIR, lib + ".pretty", name + ".kicad_mod")
    tree = parse(open(path, encoding="utf-8").read())[0]
    return sorted({str(p[1]) for p in find(tree, "pad")}, key=lambda s: (len(s), s))
