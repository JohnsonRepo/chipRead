#!/usr/bin/env python3
"""ChipRead Fallenserver: Web-App fürs Handy und Schnittstelle für die Falle, im WLAN oder im Internet.

Die Falle (Firmware firmware/verbindungstest oder server/simulator.py) meldet sich hier an,
wartet auf Befehle und schickt Bilder. Das Handy öffnet die Web-App im Browser: Zustand der Falle
in einem Satz, Livebild, Foto, Tür schließen (im Test nur simuliert), Katzen mit Namen, Verlauf und Hilfe.
Für die Betreuer gibt es darin den Bereich „Service“ mit eigenem Passwort: Messwerte der Steuerplatine
(server/messwerte.py), Probeauslösung, Ping, Protokoll, signierte Firmware hochladen und als Update für eine
Falle freigeben (server/firmware_paket.py).
Beschreibung in server/README.md, Plan in docs/15 „Verbindung zur Falle“.

    python3 server/fallenserver.py              # Port 8090, Daten in ~/.chipread/fallenserver
    python3 server/fallenserver.py --passwort   # Passwort der Web-App ändern
    python3 server/fallenserver.py --service-passwort   # Passwort für den Bereich „Service“ festlegen
    python3 server/fallenserver.py --internet   # auf dem Mietserver, siehe server/mietserver

Nur Standardbibliothek. Bonjour (damit die Falle den Server findet) über dns-sd (macOS).
Ohne --internet nur im eigenen WLAN benutzen, dort läuft er über HTTP. Mit --internet lauscht er nur an
127.0.0.1, davor steht Caddy und macht HTTPS. Neue Fallen dürfen sich dann nur anmelden, wenn jemand in der
Web-App „Neue Falle hinzufügen“ getippt hat, sonst könnte das jeder im Internet.

Protokoll der Falle (Text, eine Angabe je Zeile „name=wert“, HTTP/1.1 mit Keep-Alive):
    POST /falle/anmelden   id, name, anfrage, firmware      → zustand=wartet|abgelehnt|voll|geschlossen|gekoppelt
                                                              (+token)
    POST /falle/warten     Status der Falle (netz, scharf, …) → befehl=keiner|live|foto|ping|ausloesen|update|
                                                              messen|probe (+nr, dauer, groesse, version, frist)
    POST /falle/bild?art=live|foto   JPEG (oder PNG)         → weiter=0|1, rest (+ nächster Befehl)
    POST /falle/quittung   nr, ergebnis, text               → ok=1
    POST /falle/ereignis   art, text, alter_ms              → ok=1
    POST /falle/chip       nummer, tier, test, lesungen, erste_ms, letzte_ms, start, sichtung, leser → ok=1
    POST /falle/messwerte  anlass, Werte der Steuerplatine  → weiter=0|1, rest (+ nächster Befehl)
    POST /falle/firmware   version, ab, laenge              → dieser Teil des Pakets (nur nach Freigabe, sonst 409)
    POST /falle/update     version, ergebnis=ok|zurueck, text → ok=1 (nach dem Neustart)
Alles außer /falle/anmelden mit „Authorization: Bearer <token>“. Lange Abfrage: /falle/warten
antwortet, sobald ein Befehl da ist, spätestens nach 25 s.
"""

from __future__ import annotations

import argparse
import getpass
import hashlib
import hmac
import http.server
import ipaddress
import json
import math
import os
import re
import secrets
import socket
import struct
import subprocess
import sys
import threading
import time
import urllib.parse
import zlib
from collections import deque
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import messwerte as mw  # noqa: E402
from firmware_paket import DATEI_MAX, PaketFehler, paket_lesen, version_tupel  # noqa: E402

WEB = Path(__file__).resolve().parent / "web"
DIENST = "_chipread-falle._tcp"
STANDARD_PORT = 8090
STANDARD_DATEN = Path.home() / ".chipread" / "fallenserver"
BILD_MAX = 1_000_000
BEFEHLE = ("live", "stopp", "foto", "ping", "ausloesen")
# Dafür braucht man die Anmeldung im Service, das normale Passwort reicht nicht
NUR_SERVICE = ("/api/firmware", "/api/firmware-entfernen", "/api/update", "/api/update-abbrechen", "/api/entkoppeln",
               "/api/falle-name", "/api/service", "/api/service/messen", "/api/service/probe", "/api/service/soll",
               "/api/service/platine")
GROESSEN = ("qvga", "vga")
ID_MUSTER = re.compile(r"^[a-z0-9][a-z0-9-]{2,31}$")
CHIP_MUSTER = re.compile(r"[0-9]{15}")   # 3 Ziffern Land oder Hersteller, 12 Ziffern Kennnummer
CHIP_ID_MAX = 2 ** 38 - 1                # Kennnummer nach ISO 11784
CHIPS_MAX = 500                          # so viele Chipsichtungen bleiben gespeichert
CHIPS_JE_FALLE = 10                      # so viele davon zeigt die Web-App je Falle
FAENGE_MAX = 200                         # so viele Fänge bleiben gespeichert
VERLAUF_MAX = 100                        # so viele Einträge zeigt der Verlauf der Web-App
FANG_VORLAUF_S = 60                      # ein Chip, der so kurz vor dem Fang gelesen wurde, gehört dazu
TEIL_MAX = 65536                         # so viel Firmware gibt es höchstens je Anfrage
UPDATE_LAEUFT = ("freigegeben", "laedt", "neustart")
NEUSTART_S = 360                         # so lange darf sie nach einem Update weg sein (Rückfall nach 5 min)


def protokoll(text: str) -> None:
    print(time.strftime("[%H:%M:%S] ") + text, flush=True)


# --------------------------------------------------------------------------------------------
# Text im Protokoll der Falle: „name=wert“ je Zeile


def kv_lesen(daten: bytes) -> dict[str, str]:
    werte = {}
    for zeile in daten.decode("utf-8", "replace").splitlines():
        name, gleich, wert = zeile.partition("=")
        if gleich and name.strip():
            werte[name.strip()[:32]] = wert.strip()[:200]
    return werte


def kv_text(werte: dict) -> bytes:
    zeilen = []
    for name, wert in werte.items():
        if wert is None:
            continue
        if isinstance(wert, bool):
            wert = int(wert)
        zeilen.append(f"{name}={str(wert).replace(chr(10), ' ').replace(chr(13), ' ')}")
    return ("\n".join(zeilen) + "\n").encode()


def zeit_text(s: float) -> str:
    """Kurze Zeiten in ms, längere in s mit Komma."""
    return f"{s * 1000:.0f} ms" if s < 1 else f"{s:.2f} s".replace(".", ",")


def text_sauber(text: str, laenge: int) -> str:
    return "".join(z for z in text if z.isprintable())[:laenge].strip()


def chip_gueltig(nummer: str) -> bool:
    return bool(CHIP_MUSTER.fullmatch(nummer)) and int(nummer[3:]) <= CHIP_ID_MAX


def chip_text(nummer: str) -> str:
    return f"{nummer[:3]}\u00a0{nummer[3:]}"   # geschütztes Leerzeichen: bricht nicht um


def alter_text(s: float) -> str:
    for einheit, laenge in (("Tagen", 86400), ("h", 3600)):
        if s >= 2 * laenge:
            return f"{s / laenge:.0f} {einheit}"
    return f"{max(1, round(s / 60))} min"


# --------------------------------------------------------------------------------------------
# PNG ohne Bibliothek (Symbole der Web-App, Bilder des Simulators)


def png_schreiben(breite: int, hoehe: int, rgb: bytes | bytearray) -> bytes:
    zeilen = b"".join(b"\x00" + bytes(rgb[y * breite * 3:(y + 1) * breite * 3]) for y in range(hoehe))

    def stueck(art: bytes, daten: bytes) -> bytes:
        return struct.pack(">I", len(daten)) + art + daten + struct.pack(">I", zlib.crc32(art + daten) & 0xFFFFFFFF)

    kopf = struct.pack(">IIBBBBB", breite, hoehe, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + stueck(b"IHDR", kopf) + stueck(b"IDAT", zlib.compress(zeilen, 9))
            + stueck(b"IEND", b""))


def symbol_png(g: int) -> bytes:
    """Symbol der Web-App: weißer Ring mit Punkt (Chip im Leserfeld) auf Grün."""
    hinten, vorn = (31, 95, 69), (255, 255, 255)
    m, aussen, innen, punkt = g / 2, g * 0.33, g * 0.24, g * 0.09
    rgb = bytearray(g * g * 3)
    for y in range(g):
        for x in range(g):
            d = math.hypot(x + 0.5 - m, y + 0.5 - m)
            ring = min(max(0.0, min(1.0, aussen + 0.5 - d)), max(0.0, min(1.0, d - innen + 0.5)))
            a = max(ring, max(0.0, min(1.0, punkt + 0.5 - d)))
            i = (y * g + x) * 3
            for k in range(3):
                rgb[i + k] = int(hinten[k] * (1 - a) + vorn[k] * a)
    return png_schreiben(g, g, rgb)


# --------------------------------------------------------------------------------------------
# Gespeicherte Daten: Passwörter (gehasht), Sitzungen, gekoppelte Fallen (Token gehasht),
# Chipsichtungen, Namen der Katzen (je Chipnummer), Fänge und je Falle die Messwerte der Steuerplatine


def hash_text(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


class Speicher:
    def __init__(self, ordner: Path):
        self.ordner = ordner
        self.datei = ordner / "fallenserver.json"
        self.sperre = threading.Lock()
        self.daten = {"passwort": None, "sitzungen": {}, "service_passwort": None, "service_sitzungen": {},
                      "fallen": {}, "katzen": {}, "chips": [], "faenge": [], "service": {}}
        if self.datei.exists():
            self.daten.update(json.loads(self.datei.read_text()))

    def sichern(self) -> None:
        with self.sperre:
            self.ordner.mkdir(parents=True, exist_ok=True)
            os.chmod(self.ordner, 0o700)
            tmp = self.datei.with_suffix(".tmp")
            tmp.write_text(json.dumps(self.daten, indent=1, ensure_ascii=False))
            os.chmod(tmp, 0o600)
            tmp.replace(self.datei)

    # Zwei Passwörter: „passwort“ für alle, „service_passwort“ für den Bereich „Service“

    def passwort_setzen(self, passwort: str, art: str = "passwort") -> None:
        anderes = "service_passwort" if art == "passwort" else "passwort"
        if self.passwort_pruefen(passwort, anderes):
            raise ValueError("Web-App und Service brauchen verschiedene Passwörter.")
        salz = secrets.token_hex(16)
        runden = 200_000
        h = hashlib.pbkdf2_hmac("sha256", passwort.encode(), bytes.fromhex(salz), runden).hex()
        self.daten[art] = {"salz": salz, "runden": runden, "hash": h}
        self.daten["service_sitzungen"] = {}
        if art == "passwort":
            self.daten["sitzungen"] = {}   # neues Passwort: alle abmelden
        self.sichern()

    def passwort_pruefen(self, passwort: str, art: str = "passwort") -> bool:
        p = self.daten.get(art)
        if not p:
            return False
        h = hashlib.pbkdf2_hmac("sha256", passwort.encode(), bytes.fromhex(p["salz"]), p["runden"]).hex()
        return hmac.compare_digest(h, p["hash"])


# --------------------------------------------------------------------------------------------
# Firmware-Pakete (firmware_paket.py): je Gerät (vortest, platine) liegt eines bereit, in <Daten>/firmware.
# Der Server prüft nur, ob das Paket heil ist. Die Signatur prüft die Falle mit dem Schlüssel in ihrer Firmware.


class Pakete:
    def __init__(self, ordner: Path):
        self.ordner = ordner / "firmware"
        self.alle: dict[str, dict] = {}
        for datei in sorted(self.ordner.glob("*.chipfw")):
            try:
                self._merken(datei.read_bytes(), datei.stat().st_mtime)
            except (PaketFehler, OSError) as e:
                protokoll(f"Firmware-Paket {datei.name} übersprungen: {e}")

    def _merken(self, daten: bytes, zeit: float) -> dict:
        p = {**paket_lesen(daten), "daten": daten, "zeit": zeit}
        self.alle[p["geraet"]] = p
        return p

    def ablegen(self, daten: bytes) -> dict:
        p = self._merken(daten, time.time())
        self.ordner.mkdir(parents=True, exist_ok=True)
        ziel = self.ordner / f"{p['geraet']}.chipfw"   # das Muster im Paket erlaubt nur a–z, 0–9 und -
        tmp = ziel.with_suffix(".tmp")
        tmp.write_bytes(daten)
        tmp.replace(ziel)
        return p

    def entfernen(self, geraet: str) -> dict:
        p = self.alle.pop(geraet)
        (self.ordner / f"{p['geraet']}.chipfw").unlink(missing_ok=True)
        return p


# --------------------------------------------------------------------------------------------
# Zustand im Speicher


class Fehler(Exception):
    def __init__(self, code: int, text: str):
        super().__init__(text)
        self.code = code
        self.text = text


@dataclass
class Einstellungen:
    warten_falle_s: float = 25.0    # lange Abfrage der Falle
    warten_web_s: float = 20.0      # lange Abfrage der Web-App
    online_s: float = 40.0          # so lange gilt eine Falle nach dem letzten Kontakt als verbunden
    angesehen_s: float = 30.0       # Livebild endet, wenn so lange niemand zuschaut
    live_max_s: int = 300           # längstes Livebild auf einmal
    quittung_s: float = 30.0        # danach gilt ein Befehl als unbeantwortet
    update_s: float = 900.0         # ein Update ebenso, es darf über LTE dauern
    fehl_pause_s: float = 1.0       # Pause nach einem falschen Passwort
    fehl_sperre: int = 10           # so viele Fehlversuche je Adresse, dann gesperrt
    sperre_s: float = 300.0
    sitzung_s: float = 30 * 86400
    service_s: float = 12 * 3600    # so lange gilt die Anmeldung im Service
    messen_max_s: int = 600         # längste Messung auf einmal
    probe_s: float = 60.0           # so lange wartet die Falle bei der Probeauslösung auf den Taster
    anfragen_max: int = 5           # offene Kopplungsanfragen zugleich
    zugestellt_s: float = 120.0     # so lange bekommt eine Falle ihr Token noch einmal (Antwort verloren)
    internet: bool = False          # hinter Caddy im Internet (--internet)
    kopplung_s: float = 600.0       # im Internet: so lange dürfen sich nach dem Tippen neue Fallen anmelden


class Falle:
    def __init__(self, fid: str, name: str):
        self.id = fid
        self.name = name
        self.zuletzt = 0.0
        self.ip = ""
        self.wartet = 0
        self.abfrage = 0              # Nummer der neuesten langen Abfrage, ältere geben auf
        self.status: dict[str, str] = {}
        self.befehle: list[dict] = []          # noch nicht zugestellt
        self.verlauf: deque[dict] = deque(maxlen=8)
        self.live_bis = 0.0
        self.live_groesse = "qvga"
        self.angesehen = 0.0
        self.bild = b""
        self.bild_typ = ""
        self.bild_nr = 0
        self.bild_zeit = 0.0
        self.bild_art = ""
        self.empfang: deque[tuple[float, int, str]] = deque(maxlen=60)
        self.update: dict | None = None        # zustand, version, paket, befehl, empfangen, text, zeit, versuche
        self.messen_bis = 0.0                  # Messung für den Servicebereich
        self.messen_gesehen = 0.0
        self.gesehen: dict[str, set] = {}      # Stellungen der Schalter seit dem Beginn der Messung


class Zentrale:
    def __init__(self, speicher: Speicher, e: Einstellungen | None = None):
        self.speicher = speicher
        self.pakete = Pakete(speicher.ordner)
        self.e = e or Einstellungen()
        self.cv = threading.Condition()
        self.start = int(time.time() * 1000)   # daran erkennt die Web-App einen Neustart, Bilder zählen dann ab 1
        self.version = 1
        self.nr = 0
        self.fallen: dict[str, Falle] = {}
        self.anfragen: dict[str, dict] = {}
        self.ereignisse: deque[dict] = deque(maxlen=100)
        self.fehlversuche: dict[str, list] = {}
        self.login_sperre = threading.Lock()        # ein Passwort nach dem anderen prüfen, das kostet Rechenzeit
        self.kopplung_bis = 0.0
        self.buch_stand = int(time.time() * 1000)   # ändert sich mit Chips, Namen und Fängen, siehe buch()
        self.service_stand = self.buch_stand        # ebenso für die Messwerte, siehe service()
        for fid, f in speicher.daten["fallen"].items():
            self.fallen[fid] = Falle(fid, f.get("name") or fid)

    # ---- Hilfen (nur mit self.cv aufrufen)

    def _aendern(self) -> None:
        self.version += 1
        self.cv.notify_all()

    def _buch_aendern(self) -> None:
        self.speicher.sichern()
        self.buch_stand = max(self.buch_stand + 1, int(time.time() * 1000))   # auch nach einem Neustart eine neue Zahl
        self._aendern()

    def _ereignis(self, fid: str, art: str, text: str) -> None:
        name = self.fallen[fid].name if fid in self.fallen else (self.anfragen.get(fid) or {}).get("name", fid)
        self.ereignisse.append({"zeit": time.time(), "falle": fid, "name": name, "art": art, "text": text})
        protokoll(f"{name}: {text}")
        self._aendern()

    def _online(self, f: Falle, jetzt: float) -> bool:
        return f.wartet > 0 or jetzt - f.zuletzt < self.e.online_s

    def _live_laeuft(self, f: Falle, jetzt: float) -> bool:
        return f.live_bis > jetzt and f.bild_art == "live" and jetzt - f.bild_zeit < 10

    def _live_weiter(self, f: Falle, jetzt: float) -> bool:
        return f.live_bis > jetzt and jetzt - f.angesehen < self.e.angesehen_s

    def _befehl_text(self, b: dict | None, f: Falle) -> dict:
        if not b:
            return {"befehl": "keiner"}
        werte = {"befehl": b["befehl"], "nr": b["nr"]}
        if b["befehl"] == "live":
            werte["dauer"] = max(1, math.ceil(f.live_bis - time.time()))
        if b["befehl"] in ("live", "foto"):
            werte["groesse"] = b["groesse"]
        if b["befehl"] == "update":
            werte["version"] = b["version"]
        if b["befehl"] == "messen":
            werte["dauer"] = max(1, math.ceil(f.messen_bis - time.time()))
        if b["befehl"] == "probe":
            werte["frist"] = round(self.e.probe_s)
        return werte

    def _kontakt(self, f: Falle) -> None:
        """Jede Anfrage der Falle beendet ihre ältere lange Abfrage: Die Falle hat nur eine Verbindung,
        schickt sie etwas anderes, hat sie die Abfrage aufgegeben. So geht kein Befehl an eine tote Verbindung."""
        f.zuletzt = time.time()
        f.abfrage += 1
        self.cv.notify_all()

    def _naechster(self, f: Falle) -> dict | None:
        jetzt = time.time()
        while f.befehle:
            b = f.befehle.pop(0)
            if b["befehl"] in ("ausloesen", "probe") and jetzt - b["erstellt"] > self.e.quittung_s:
                # Die Falle war weg, als jemand die Tür schließen wollte. Inzwischen kann alles anders aussehen.
                b.update(erledigt=jetzt, ergebnis="verfallen")
                name = "Auslösen" if b["befehl"] == "ausloesen" else "Probeauslösung"
                self._ereignis(f.id, b["befehl"], f"{name} verfallen, die Falle war nicht erreichbar")
                continue
            if b["befehl"] == "messen" and f.messen_bis <= jetzt:   # inzwischen beendet
                b.update(erledigt=jetzt, ergebnis="beendet")
                continue
            b["zugestellt"] = jetzt
            self._aendern()
            return b
        return None

    # ---- Fänge: Ein Fang bleibt offen, bis jemand in der Web-App „Falle ist wieder leer“ tippt oder die Falle
    # wieder scharf ist. Er steht in der Datei, damit ein Neustart des Servers keine Katze vergisst.

    def _fang_offen(self, fid: str) -> dict | None:
        return next((x for x in reversed(self.speicher.daten["faenge"]) if x["falle"] == fid and not x["ende"]), None)

    def _fang_schliessen(self, fid: str) -> bool:
        fang = self._fang_offen(fid)
        if not fang:
            return False
        fang["ende"] = time.time()
        self._buch_aendern()
        return True

    def _fang_text(self, fid: str) -> dict | None:
        """Der offene Fang für die Web-App, mit den Chips, die seither (oder kurz davor) gelesen wurden."""
        fang = self._fang_offen(fid)
        if not fang:
            return None
        chips: dict[str, dict] = {}
        for c in sorted(self.speicher.daten["chips"], key=lambda c: c["letzte"], reverse=True):
            if c["falle"] == fid and c["letzte"] >= fang["zeit"] - FANG_VORLAUF_S:
                chips.setdefault(c["nummer"], {"nummer": c["nummer"], "test": c["test"],
                                               "name": self.speicher.daten["katzen"].get(c["nummer"], "")})
        return {"zeit": fang["zeit"], "text": fang["text"], "chips": list(chips.values())}

    def _lage(self, f: Falle, jetzt: float) -> str:
        """Der Zustand der Falle in einem Wort, danach richtet sich die Web-App.

        fang: Tür zu, noch nicht geleert. update: Firmware wird getauscht. getrennt: keine Verbindung.
        bereit, startet, aus: laut Falle (scharf=ja|gleich|nein). unbekannt: Sie meldet das nicht (Testfirmware)."""
        if self._fang_offen(f.id):
            return "fang"
        online, u = self._online(f, jetzt), f.update
        if u and u["zustand"] in UPDATE_LAEUFT and (online or u["zustand"] != "freigegeben"
                                                    and jetzt - u["zeit"] < NEUSTART_S):
            return "update"
        if not online:
            return "getrennt"
        return {"ja": "bereit", "gleich": "startet", "nein": "aus"}.get(f.status.get("scharf", ""), "unbekannt")

    # ---- Kopplung

    def anmelden(self, fid: str, name: str, anfrage: str, firmware: str, ip: str) -> dict:
        with self.cv:
            jetzt = time.time()
            for k, a in list(self.anfragen.items()):
                alt = jetzt - a["zuletzt"]
                if (a["zustand"] == "zugestellt" and alt > self.e.zugestellt_s) or alt > 3600:
                    del self.anfragen[k]
                    self._aendern()
            a = self.anfragen.get(fid)
            if a and hmac.compare_digest(a["anfrage"], anfrage):
                a["zuletzt"] = jetzt
                if a["zustand"] in ("zugelassen", "zugestellt"):
                    token = secrets.token_hex(16)
                    alt = self.speicher.daten["fallen"].get(fid, {})
                    neu = {"name": a["name"], "token": hash_text(token), "seit": jetzt}
                    if alt.get("umbenannt"):   # der Name aus der Web-App gilt auch nach neuem Koppeln
                        neu.update(name=alt["name"], umbenannt=True)
                    self.speicher.daten["fallen"][fid] = neu
                    self.speicher.sichern()
                    if fid not in self.fallen:
                        self.fallen[fid] = Falle(fid, neu["name"])
                    self.fallen[fid].name = neu["name"]
                    if a["zustand"] == "zugelassen":
                        self._ereignis(fid, "kopplung", "gekoppelt")
                    a["zustand"] = "zugestellt"
                    self._aendern()
                    return {"zustand": "gekoppelt", "token": token}
                return {"zustand": a["zustand"]}
            if self.e.internet and jetzt > self.kopplung_bis:
                return {"zustand": "geschlossen"}
            offen = sum(1 for x in self.anfragen.values() if x["zustand"] == "wartet")
            if not a and offen >= self.e.anfragen_max:
                return {"zustand": "voll"}
            self.anfragen[fid] = {"id": fid, "name": name or fid, "anfrage": anfrage, "firmware": firmware,
                                  "ip": ip, "seit": jetzt, "zuletzt": jetzt, "zustand": "wartet"}
            neu = "erneut " if fid in self.fallen else ""
            self._ereignis(fid, "kopplung", f"möchte sich {neu}koppeln ({ip}, {firmware or 'Firmware unbekannt'})")
            return {"zustand": "wartet"}

    def kopplung_oeffnen(self) -> None:
        with self.cv:
            self.kopplung_bis = time.time() + self.e.kopplung_s
            self._ereignis("Server", "kopplung", f"Neue Fallen dürfen sich {self.e.kopplung_s / 60:.0f} min lang anmelden")

    def kopplung(self, fid: str, zulassen: bool) -> None:
        with self.cv:
            a = self.anfragen.get(fid)
            if not a or a["zustand"] != "wartet":
                raise KeyError(fid)
            a["zustand"] = "zugelassen" if zulassen else "abgelehnt"
            if zulassen:
                self.kopplung_bis = 0.0   # für jede Falle neu öffnen
            self._ereignis(fid, "kopplung", "zugelassen, wartet auf die Falle" if zulassen else "abgelehnt")

    def entkoppeln(self, fid: str) -> None:
        with self.cv:
            if fid not in self.fallen:
                raise KeyError(fid)
            self._ereignis(fid, "kopplung", "entkoppelt")
            self._fang_schliessen(fid)
            del self.fallen[fid]
            self.speicher.daten["fallen"].pop(fid, None)
            self.speicher.sichern()
            self._aendern()

    def umbenennen(self, fid: str, name: str) -> None:
        with self.cv:
            self.fallen[fid].name = name
            self.speicher.daten["fallen"][fid].update(name=name, umbenannt=True)
            self._buch_aendern()

    def falle_von_token(self, token: str) -> str | None:
        if not token:
            return None
        h = hash_text(token)
        with self.cv:
            for fid, f in self.speicher.daten["fallen"].items():
                if hmac.compare_digest(f["token"], h) and fid in self.fallen:
                    return fid
        return None

    # ---- Falle

    def warten(self, fid: str, status: dict, ip: str) -> dict:
        with self.cv:
            f = self.fallen[fid]
            war_online = self._online(f, time.time())
            f.status, f.ip = status, ip
            f.zuletzt = time.time()
            f.abfrage += 1
            meine = f.abfrage
            f.wartet += 1
            if not war_online:
                self._ereignis(fid, "verbindung", f"verbunden ({status.get('netz', '?')})")
            self._update_abgleich(f)
            if status.get("scharf") == "ja" and self._fang_schliessen(fid):
                self._ereignis(fid, "geleert", "Falle ist wieder scharf, Fang abgeschlossen")
            self._aendern()
            try:
                ende = time.time() + self.e.warten_falle_s
                while not f.befehle and f.abfrage == meine:
                    rest = ende - time.time()
                    if rest <= 0:
                        break
                    self.cv.wait(rest)
                b = self._naechster(f) if f.abfrage == meine else None
                return self._befehl_text(b, f)
            finally:
                f.wartet -= 1
                f.zuletzt = time.time()

    def bild(self, fid: str, daten: bytes, typ: str, art: str) -> dict:
        with self.cv:
            jetzt = time.time()
            f = self.fallen[fid]
            self._kontakt(f)
            f.bild, f.bild_typ, f.bild_art, f.bild_zeit = daten, typ, art, jetzt
            f.bild_nr += 1
            f.empfang.append((jetzt, len(daten), art))
            if art == "foto":
                self._ereignis(fid, "foto", f"Foto, {len(daten) / 1000:.1f} kB".replace(".", ","))
            weiter = art == "live" and self._live_weiter(f, jetzt)
            if art == "live" and not weiter and f.live_bis:
                grund = "niemand schaut zu" if f.live_bis > jetzt else "Zeit abgelaufen"
                f.live_bis = 0
                self._ereignis(fid, "live", f"Livebild beendet: {grund}")
            self._aendern()
            werte = {"weiter": weiter, "rest": max(0, math.ceil(f.live_bis - jetzt)) if weiter else 0}
            b = self._naechster(f)
            if b:
                werte.update(self._befehl_text(b, f))
            return werte

    def quittung(self, fid: str, nr: int, ergebnis: str, text: str) -> None:
        with self.cv:
            f = self.fallen[fid]
            self._kontakt(f)
            for b in f.verlauf:
                if b["nr"] == nr and not b["erledigt"]:
                    b["erledigt"] = time.time()
                    b["ergebnis"], b["text"] = ergebnis, text
                    if b["befehl"] == "live" and ergebnis != "ok" and not any(x["befehl"] == "live" for x in f.befehle):
                        f.live_bis = 0   # Kamera geht nicht: Es kommt kein Bild, nicht bis zum Ende darauf warten
                    if b["befehl"] == "messen" and ergebnis != "ok":
                        f.messen_bis = 0
                        self._service_aendern()
                    dauer = zeit_text(b["erledigt"] - b["erstellt"])
                    if b["befehl"] == "update":
                        self._update_quittung(f, b, dauer)
                        return
                    namen = {"live": "Livebild gestartet", "foto": "Foto aufgenommen", "ping": "Ping",
                             "ausloesen": "Auslösen", "stopp": "Stopp", "messen": "Messung gestartet",
                             "probe": "Probeauslösung"}
                    zusatz = f": {text}" if text else ""
                    self._ereignis(fid, b["befehl"], f"{namen.get(b['befehl'], b['befehl'])} nach {dauer} "
                                   f"({ergebnis}){zusatz}")
                    return

    def ereignis(self, fid: str, art: str, text: str, alter_s: float = 0) -> None:
        with self.cv:
            f = self.fallen[fid]
            self._kontakt(f)
            if art == "fang" and "scharf" in f.status:
                # Läuft gerade ein Livebild, kommt der neue Zustand erst danach. Bis dahin stünde dort „bereit“.
                f.status = {**f.status, "scharf": "nein", "tuer": "zu"}
            if art == "fang" and not self._fang_offen(fid):   # noch einmal gemeldet: Es bleibt derselbe Fang
                faenge = self.speicher.daten["faenge"]
                faenge.append({"falle": fid, "zeit": time.time() - alter_s, "text": text, "ende": None})
                del faenge[:-FAENGE_MAX]
                self._buch_aendern()
            nachtrag = f" (vor {alter_text(alter_s)}, erst jetzt gemeldet)" if alter_s > 60 else ""
            self._ereignis(fid, art, (text or art) + nachtrag)

    def fang_ende(self, fid: str) -> None:
        with self.cv:
            self.fallen[fid]   # unbekannt: KeyError
            if self._fang_schliessen(fid):
                self._ereignis(fid, "geleert", "Fang abgeschlossen (in der Web-App bestätigt)")

    def chip(self, fid: str, nummer: str, start: str, sichtung: int, lesungen: int = 1, erste_s: float = 0,
             letzte_s: float = 0, tier: bool = True, test: bool = False, leser: str = "") -> None:
        """Chipsichtung der Falle. start und sichtung machen sie eindeutig: Dieselbe Meldung noch einmal (Antwort
        verloren) oder ein Nachtrag mit mehr Lesungen ändert den Eintrag, statt einen neuen anzulegen.
        erste_s und letzte_s sind das Alter der ersten und letzten Lesung (die Falle hat keine Uhr)."""
        with self.cv:
            jetzt = time.time()
            self._kontakt(self.fallen[fid])
            chips = self.speicher.daten["chips"]
            for c in reversed(chips):
                if (c["falle"], c["start"], c["sichtung"], c["nummer"]) == (fid, start, sichtung, nummer):
                    if lesungen > c["lesungen"]:
                        c["lesungen"], c["letzte"] = lesungen, jetzt - letzte_s
                        self._buch_aendern()
                    self._aendern()
                    return
            chips.append({"falle": fid, "nummer": nummer, "start": start, "sichtung": sichtung, "lesungen": lesungen,
                          "erste": jetzt - erste_s, "letzte": jetzt - letzte_s, "tier": tier, "test": test,
                          "leser": leser})
            del chips[:-CHIPS_MAX]
            self._buch_aendern()
            name = self.speicher.daten["katzen"].get(nummer)
            text = f"Chip gelesen: {name + ', ' if name else ''}{chip_text(nummer)}"
            if erste_s > 60:
                text += f" (vor {alter_text(erste_s)}, erst jetzt gemeldet)"
            self._ereignis(fid, "chip", text + (" (Test)" if test else ""))

    # ---- Update der Firmware
    # Ablauf: freigegeben (Web-App) → laedt (die Falle holt Teile) → neustart (geladen und geprüft) → fertig, wenn sie
    # sich mit der neuen Version meldet, oder zurueck, wenn sie wieder die alte gestartet hat. Sonst fehler.

    def _update_stand(self, f: Falle, zustand: str, text: str = "") -> None:
        f.update.update(zustand=zustand, text=text, zeit=time.time())
        self._aendern()

    def _update_abgleich(self, f: Falle) -> None:
        """Die Falle fragt nach Befehlen, also lädt sie gerade nichts. Was ist aus dem Update geworden?"""
        u = f.update
        if not u or u["zustand"] not in UPDATE_LAEUFT:
            return
        if f.status.get("version") == u["version"]:
            f.befehle = [b for b in f.befehle if b is not u["befehl"]]
            self._update_stand(f, "fertig")
            self._ereignis(f.id, "update", f"läuft jetzt mit Firmware {u['version']}")
        elif u["zustand"] == "neustart":
            self._update_stand(f, "zurueck", "die neue Firmware kam nicht zurecht, die alte läuft wieder")
            self._ereignis(f.id, "update", f"Update auf {u['version']} gescheitert: {u['text']}")
        elif u["zustand"] == "laedt":
            self._update_stand(f, "fehler", "Laden abgebrochen")
            self._ereignis(f.id, "update", f"Update auf {u['version']}: {u['text']}")
        elif u["befehl"]["zugestellt"] and u["befehl"] not in f.befehle:   # Befehl unterwegs verloren
            u["versuche"] += 1
            if u["versuche"] < 3:
                f.befehle.append(u["befehl"])
            else:
                self._update_stand(f, "fehler", "die Falle reagiert nicht auf den Befehl")
                self._ereignis(f.id, "update", f"Update auf {u['version']}: {u['text']}")

    def _update_quittung(self, f: Falle, b: dict, dauer: str) -> None:
        ok = b["ergebnis"] == "ok"
        if f.update and f.update["befehl"] is b:
            self._update_stand(f, "neustart" if ok else "fehler", b["text"])
        self._ereignis(f.id, "update", f"Firmware {b['version']} geladen und geprüft nach {dauer}, startet neu" if ok
                       else f"Update auf {b['version']} abgebrochen: {b['text'] or b['ergebnis']}")

    def firmware_teil(self, fid: str, version: str, ab: int, laenge: int) -> bytes:
        """Ein Stück des freigegebenen Pakets. In Teilen, damit die Falle es auch über ein wackliges LTE-Netz
        bekommt: Geht eines verloren, holt sie nur dieses noch einmal."""
        with self.cv:
            f = self.fallen[fid]
            self._kontakt(f)
            u = f.update
            if not u or u["zustand"] not in ("freigegeben", "laedt") or u["version"] != version:
                raise Fehler(409, "nicht freigegeben")
            daten = u["paket"]["daten"]
            if not 0 <= ab < len(daten) or laenge < 1:
                raise Fehler(400, "ab oder laenge ungültig")
            teil = daten[ab:ab + min(laenge, TEIL_MAX)]
            u["empfangen"] = ab + len(teil)
            if u["zustand"] == "freigegeben":
                self._ereignis(fid, "update", f"lädt Firmware {version}")
            self._update_stand(f, "laedt")
            return teil

    def update_meldung(self, fid: str, version: str, ok: bool, text: str) -> None:
        """Die Falle nach dem Neustart: neue Firmware läuft, oder sie ist zur alten zurückgekehrt. Sie meldet das, bis
        der Server antwortet, also vielleicht zweimal, und auch nach einem Neustart des Servers."""
        with self.cv:
            f = self.fallen[fid]
            self._kontakt(f)
            zustand = "fertig" if ok else "zurueck"
            u = f.update
            if u and (u["version"], u["zustand"]) == (version, zustand):
                return
            if not u or u["version"] != version:
                f.update = {"version": version, "paket": None, "befehl": None, "empfangen": 0, "versuche": 0}
            self._update_stand(f, zustand, text)
            self._ereignis(fid, "update", f"läuft jetzt mit Firmware {version}" if ok
                           else f"Update auf {version} gescheitert: {text or 'die alte Firmware läuft wieder'}")

    def _update_fuer(self, f: Falle) -> dict | None:
        """Passt ein Paket zu dieser Falle, und ist es neuer? Die Falle prüft dasselbe noch einmal selbst."""
        p = self.pakete.alle.get(f.status.get("geraet", ""))
        return p if p and version_tupel(p["version"]) > version_tupel(f.status.get("version", "")) else None

    def update_freigeben(self, fid: str, version: str) -> int:
        with self.cv:
            f = self.fallen[fid]
            if f.update and f.update["zustand"] in UPDATE_LAEUFT:
                raise Fehler(409, "Es läuft schon ein Update")
            p = self._update_fuer(f)
            if not p or p["version"] != version:
                raise Fehler(409, "Dieses Update passt nicht (mehr) zur Falle")
            if f.status.get("updates") != "ja":
                raise Fehler(409, "Die Firmware der Falle nimmt keine Updates an")
            f.live_bis = f.messen_bis = 0   # Livebild und Messung beenden, die Falle fragt dann nach dem nächsten Befehl
            f.befehle = [b for b in f.befehle if b["befehl"] not in ("live", "foto", "messen", "probe")]
            self.nr += 1
            b = {"nr": self.nr, "befehl": "update", "version": version, "erstellt": time.time(),
                 "zugestellt": None, "erledigt": None, "ergebnis": "", "text": ""}
            f.befehle.append(b)
            f.verlauf.append(b)
            f.update = {"version": version, "paket": p, "befehl": b, "empfangen": 0, "versuche": 0}
            self._update_stand(f, "freigegeben")
            self._ereignis(fid, "update", f"Update auf {version} freigegeben")
            return b["nr"]

    def update_abbrechen(self, fid: str) -> None:
        with self.cv:
            f = self.fallen[fid]
            u = f.update
            if not u or u["zustand"] not in ("freigegeben", "laedt"):
                raise Fehler(409, "Es läuft kein Update, das sich noch abbrechen lässt")
            f.befehle = [b for b in f.befehle if b is not u["befehl"]]
            u["befehl"].update(erledigt=time.time(), ergebnis="abgebrochen")
            f.update = None   # der nächste Teil wird abgelehnt, die Falle behält ihre Firmware
            self._ereignis(fid, "update", f"Update auf {u['version']} abgebrochen")

    def paket_ablegen(self, daten: bytes) -> dict:
        with self.cv:
            p = self.pakete.ablegen(daten)
            self._ereignis("Server", "update", f"Firmware {p['version']} für {p['geraet']} hochgeladen")
            return p

    def paket_entfernen(self, geraet: str) -> None:
        with self.cv:
            if geraet not in self.pakete.alle:
                raise Fehler(404, "kein Paket für dieses Gerät")
            p = self.pakete.entfernen(geraet)
            self._ereignis("Server", "update", f"Firmware {p['version']} für {p['geraet']} entfernt")

    # ---- Servicebereich: Messwerte der Steuerplatine (messwerte.py)
    # Die Falle misst, solange jemand zusieht (Befehl „messen“), dazu einmal am Tag, nach jedem Start und nach jeder
    # Auslösung. Je Falle bleiben der letzte Wert jeder Größe, die Sollwerte vom Einbau und der Verlauf. Das bleibt
    # auch, wenn die Falle entfernt wird: Es gehört zur Platine, und dieselbe Falle hat später dieselbe Kennung.

    def _service(self, fid: str) -> dict:
        return self.speicher.daten["service"].setdefault(
            fid, {"platine": "", "cres_pf": mw.CRES_PF, "werte": {}, "soll": {}, "soll_zeit": None, "verlauf": []})

    def _service_aendern(self, sichern: bool = False) -> None:
        if sichern:
            self.speicher.sichern()
        self.service_stand = max(self.service_stand + 1, int(time.time() * 1000))
        self._aendern()

    def _service_kann(self, f: Falle) -> bool:
        return f.status.get("service") == "ja"

    def messwerte(self, fid: str, kv: dict) -> dict:
        with self.cv:
            jetzt = time.time()
            f = self.fallen[fid]
            self._kontakt(f)
            s, anlass, neu = self._service(fid), kv.get("anlass", ""), mw.werte_lesen(kv)
            if anlass not in mw.ANLAESSE:
                raise Fehler(400, "anlass ungültig")
            for name, wert in neu.items():
                s["werte"][name] = [wert, jetzt]
            # Während der Messung kommt kein /falle/warten, der Zustand für die einfachen Ansichten steht hier
            status = {"scharf": kv["scharf"]} if kv.get("scharf") in ("ja", "nein", "gleich") else {}
            if "tuer_zu" in neu:
                status["tuer"] = "zu" if neu["tuer_zu"] else "offen"
            if "schalter_funk" in neu:
                status["betrieb"] = "funk" if neu["schalter_funk"] else "auto"
            if "laufzeit" in neu:
                status["laufzeit"] = str(int(neu["laufzeit"]))
            f.status = {**f.status, **{k: v for k, v in status.items() if k in f.status}}
            live = anlass == "live"
            weiter = f.messen_bis > jetzt and jetzt - f.messen_gesehen < self.e.angesehen_s
            if live and weiter:
                for name in mw.EINGAENGE:
                    if name in neu:
                        f.gesehen.setdefault(name, set()).add(neu[name])
            ende = live and not weiter
            if ende and f.messen_bis:
                self._ereignis(fid, "messen", "Messung beendet: "
                               + ("niemand schaut zu" if f.messen_bis > jetzt else "Zeit abgelaufen"))
            if ende:
                f.messen_bis = 0
            if ende or not live:
                eintrag = mw.verlauf_eintrag(neu, jetzt, anlass)
                if eintrag:
                    s["verlauf"].append(eintrag)
                    del s["verlauf"][:-mw.VERLAUF_MAX]
            self._service_aendern(sichern=ende or not live)
            werte = {"weiter": live and weiter, "rest": max(0, math.ceil(f.messen_bis - jetzt)) if live and weiter else 0}
            b = self._naechster(f) if live else None   # nach den anderen Meldungen fragt die Falle selbst nach
            if b:
                werte.update(self._befehl_text(b, f))
            return werte

    def service(self) -> dict:
        """Alles für den Servicebereich. Wer das abholt, schaut zu: Sonst endet die Messung nach 30 s."""
        with self.cv:
            jetzt, fallen = time.time(), []
            for f in self.fallen.values():
                misst = f.messen_bis > jetzt
                if misst:
                    f.messen_gesehen = jetzt
                s = self._service(f.id)
                gruppen = mw.Bericht(s["werte"], s["soll"], s["cres_pf"], f.gesehen if misst else None).gruppen()
                fallen.append({
                    "id": f.id, "kann": self._service_kann(f), "misst": misst,
                    "rest_s": max(0, round(f.messen_bis - jetzt)),
                    "platine": s["platine"], "cres_pf": s["cres_pf"], "soll_zeit": s["soll_zeit"],
                    "gruppen": gruppen, "bilanz": mw.bilanz(gruppen),
                    "gemessen": max((z for _, z in s["werte"].values()), default=None),
                    "verlauf": [mw.verlauf_zeile(x) for x in reversed(s["verlauf"][-30:])]})
            return {"stand": self.service_stand, "fallen": fallen}

    def messen(self, fid: str, an: bool) -> int | None:
        with self.cv:
            f, jetzt = self.fallen[fid], time.time()
            if not an:
                f.befehle = [b for b in f.befehle if b["befehl"] != "messen"]
                if f.messen_bis:
                    f.messen_bis = 0
                    self._ereignis(fid, "messen", "Messung beendet")
                self._service_aendern(sichern=True)
                return None
            self._service_pruefen(f, jetzt)
            if f.live_bis > jetzt:
                raise Fehler(409, "Gerade läuft das Livebild. Beende es zuerst, beides zugleich kann die Falle nicht")
            laeuft = f.messen_bis > jetzt
            f.messen_bis, f.messen_gesehen = jetzt + self.e.messen_max_s, jetzt
            if laeuft:
                self._service_aendern()
                return None   # läuft schon, nur verlängert
            f.gesehen = {}
            nr = self._einreihen(f, "messen")
            self._service_aendern()
            return nr

    def probe(self, fid: str) -> int:
        """Probeauslösung: Die Falle wartet, bis vor Ort jemand den Taster drückt, und prüft selbst noch einmal.
        Dabei läuft immer eine Messung. Endet sie, weil niemand mehr zusieht, bricht die Falle ab."""
        with self.cv:
            f, jetzt = self.fallen[fid], time.time()
            self._service_pruefen(f, jetzt)
            lage = self._lage(f, jetzt)
            if lage == "fang":
                raise Fehler(409, "Die Falle ist zu. Erst leeren und unter „Falle“ bestätigen")
            if lage != "aus":
                raise Fehler(409, "Nur wenn die Falle nicht scharf ist. Schalte sie zuerst aus")
            self.messen(fid, True)
            return self._einreihen(f, "probe")

    def _service_pruefen(self, f: Falle, jetzt: float) -> None:
        if not self._online(f, jetzt):
            raise Fehler(409, "Die Falle hat gerade keine Verbindung")
        if not self._service_kann(f):
            raise Fehler(409, "Diese Firmware liefert keine Messwerte. Das kann erst die Steuerplatine")
        if f.update and f.update["zustand"] in UPDATE_LAEUFT:
            raise Fehler(409, "Es läuft ein Update")

    def sollwerte(self, fid: str, speichern: bool) -> int:
        with self.cv:
            self.fallen[fid]   # unbekannt: KeyError
            s, jetzt = self._service(fid), time.time()
            soll = mw.soll_aus(s["werte"], jetzt) if speichern else {}
            if speichern and not soll:
                raise Fehler(409, "Es gibt keine frischen Messwerte. Starte zuerst eine Messung")
            s.update(soll=soll, soll_zeit=jetzt if speichern else None)
            self._ereignis(fid, "service", f"Sollwerte gespeichert ({len(soll)} Werte)" if speichern else "Sollwerte gelöscht")
            self._service_aendern(sichern=True)
            return len(soll)

    def platine(self, fid: str, name: str, cres_pf: float) -> None:
        """Beschriftung der Platine und die Kapazität von C25 bis C31, daraus rechnet der Bericht den Abgleich."""
        with self.cv:
            self.fallen[fid]
            self._service(fid).update(platine=name, cres_pf=cres_pf)
            self._service_aendern(sichern=True)

    # ---- Web-App

    def katze(self, nummer: str, name: str) -> None:
        """Name zu einer Chipnummer, leer = löschen. Gilt für alle Fallen."""
        with self.cv:
            katzen = self.speicher.daten["katzen"]
            if name:
                katzen[nummer] = name
            else:
                katzen.pop(nummer, None)
            self._buch_aendern()

    def buch(self) -> dict:
        """Katzen und Verlauf für die Web-App. Eigene Abfrage, weil sich der Zustand mit jedem Bild ändert und dies
        nicht: Sie holt es neu, wenn „buch“ im Zustand eine andere Zahl ist."""
        with self.cv:
            namen = self.speicher.daten["katzen"]

            def ort(fid: str) -> str:
                return self.fallen[fid].name if fid in self.fallen else "entfernte Falle"

            katzen = {n: {"nummer": n, "name": name, "zuletzt": None, "ort": ""} for n, name in namen.items()}
            verlauf = []
            for c in self.speicher.daten["chips"]:
                n = c["nummer"]
                k = katzen.setdefault(n, {"nummer": n, "name": "", "zuletzt": None, "ort": ""})
                if k["zuletzt"] is None or c["letzte"] >= k["zuletzt"]:
                    k.update(zuletzt=c["letzte"], ort=ort(c["falle"]))
                verlauf.append({"art": "chip", "zeit": c["erste"], "bis": c["letzte"], "ort": ort(c["falle"]), "nummer": n,
                                "name": namen.get(n, ""), "test": c["test"]})
            for x in self.speicher.daten["faenge"]:
                verlauf.append({"art": "fang", "zeit": x["zeit"], "ort": ort(x["falle"]), "text": x["text"],
                                "ende": x["ende"]})
            return {"buch": self.buch_stand,
                    "katzen": sorted(katzen.values(), key=lambda k: k["zuletzt"] or 0, reverse=True),
                    "verlauf": sorted(verlauf, key=lambda v: v["zeit"], reverse=True)[:VERLAUF_MAX]}

    def befehl_neu(self, fid: str, art: str, dauer: int = 60, groesse: str = "qvga") -> int | None:
        with self.cv:
            f = self.fallen[fid]
            jetzt = time.time()
            if art == "stopp":
                f.befehle = [b for b in f.befehle if b["befehl"] != "live"]
                if f.live_bis:
                    f.live_bis = 0
                    self._ereignis(fid, "live", "Livebild gestoppt")
                self._aendern()
                return None
            if f.update and f.update["zustand"] in UPDATE_LAEUFT:
                raise Fehler(409, "Es läuft ein Update")
            if art == "live":
                f.messen_bis = 0   # das Bild geht vor, die Falle kann nur eines von beiden
                f.live_bis = jetzt + max(10, min(int(dauer), self.e.live_max_s))
                f.angesehen = jetzt
                if self._live_laeuft(f, jetzt) and groesse == f.live_groesse:
                    self._aendern()
                    return None   # läuft schon, nur verlängert
                f.live_groesse = groesse
            return self._einreihen(f, art, groesse)

    def _einreihen(self, f: Falle, art: str, groesse: str = "") -> int:
        jetzt = time.time()
        for b in f.befehle:
            if b["befehl"] == art:
                if art == "live":
                    b["groesse"] = groesse
                if art in ("ausloesen", "probe"):
                    b["erstellt"] = jetzt   # noch einmal bestätigt, die Frist beginnt neu
                return b["nr"]
        self.nr += 1
        b = {"nr": self.nr, "befehl": art, "groesse": groesse, "erstellt": jetzt,
             "zugestellt": None, "erledigt": None, "ergebnis": "", "text": ""}
        f.befehle.append(b)
        f.verlauf.append(b)
        self._aendern()
        return b["nr"]

    def bild_holen(self, fid: str, nach: int, warten_s: float | None = None) -> tuple | None:
        with self.cv:
            f = self.fallen[fid]
            f.angesehen = time.time()
            ende = time.time() + (self.e.warten_web_s if warten_s is None else warten_s)
            while f.bild_nr <= nach and fid in self.fallen:
                rest = ende - time.time()
                if rest <= 0:
                    break
                self.cv.wait(rest)
            f.angesehen = time.time()
            if f.bild_nr <= nach or not f.bild:
                return None
            return f.bild, f.bild_typ, f.bild_nr, time.time() - f.bild_zeit, f.bild_art

    def zustand(self, version: int, warten_s: float | None = None, sitzung: str = "") -> dict:
        with self.cv:
            ende = time.time() + (self.e.warten_web_s if warten_s is None else warten_s)
            while self.version == version:
                rest = ende - time.time()
                if rest <= 0:
                    break
                self.cv.wait(rest)
            jetzt = time.time()
            katzen = self.speicher.daten["katzen"]
            chips: dict[str, list] = {}
            for c in self.speicher.daten["chips"]:
                chips.setdefault(c["falle"], []).append(c)
            fallen = []
            for f in self.fallen.values():
                neu = [x for x in f.empfang if x[2] == "live" and jetzt - x[0] < 6]
                fps = (len(neu) - 1) / (neu[-1][0] - neu[0][0]) if len(neu) > 2 and neu[-1][0] > neu[0][0] else 0
                kb = sum(x[1] for x in neu) / len(neu) / 1000 if neu else 0
                befehle = []
                for b in f.verlauf:
                    if b["erledigt"]:
                        zustand = "erledigt"
                    elif jetzt - b["erstellt"] > {"update": self.e.update_s, "probe": self.e.probe_s + self.e.quittung_s}.get(
                            b["befehl"], self.e.quittung_s):
                        zustand = "keine Antwort"
                    else:
                        zustand = "zugestellt" if b["zugestellt"] else "wartet"
                    befehle.append({"nr": b["nr"], "befehl": b["befehl"], "zustand": zustand, "zeit": b["erstellt"],
                                    "dauer_s": round(b["erledigt"] - b["erstellt"], 3) if b["erledigt"] else None,
                                    "ergebnis": b["ergebnis"], "text": b["text"]})
                u, p = f.update, self._update_fuer(f)
                fallen.append({
                    "id": f.id, "name": f.name, "online": self._online(f, jetzt),
                    "lage": self._lage(f, jetzt), "fang": self._fang_text(f.id),
                    "zuletzt_s": round(jetzt - f.zuletzt, 1) if f.zuletzt else None,
                    "status": f.status,
                    "live": {"aktiv": f.live_bis > jetzt, "rest_s": max(0, round(f.live_bis - jetzt)),
                             "groesse": f.live_groesse, "fps": round(fps, 2), "kb": round(kb, 1),
                             "kbs": round(fps * kb, 1)},
                    "bild": {"nr": f.bild_nr, "alter_s": round(jetzt - f.bild_zeit, 1) if f.bild_zeit else None,
                             "zeit": f.bild_zeit or None, "art": f.bild_art, "kb": round(len(f.bild) / 1000, 1)},
                    "befehle": list(reversed(befehle)),
                    "chips": [{"nummer": c["nummer"], "name": katzen.get(c["nummer"], ""), "erste": c["erste"],
                               "zeit": c["letzte"], "alter_s": round(max(0, jetzt - c["letzte"]), 1),
                               "lesungen": c["lesungen"],
                               "tier": c["tier"], "test": c["test"]}
                              for c in sorted(chips.get(f.id, []), key=lambda c: c["letzte"],
                                              reverse=True)[:CHIPS_JE_FALLE]],
                    "update": {
                        "verfuegbar": p and {"version": p["version"], "programm": p["programm"], "gebaut": p["gebaut"],
                                             "kb": round(p["groesse"] / 1000)},
                        "annahme": f.status.get("updates") == "ja",
                        "stand": u and {"version": u["version"], "zustand": u["zustand"], "text": u["text"],
                                        "alter_s": round(jetzt - u["zeit"], 1),
                                        "anteil": round(u["empfangen"] / len(u["paket"]["daten"]), 3) if u["paket"]
                                        else None}},
                })
            anfragen = [{"id": a["id"], "name": a["name"], "ip": a["ip"], "firmware": a["firmware"],
                         "seit_s": round(jetzt - a["seit"])}
                        for a in self.anfragen.values() if a["zustand"] == "wartet"]
            firmware = [{"geraet": p["geraet"], "programm": p["programm"], "version": p["version"],
                         "gebaut": p["gebaut"], "kb": round(p["groesse"] / 1000), "zeit": p["zeit"]}
                        for _, p in sorted(self.pakete.alle.items())]
            rest = self.service_rest(sitzung)
            antwort = {"version": self.version, "start": self.start, "jetzt": jetzt, "fallen": fallen,
                       "anfragen": anfragen, "buch": self.buch_stand,
                       "kopplung": {"noetig": self.e.internet, "rest_s": max(0, round(self.kopplung_bis - jetzt))},
                       "service": {"an": rest > 0, "rest_s": round(rest),
                                   "passwort": bool(self.speicher.daten.get("service_passwort"))}}
            if rest > 0:   # Protokoll, Pakete und Messwerte gehen nur an den Service
                antwort["service"]["stand"] = self.service_stand
                antwort.update(firmware=firmware, ereignisse=list(reversed(self.ereignisse))[:50])
            return antwort

    # ---- Anmeldung in der Web-App

    def login(self, ip: str, passwort: str, art: str = "passwort", sitzung: str = "") -> str | None:
        """art „service_passwort“: Anmeldung im Service, mit der bestehenden Sitzung oder ohne. Die Sperre nach
        falschen Passwörtern zählt für beide getrennt, sonst könnte man sie mit dem anderen Passwort zurücksetzen."""
        jetzt, wer, wo = time.time(), (art, ip), "Service" if art == "service_passwort" else "Web-App"
        with self.login_sperre:   # sonst kämen viele Versuche zugleich an der Sperre vorbei
            with self.cv:
                for k in [k for k, v in self.fehlversuche.items() if jetzt - v[1] >= self.e.sperre_s]:
                    del self.fehlversuche[k]
                if self.fehlversuche.get(wer, [0])[0] >= self.e.fehl_sperre:
                    raise Fehler(429, "Zu oft das falsche Passwort. "
                                      "Warte ein paar Minuten und versuche es dann noch einmal.")
            richtig = self.speicher.passwort_pruefen(passwort, art)
            if not richtig:
                with self.cv:
                    fehl = self.fehlversuche.setdefault(wer, [0, 0.0])
                    fehl[0] += 1
                    fehl[1] = jetzt
                    protokoll(f"{wo}: falsches Passwort von {ip} ({fehl[0]}.)")
        if richtig:
            with self.cv:
                self.fehlversuche.pop(wer, None)
                daten = self.speicher.daten
                for liste in (daten["sitzungen"], daten["service_sitzungen"]):
                    for k in [k for k, ablauf in liste.items() if ablauf < jetzt]:
                        del liste[k]
                token = sitzung if sitzung and hash_text(sitzung) in daten["sitzungen"] else secrets.token_urlsafe(32)
                daten["sitzungen"].setdefault(hash_text(token), jetzt + self.e.sitzung_s)
                if art == "service_passwort":
                    daten["service_sitzungen"][hash_text(token)] = jetzt + self.e.service_s
                self.speicher.sichern()
                protokoll(f"{wo}: angemeldet von {ip}")
                self._aendern()   # die Web-App wartet auf den neuen Zustand
                return token
        time.sleep(self.e.fehl_pause_s)
        return None

    def service_rest(self, token: str) -> float:
        """So viele Sekunden gilt die Anmeldung im Service noch. Nur zusammen mit einer gültigen Sitzung."""
        with self.cv:
            daten, h, jetzt = self.speicher.daten, hash_text(token), time.time()
            if not token or daten["sitzungen"].get(h, 0) <= jetzt:
                return 0
            return max(0.0, daten["service_sitzungen"].get(h, 0) - jetzt)

    def service_ende(self, token: str) -> None:
        with self.cv:
            if self.speicher.daten["service_sitzungen"].pop(hash_text(token), None):
                self.speicher.sichern()
                self._aendern()

    def sitzung_gueltig(self, token: str) -> bool:
        if not token:
            return False
        with self.cv:
            ablauf = self.speicher.daten["sitzungen"].get(hash_text(token))
            return bool(ablauf and ablauf > time.time())

    def logout(self, token: str) -> None:
        with self.cv:
            self.speicher.daten["service_sitzungen"].pop(hash_text(token), None)
            if self.speicher.daten["sitzungen"].pop(hash_text(token), None):
                self.speicher.sichern()


# --------------------------------------------------------------------------------------------
# HTTP


STATISCH = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/index.html": ("index.html", "text/html; charset=utf-8"),
    "/app.js": ("app.js", "text/javascript; charset=utf-8"),
    "/basis.js": ("basis.js", "text/javascript; charset=utf-8"),
    "/service.js": ("service.js", "text/javascript; charset=utf-8"),
    "/technik.js": ("technik.js", "text/javascript; charset=utf-8"),
    "/stil.css": ("stil.css", "text/css; charset=utf-8"),
    "/manifest.webmanifest": ("manifest.webmanifest", "application/manifest+json"),
}
SICHERHEIT = {
    "Content-Security-Policy": "default-src 'self'; img-src 'self' blob:; script-src 'self'; style-src 'self'; "
                               "connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'",
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
}
SICHERHEIT_INTERNET = {
    "Strict-Transport-Security": "max-age=31536000",
    "X-Robots-Tag": "noindex, nofollow",
}
COOKIE = "chipread"
COOKIE_INTERNET = "__Host-chipread"   # den nimmt der Browser nur über HTTPS und nur von genau diesem Namen an


class Anfrage(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server_version = "ChipRead/1"
    sys_version = ""
    timeout = 90
    zentrale: Zentrale
    symbole: dict[str, bytes] = {}
    symbole_sperre = threading.Lock()

    def log_message(self, *args) -> None:   # kein Zugriffsprotokoll, Ereignisse stehen im Protokoll
        pass

    def do_GET(self) -> None:
        self._verteilen("GET")

    def do_POST(self) -> None:
        self._verteilen("POST")

    # ---- Grundlagen

    def _verteilen(self, methode: str) -> None:
        url = urllib.parse.urlsplit(self.path)
        frage = {k: v[0] for k, v in urllib.parse.parse_qs(url.query).items()}
        try:
            if url.path.startswith("/falle/"):
                self._falle(methode, url.path, frage)
            elif url.path.startswith("/api/"):
                self._web(methode, url.path, frage)
            elif methode == "GET":
                self._statisch(url.path)
            else:
                raise Fehler(405, "Methode nicht erlaubt")
        except Fehler as e:
            if url.path.startswith("/falle/"):
                self._senden(e.code, kv_text({"fehler": e.text}), "text/plain; charset=utf-8")
            else:
                self._senden(e.code, json.dumps({"fehler": e.text}).encode(), "application/json", web=True)
        except (BrokenPipeError, ConnectionResetError, TimeoutError):
            self.close_connection = True

    def _koerper(self, laenge_max: int) -> bytes:
        if self.headers.get("Transfer-Encoding"):
            self.close_connection = True
            raise Fehler(411, "Content-Length fehlt")
        try:
            n = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            self.close_connection = True
            raise Fehler(400, "Content-Length ungültig")
        if n < 0 or n > laenge_max:
            self.close_connection = True
            raise Fehler(413, "zu groß")
        return self.rfile.read(n) if n else b""

    def _senden(self, code: int, daten: bytes, typ: str, extra: dict | None = None, web: bool = False) -> None:
        self.send_response(code)
        self.send_header("Content-Type", typ)
        self.send_header("Content-Length", str(len(daten)))
        self.send_header("Cache-Control", "no-store")
        if web:
            for k, v in {**SICHERHEIT, **(SICHERHEIT_INTERNET if self.zentrale.e.internet else {})}.items():
                self.send_header(k, v)
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        if self.close_connection:
            self.send_header("Connection", "close")
        self.end_headers()
        self.wfile.write(daten)

    def _json(self, daten: dict, code: int = 200, extra: dict | None = None) -> None:
        self._senden(code, json.dumps(daten, ensure_ascii=False).encode(), "application/json; charset=utf-8",
                     extra, web=True)

    def _ip(self) -> str:
        """Adresse der Gegenseite. Hinter Caddy steht sie im Kopf, den Caddy selbst setzt (letzter Eintrag)."""
        ip = self.client_address[0]
        if self.zentrale.e.internet and ip == "127.0.0.1":
            try:
                ip = str(ipaddress.ip_address(self.headers.get("X-Forwarded-For", "").split(",")[-1].strip()))
            except ValueError:
                pass
        return ip

    def _ip_sperre(self) -> str:
        """Wofür die Sperre nach falschen Passwörtern gilt: bei IPv6 das ganze /64, das hat ein Anschluss für sich."""
        ip = ipaddress.ip_address(self._ip().split("%")[0])
        return str(ipaddress.ip_network(f"{ip}/64", strict=False)) if ip.version == 6 else str(ip)

    def _cookie(self, wert: str, dauer_s: float) -> dict:
        name, sicher = (COOKIE_INTERNET, "Secure; ") if self.zentrale.e.internet else (COOKIE, "")
        return {"Set-Cookie": f"{name}={wert}; {sicher}HttpOnly; SameSite=Strict; Path=/; Max-Age={int(dauer_s)}"}

    # ---- Falle

    def _falle(self, methode: str, pfad: str, frage: dict) -> None:
        z = self.zentrale
        if methode != "POST":
            raise Fehler(405, "nur POST")
        if pfad == "/falle/anmelden":
            kv = kv_lesen(self._koerper(4096))
            fid = kv.get("id", "").lower()
            anfrage = kv.get("anfrage", "")
            if not ID_MUSTER.match(fid) or not re.fullmatch(r"[0-9a-f]{16,64}", anfrage):
                raise Fehler(400, "id oder anfrage ungültig")
            antwort = z.anmelden(fid, text_sauber(kv.get("name", ""), 40), anfrage,
                                 text_sauber(kv.get("firmware", ""), 60), self._ip())
            self._senden(200, kv_text(antwort), "text/plain; charset=utf-8")
            return
        auth = self.headers.get("Authorization", "")
        fid = z.falle_von_token(auth[7:].strip() if auth.startswith("Bearer ") else "")
        if not fid:
            self.close_connection = True   # Körper nicht gelesen
            raise Fehler(401, "unbekannt")
        try:
            if pfad == "/falle/warten":
                status = {k: text_sauber(v, 120 if k == "hinweis" else 40)
                          for k, v in list(kv_lesen(self._koerper(4096)).items())[:20]}
                antwort = z.warten(fid, status, self._ip())
            elif pfad == "/falle/bild":
                daten = self._koerper(BILD_MAX)
                typ = self.headers.get("Content-Type", "image/jpeg")
                if typ not in ("image/jpeg", "image/png") or not daten:
                    raise Fehler(415, "nur image/jpeg oder image/png")
                art = frage.get("art", "live")
                antwort = z.bild(fid, daten, typ, art if art in ("live", "foto") else "live")
            elif pfad == "/falle/quittung":
                kv = kv_lesen(self._koerper(4096))
                z.quittung(fid, int(kv.get("nr", "0") or 0), text_sauber(kv.get("ergebnis", ""), 20),
                           text_sauber(kv.get("text", ""), 120))
                antwort = {"ok": 1}
            elif pfad == "/falle/ereignis":
                kv = kv_lesen(self._koerper(4096))
                z.ereignis(fid, text_sauber(kv.get("art", "ereignis"), 20), text_sauber(kv.get("text", ""), 120),
                           max(0, int(kv.get("alter_ms", "0"))) / 1000)
                antwort = {"ok": 1}
            elif pfad == "/falle/chip":
                kv = kv_lesen(self._koerper(4096))
                nummer, start = kv.get("nummer", ""), kv.get("start", "")
                if not chip_gueltig(nummer) or not re.fullmatch(r"[0-9a-f]{1,16}", start):
                    raise Fehler(400, "nummer oder start ungültig")
                erste_s = max(0, int(kv.get("erste_ms", "0"))) / 1000
                z.chip(fid, nummer, start, int(kv.get("sichtung", "0")), max(1, int(kv.get("lesungen", "1"))),
                       erste_s, min(erste_s, max(0, int(kv.get("letzte_ms", "0"))) / 1000),
                       kv.get("tier", "1") == "1", kv.get("test") == "1", text_sauber(kv.get("leser", ""), 20))
                antwort = {"ok": 1}
            elif pfad == "/falle/messwerte":
                antwort = z.messwerte(fid, kv_lesen(self._koerper(4096)))
            elif pfad == "/falle/firmware":
                kv = kv_lesen(self._koerper(4096))
                teil = z.firmware_teil(fid, kv.get("version", ""), int(kv.get("ab", "0")), int(kv.get("laenge", "0")))
                self._senden(200, teil, "application/octet-stream")
                return
            elif pfad == "/falle/update":
                kv = kv_lesen(self._koerper(4096))
                if version_tupel(kv.get("version", ""))[0] < 0 or kv.get("ergebnis") not in ("ok", "zurueck"):
                    raise Fehler(400, "version oder ergebnis ungültig")
                z.update_meldung(fid, kv["version"], kv["ergebnis"] == "ok", text_sauber(kv.get("text", ""), 120))
                antwort = {"ok": 1}
            else:
                self.close_connection = True   # Körper nicht gelesen
                raise Fehler(404, "unbekannt")
        except KeyError:
            raise Fehler(401, "unbekannt")   # während der Anfrage entkoppelt
        except ValueError:
            raise Fehler(400, "Angabe ungültig")
        self._senden(200, kv_text(antwort), "text/plain; charset=utf-8")

    # ---- Web-App

    def _sitzung(self) -> str:
        for teil in self.headers.get("Cookie", "").split(";"):
            name, _, wert = teil.strip().partition("=")
            if name == (COOKIE_INTERNET if self.zentrale.e.internet else COOKIE):
                return wert
        return ""

    def _web(self, methode: str, pfad: str, frage: dict) -> None:
        z = self.zentrale
        if pfad == "/api/firmware" and methode == "POST":   # großer Körper, erst lesen, wenn alles stimmt
            if self.headers.get("X-ChipRead") != "1" or not z.sitzung_gueltig(self._sitzung()):
                self.close_connection = True
                raise Fehler(401, "anmelden")
            if not z.service_rest(self._sitzung()):
                self.close_connection = True
                raise Fehler(403, "Dafür musst du im Service angemeldet sein")
            try:
                p = z.paket_ablegen(self._koerper(DATEI_MAX))
            except PaketFehler as e:
                raise Fehler(400, str(e))
            self._json({"ok": True, "geraet": p["geraet"], "version": p["version"]})
            return
        koerper = self._koerper(4096) if methode == "POST" else b""
        if methode == "POST" and self.headers.get("X-ChipRead") != "1":
            raise Fehler(403, "Anfrage nicht aus der Web-App")
        try:
            daten = json.loads(koerper) if koerper else {}
        except json.JSONDecodeError:
            raise Fehler(400, "kein JSON")
        if not isinstance(daten, dict):
            raise Fehler(400, "kein JSON-Objekt")

        if pfad == "/api/login" and methode == "POST":
            if not z.speicher.daten.get("passwort"):
                raise Fehler(503, "Auf dem Server ist noch kein Passwort festgelegt")
            token = z.login(self._ip_sperre(), str(daten.get("passwort", "")))
            if not token:
                raise Fehler(401, "Passwort falsch")
            self._json({"ok": True}, extra=self._cookie(token, z.e.sitzung_s))
            return
        sitzung = self._sitzung()
        if pfad == "/api/service/login" and methode == "POST":
            if not z.speicher.daten.get("service_passwort"):
                raise Fehler(503, "Auf dem Server ist noch kein Service-Passwort festgelegt")
            token = z.login(self._ip_sperre(), str(daten.get("passwort", "")), "service_passwort", sitzung)
            if not token:
                raise Fehler(403, "Das Service-Passwort stimmt nicht")   # 401 hieße: von der Web-App abgemeldet
            self._json({"ok": True}, extra=self._cookie(token, z.e.sitzung_s))
            return
        if not z.sitzung_gueltig(sitzung):
            raise Fehler(401, "anmelden")
        if pfad in NUR_SERVICE and not z.service_rest(sitzung):
            raise Fehler(403, "Dafür musst du im Service angemeldet sein")

        try:
            if pfad == "/api/zustand" and methode == "GET":
                self._json(z.zustand(int(frage.get("version", "0") or 0), sitzung=sitzung))
            elif pfad == "/api/buch" and methode == "GET":
                self._json(z.buch())
            elif pfad == "/api/bild" and methode == "GET":
                b = z.bild_holen(frage.get("falle", ""), int(frage.get("nach", "0") or 0))
                if not b:
                    self._senden(204, b"", "text/plain", web=True)
                    return
                daten_bild, typ, nr, alter, art = b
                self._senden(200, daten_bild, typ, {"X-Bild-Nr": str(nr), "X-Bild-Alter": f"{alter:.2f}",
                                                    "X-Bild-Art": art}, web=True)
            elif pfad == "/api/befehl" and methode == "POST":
                art = daten.get("befehl")
                groesse = daten.get("groesse", "qvga")
                if art not in BEFEHLE or groesse not in GROESSEN:
                    raise Fehler(400, "Befehl unbekannt")
                nr = z.befehl_neu(str(daten.get("falle", "")), art, int(daten.get("dauer", 60) or 60), groesse)
                self._json({"ok": True, "nr": nr})
            elif pfad == "/api/kopplung" and methode == "POST":
                z.kopplung(str(daten.get("id", "")), bool(daten.get("zulassen")))
                self._json({"ok": True})
            elif pfad == "/api/kopplung-oeffnen" and methode == "POST":
                z.kopplung_oeffnen()
                self._json({"ok": True})
            elif pfad == "/api/katze" and methode == "POST":
                nummer = str(daten.get("nummer", ""))
                if not chip_gueltig(nummer):
                    raise Fehler(400, "Das ist keine Chipnummer (15 Ziffern)")
                z.katze(nummer, text_sauber(str(daten.get("name") or ""), 40))
                self._json({"ok": True})
            elif pfad == "/api/fang-ende" and methode == "POST":
                z.fang_ende(str(daten.get("falle", "")))
                self._json({"ok": True})
            elif pfad == "/api/falle-name" and methode == "POST":
                name = text_sauber(str(daten.get("name") or ""), 40)
                if not name:
                    raise Fehler(400, "Der Name fehlt")
                z.umbenennen(str(daten.get("id", "")), name)
                self._json({"ok": True})
            elif pfad == "/api/update" and methode == "POST":
                nr = z.update_freigeben(str(daten.get("falle", "")), str(daten.get("version", "")))
                self._json({"ok": True, "nr": nr})
            elif pfad == "/api/update-abbrechen" and methode == "POST":
                z.update_abbrechen(str(daten.get("falle", "")))
                self._json({"ok": True})
            elif pfad == "/api/firmware-entfernen" and methode == "POST":
                z.paket_entfernen(str(daten.get("geraet", "")))
                self._json({"ok": True})
            elif pfad == "/api/entkoppeln" and methode == "POST":
                z.entkoppeln(str(daten.get("id", "")))
                self._json({"ok": True})
            elif pfad == "/api/service" and methode == "GET":
                self._json(z.service())
            elif pfad == "/api/service/logout" and methode == "POST":
                z.service_ende(sitzung)
                self._json({"ok": True})
            elif pfad == "/api/service/messen" and methode == "POST":
                self._json({"ok": True, "nr": z.messen(str(daten.get("falle", "")), bool(daten.get("an")))})
            elif pfad == "/api/service/probe" and methode == "POST":
                self._json({"ok": True, "nr": z.probe(str(daten.get("falle", "")))})
            elif pfad == "/api/service/soll" and methode == "POST":
                self._json({"ok": True, "werte": z.sollwerte(str(daten.get("falle", "")), bool(daten.get("speichern")))})
            elif pfad == "/api/service/platine" and methode == "POST":
                cres = float(daten.get("cres_pf") or mw.CRES_PF)
                if not 0 < cres <= mw.CRES_MAX_PF:
                    raise Fehler(400, "Die Kapazität passt nicht. Trage die Summe von C25 bis C31 in pF ein")
                z.platine(str(daten.get("falle", "")), text_sauber(str(daten.get("platine") or ""), 40), cres)
                self._json({"ok": True})
            elif pfad == "/api/logout" and methode == "POST":
                z.logout(sitzung)
                self._json({"ok": True}, extra=self._cookie("", 0))
            else:
                raise Fehler(404, "unbekannt")
        except KeyError:
            raise Fehler(404, "Falle unbekannt")
        except (TypeError, ValueError):
            raise Fehler(400, "Angabe ungültig")

    def _statisch(self, pfad: str) -> None:
        if pfad in ("/icon-180.png", "/icon-512.png"):
            with self.symbole_sperre:
                if pfad not in self.symbole:
                    self.symbole[pfad] = symbol_png(180 if "180" in pfad else 512)
            self._senden(200, self.symbole[pfad], "image/png", web=True)
            return
        if pfad not in STATISCH:
            raise Fehler(404, "nicht gefunden")
        datei, typ = STATISCH[pfad]
        self._senden(200, (WEB / datei).read_bytes(), typ, web=True)


class Server(http.server.ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True

    def handle_error(self, request, client_address) -> None:
        # Falle ohne Strom oder Handy aus dem WLAN: Die Verbindung reißt ab, während der Server auf die
        # nächste Anfrage wartet. Das ist normal, die Gegenseite baut sie neu auf. Alles andere zeigen.
        if not isinstance(sys.exc_info()[1], (ConnectionError, TimeoutError)):
            super().handle_error(request, client_address)


def starten(zentrale: Zentrale, port: int, adresse: str = "") -> Server:
    handler = type("AnfrageMitZentrale", (Anfrage,), {"zentrale": zentrale})
    return Server((adresse, port), handler)


# --------------------------------------------------------------------------------------------


def lan_adresse() -> str:
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))   # schickt nichts, wählt nur die Schnittstelle
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


def passwort_abfragen(speicher: Speicher, datei: Path | None, mindestens: int = 8, art: str = "passwort") -> None:
    name = "den Servicebereich" if art == "service_passwort" else "die Web-App"
    if datei:
        passwort = datei.read_text().splitlines()[0].strip() if datei.exists() else ""
    elif sys.stdin.isatty():
        print(f"Passwort für {name} festlegen (mindestens {mindestens} Zeichen, wird nicht angezeigt).")
        if mindestens > 8:
            print("Im Internet darf es jeder versuchen. Gut sind vier zufällige Wörter hintereinander.")
        passwort = getpass.getpass("Passwort: ")
        if passwort != getpass.getpass("Noch einmal: "):
            sys.exit("Die beiden Eingaben sind verschieden.")
    else:
        sys.exit(f"Noch kein Passwort für {name}. Einmal im Terminal starten oder --passwort-datei angeben.")
    if len(passwort) < mindestens:
        sys.exit(f"Das Passwort braucht mindestens {mindestens} Zeichen.")
    try:
        speicher.passwort_setzen(passwort, art)
    except ValueError as e:
        sys.exit(str(e))
    print("Passwort gespeichert (nur als Hash).")


def main() -> None:
    ap = argparse.ArgumentParser(description="ChipRead Fallenserver (Web-App und Schnittstelle der Falle)")
    ap.add_argument("--port", type=int, default=STANDARD_PORT)
    ap.add_argument("--adresse", default="", help="nur an dieser Adresse lauschen, z. B. 127.0.0.1 (Standard: alle)")
    ap.add_argument("--daten", type=Path, default=STANDARD_DATEN, help="Ordner für Passwort-Hash und Kopplungen")
    ap.add_argument("--passwort", action="store_true", help="Passwort der Web-App neu festlegen")
    ap.add_argument("--service-passwort", action="store_true",
                    help="Passwort für den Bereich „Service“ festlegen und beenden")
    ap.add_argument("--passwort-datei", type=Path, help="Passwort aus der ersten Zeile dieser Datei (ohne Abfrage)")
    ap.add_argument("--ohne-bonjour", action="store_true")
    ap.add_argument("--internet", action="store_true",
                    help="auf dem Mietserver hinter Caddy: lauscht nur an 127.0.0.1, ohne Bonjour, Kopplung nur auf Anfrage")
    ap.add_argument("--nur-passwort", action="store_true", help="Passwort festlegen und beenden")
    a = ap.parse_args()

    speicher = Speicher(a.daten)
    if a.service_passwort:
        with socket.socket() as s:   # ein laufender Server überschriebe das neue Passwort beim nächsten Speichern
            s.settimeout(1)
            if s.connect_ex(("127.0.0.1", a.port)) == 0:
                sys.exit(f"Der Fallenserver läuft noch (Port {a.port}). Beende ihn zuerst mit Strg+C.")
        passwort_abfragen(speicher, a.passwort_datei, 12 if a.internet else 8, "service_passwort")
        return
    # Auf dem Mietserver startet er auch ohne Passwort. Anmelden kann sich dann niemand.
    if a.passwort or a.nur_passwort or (not a.internet and not speicher.daten.get("passwort")):
        passwort_abfragen(speicher, a.passwort_datei, 12 if a.internet else 8)
    if a.nur_passwort:
        return
    if a.internet:
        a.adresse, a.ohne_bonjour = "127.0.0.1", True
    zentrale = Zentrale(speicher, Einstellungen(internet=a.internet))
    try:
        server = starten(zentrale, a.port, a.adresse)
    except OSError as e:
        sys.exit(f"Port {a.port} ist belegt ({e}). Anderen Port mit --port wählen.")
    bonjour = None
    if not a.ohne_bonjour:
        try:
            bonjour = subprocess.Popen(["dns-sd", "-R", "ChipRead Falle", DIENST, "local", str(a.port)],
                                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except FileNotFoundError:
            print("dns-sd fehlt (kein macOS?): Die Falle findet den Server dann nur über „server <Adresse>“.")
    print(f"ChipRead Fallenserver läuft auf Port {a.port}.")
    if a.internet:
        print("  Betrieb im Internet: nur über Caddy (HTTPS) erreichbar.")
        if not speicher.daten.get("passwort"):
            print("  Noch kein Passwort festgelegt, niemand kann sich anmelden. Auf dem Server: chipread-passwort")
    elif a.adresse in ("", "0.0.0.0"):
        print(f"  Web-App im Handy (gleiches WLAN): http://{lan_adresse()}:{a.port}")
        print(f"  oder am Mac:                     http://localhost:{a.port}")
    else:
        print(f"  Web-App: http://{a.adresse}:{a.port} (nur an dieser Adresse)")
    if speicher.daten.get("passwort") and not speicher.daten.get("service_passwort"):
        print("  Noch kein Service-Passwort, der Bereich „Service“ ist zu. "
              + ("Auf dem Server: chipread-passwort service" if a.internet else "Festlegen: --service-passwort"))
    if bonjour:
        print(f"  Die Falle findet den Server per Bonjour ({DIENST}).")
    print(f"  Daten: {a.daten}" + ("" if a.internet else "   Beenden: Strg+C"), flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nBeendet.")
    finally:
        if bonjour:
            bonjour.terminate()
        server.server_close()


if __name__ == "__main__":
    main()
