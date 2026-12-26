#!/usr/bin/env python3
"""Nachgebaute Falle für den Fallenserver (server/README.md).

Spricht dasselbe Protokoll wie die Firmware firmware/verbindungstest: koppeln, auf Befehle
warten, Testbilder schicken (PNG mit Bildnummer und Uhrzeit), quittieren, Ereignisse und
Chiplesungen melden, ein Firmware-Update laden, prüfen und „neu starten“ (nur nachgestellt).
Dazu meldet er wie die spätere Fallen-Firmware, ob die Falle scharf ist, ob die Tür offen steht und wie
voll der Akku ist, und für den Servicebereich die Messwerte der Steuerplatine (erfunden, nicht gemessen).
So lässt sich die Web-App auf iPhone und Android ohne ESP32 ausprobieren.

    python3 server/simulator.py                          # Server auf diesem Mac
    python3 server/simulator.py --server http://192.168.1.20:8090 --fang-nach 60
    python3 server/simulator.py --chip-nach 10           # Testchip 999 000000000001
    python3 server/simulator.py --fang-nach 30 --leeren-nach 60   # Fang, 60 s später ist die Falle wieder scharf
    python3 server/simulator.py --hinweis "Türschranke verdeckt"  # Falle ist nicht scharf, mit Grund
    python3 server/simulator.py --unscharf               # für die Probeauslösung im Servicebereich
    python3 server/simulator.py --fehler verstimmt --fehler magnet   # Platine mit Fehlern
    python3 server/simulator.py --steckbrett             # meldet nur, was firmware/verbindungstest meldet
    python3 server/simulator.py --version 1.0.0          # nimmt ein Paket für das Steckbrett (vortest) als Update

Nur Standardbibliothek. Das Token der Kopplung liegt in ~/.chipread/simulator-<id>.token.
"""

from __future__ import annotations

import argparse
import http.client
import math
import random
import secrets
import ssl
import sys
import threading
import time
import urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fallenserver import chip_gueltig, kv_lesen, kv_text, png_schreiben  # noqa: E402
import messwerte as mw  # noqa: E402
from firmware_paket import (KOPF_MAX, SCHLUESSEL_ORDNER, VERSION_MUSTER, PaketFehler, paket_lesen,  # noqa: E402
                            signatur_stimmt, version_tupel)

TEIL = 16384                    # wie die Firmware
TEST_CHIP = "999000000000001"   # 999 = Testcode nach ISO 11784, kein echtes Tier

# Ziffern 5 × 7, je Zeile 5 Bit
SCHRIFT = {
    "0": (14, 17, 19, 21, 25, 17, 14), "1": (4, 12, 4, 4, 4, 4, 14), "2": (14, 17, 1, 2, 4, 8, 31),
    "3": (31, 2, 4, 2, 1, 17, 14), "4": (2, 6, 10, 18, 31, 2, 2), "5": (31, 16, 30, 1, 1, 17, 14),
    "6": (6, 8, 16, 30, 17, 17, 14), "7": (31, 1, 2, 4, 8, 8, 8), "8": (14, 17, 17, 14, 17, 17, 14),
    "9": (14, 17, 17, 15, 1, 2, 12), ":": (0, 12, 12, 0, 12, 12, 0), " ": (0,) * 7,
}


def rechteck(rgb: bytearray, breite: int, x0: int, y0: int, b: int, h: int, farbe: tuple) -> None:
    zeile = bytes(farbe) * b
    for y in range(max(0, y0), min(len(rgb) // (breite * 3), y0 + h)):
        i = (y * breite + x0) * 3
        rgb[i:i + b * 3] = zeile


def text_zeichnen(rgb: bytearray, breite: int, x: int, y: int, text: str, groesse: int) -> None:
    for z in text:
        for zeile, bits in enumerate(SCHRIFT.get(z, SCHRIFT[" "])):
            for spalte in range(5):
                if bits & (16 >> spalte):
                    rechteck(rgb, breite, x + spalte * groesse, y + zeile * groesse, groesse, groesse, (255, 255, 255))
        x += 6 * groesse


def testbild(breite: int, hoehe: int, nr: int) -> bytes:
    """Verlauf, wandernder Balken, Bildnummer und Uhrzeit: zeigt, ob das Bild ruckelt oder steht."""
    rgb = bytearray()
    for y in range(hoehe):
        g = 40 + 60 * y // hoehe
        rgb += bytes((20, g, 40 + g // 2)) * breite
    balken = breite // 10
    x = (nr * balken // 2) % (breite - balken)
    rechteck(rgb, breite, x, 0, balken, hoehe, (200, 120, 30))
    g = max(2, breite // 80)
    text_zeichnen(rgb, breite, 2 * g, 2 * g, str(nr), g)
    text_zeichnen(rgb, breite, 2 * g, hoehe - 9 * g, time.strftime("%H:%M:%S"), g)
    return png_schreiben(breite, hoehe, rgb)


FEHLER = {
    "spule": "Spule nicht angeschlossen, der Leser hat keinen Takt",
    "verstimmt": "Spule mit zu viel Induktivität (600 statt 570 µH)",
    "schranke": "Lichtschranke am Eingang verschmutzt",
    "licht": "Sonne scheint in die hintere Lichtschranke",
    "akku": "schwacher Akku",
    "magnet": "Kabel zum Hubmagneten ab",
    "tuer": "Tür klemmt und fällt nicht",
    "taster": "Taster nicht angeschlossen",
    "expander": "Port-Expander antwortet nicht",
    "brownout": "startet nach Spannungseinbrüchen neu",
}


class Platine:
    """Messwerte der Steuerplatine, frei erfunden, aber in der Größe, die der Schaltplan erwarten lässt."""

    def __init__(self, fehler=()):
        self.fehler = set(fehler)
        self.start = time.time()
        self.ausloesungen = 12
        self.tief = 8400.0

    def rauschen(self, breite: float) -> float:
        return random.uniform(-breite, breite)

    def werte(self, t: float, tuer_zu: bool, taster: bool = False) -> dict:
        """t: Sekunden seit dem Beginn der Messung. Alle 20 s liegt für 10 s ein Testchip an der Antenne, und jemand
        probiert vor Ort den Schalter aus."""
        induktivitaet = 600e-6 if "verstimmt" in self.fehler else 570e-6
        c = (mw.CRES_PF + mw.TEILER_PF + mw.STREU_PF) * 1e-12
        frequenz = 0 if "spule" in self.fehler else 1 / (2 * math.pi * math.sqrt(induktivitaet * c)) + self.rauschen(12)
        chip = frequenz and t % 20 >= 10
        ruhe = (6500 if "akku" in self.fehler else 7850) + self.rauschen(6)
        last = ruhe - (460 if "akku" in self.fehler else 45) + self.rauschen(4)
        self.tief = min(self.tief, last)
        funk = t % 16 >= 8
        werte = {
            "feld": 1, "frequenz": round(frequenz), "chip": TEST_CHIP if chip else "",
            "telegramme": round(29 + self.rauschen(2), 1) if chip else 0,
            "pruef_fehler": round(0.8 + self.rauschen(0.6), 1) if chip else 0,
            "ls_tuer": round(1450 + self.rauschen(20)), "ls_tuer_licht": round(180 + self.rauschen(10)),
            "ls_eingang": round((420 if "schranke" in self.fehler else 1280) + self.rauschen(20)),
            "ls_eingang_licht": round(210 + self.rauschen(10)),
            "ls_hinten": round((310 if "licht" in self.fehler else 1390) + self.rauschen(20)),
            "ls_hinten_licht": round((2870 if "licht" in self.fehler else 150) + self.rauschen(10)),
            "ls_tuer_schwelle": 350, "ls_eingang_schwelle": 350, "ls_hinten_schwelle": 350,
            "akku": round(ruhe), "akku_last": round(last), "akku_tief": round(self.tief),
            "ausl_zahl": self.ausloesungen,
            "taster": taster and "taster" not in self.fehler, "funk_d0": funk and t % 16 < 9,
            "expander": "expander" not in self.fehler,
            "grund": "brownout" if "brownout" in self.fehler else "strom",
            "starts": 41 if "brownout" in self.fehler else 7, "brownouts": 23 if "brownout" in self.fehler else 0,
            "laufzeit": round(time.time() - self.start), "temp": round(41 + self.rauschen(1), 1), "frei_kb": 187,
        }
        if not chip:   # mit Chip im Feld sind die Flanken kein Rauschen
            werte["stoer"] = round(120 + self.rauschen(25))
        if "expander" not in self.fehler:
            werte.update(schalter_funk=funk, tuer_zu=tuer_zu)
        return werte

    def ausloesen(self) -> dict:
        """Hubmagnet an: So weit bricht die Spannung ein, und so lange fällt die Tür (-1: gar nicht)."""
        self.ausloesungen += 1
        einbruch = 4 if "magnet" in self.fehler else round(310 + self.rauschen(15))
        self.tief = min(self.tief, (6500 if "akku" in self.fehler else 7850) - einbruch)
        faellt = not self.fehler & {"magnet", "tuer"}
        return {"ausl_einbruch": einbruch, "ausl_tuer_ms": round(268 + self.rauschen(12)) if faellt else -1,
                "ausl_zahl": self.ausloesungen, "akku_tief": round(self.tief)}


class Falle:
    def __init__(self, server: str, fid: str, name: str, token_datei: Path | None, fps: float = 2.0,
                 protokoll=print, geraet: str = "vortest", version: str = "1.2.0", schluessel: Path | None = None,
                 update_scheitert: bool = False, steckbrett: bool = False, akku: int = 82, funk: bool = False,
                 hinweis: str = "", tuer_belegt: bool = False, kamera_defekt: bool = False, unscharf: bool = False,
                 fehler=()):
        ziel = urllib.parse.urlsplit(server)
        self.host = ziel.hostname or "localhost"
        self.tls = ssl.create_default_context() if ziel.scheme == "https" else None
        self.port = ziel.port or (443 if self.tls else 80)
        self.id = fid
        self.name = name
        self.token_datei = token_datei
        self.token = token_datei.read_text().strip() if token_datei and token_datei.exists() else ""
        self.anfrage = secrets.token_hex(8)    # neu bei jedem Start, wie die Firmware
        self.fps = fps
        self.log = protokoll
        self.halt = threading.Event()
        self.start = time.time()
        self.bild_nr = 0
        self.sichtung = 0
        self.geraet = geraet
        self.version = version
        self.schluessel = schluessel                # öffentlicher Schlüssel, None: Signatur nicht prüfen
        self.update_scheitert = update_scheitert    # neue Firmware kommt nicht zurecht, Rückfall zur alten
        self.neustart_s = 1.0
        self.steckbrett = steckbrett                # wie die Testfirmware: kein Zustand von Tür, Schalter und Akku
        self.akku = akku
        self.funk = funk
        self.hinweis = hinweis                      # Grund, warum die Falle nicht scharf ist
        self.tuer_belegt = tuer_belegt              # etwas steht in der Türschranke
        self.kamera_defekt = kamera_defekt          # Kamera nicht gefunden, wie bei losem Kabel
        self.tuer_zu = False
        self.unscharf = unscharf                    # niemand hat den Knopf gedrückt
        self.platine = Platine(fehler)
        self.messen_s = 1.0                         # Abstand der Messwerte
        self.probe_taster_s = 5.0                   # so lange braucht der Mensch vor Ort bis zum Taster
        self.probe_oeffnen_s = 10.0                 # und so lange, bis er die Tür wieder öffnet
        self.oeffnen_um: float | None = None
        self.verbindung: http.client.HTTPConnection | None = None

    # ---- HTTP mit Keep-Alive, bei Fehlern einmal neu verbinden

    def anfrage_senden(self, pfad: str, daten: bytes = b"", typ: str = "text/plain", auth: bool = True,
                       timeout: float = 40) -> tuple[int, dict]:
        return self.roh_senden(pfad, daten, typ, auth, timeout, kv_lesen)

    def roh_senden(self, pfad: str, daten: bytes, typ: str = "text/plain", auth: bool = True, timeout: float = 40,
                   auswerten=bytes) -> tuple:
        kopf = {"Content-Type": typ, "User-Agent": self.firmware}
        if auth:
            kopf["Authorization"] = f"Bearer {self.token}"
        for versuch in range(2):
            if not self.verbindung:
                self.verbindung = (
                    http.client.HTTPSConnection(self.host, self.port, timeout=timeout, context=self.tls) if self.tls
                    else http.client.HTTPConnection(self.host, self.port, timeout=timeout))
            try:
                self.verbindung.timeout = timeout
                if self.verbindung.sock:
                    self.verbindung.sock.settimeout(timeout)
                self.verbindung.request("POST", pfad, body=daten, headers=kopf)
                r = self.verbindung.getresponse()
                antwort = r.read()
                if r.getheader("Connection", "").lower() == "close":
                    self.verbindung.close()
                    self.verbindung = None
                return r.status, auswerten(antwort)
            except (OSError, http.client.HTTPException):
                if self.verbindung:
                    self.verbindung.close()
                self.verbindung = None
                if versuch:
                    raise
        raise OSError("keine Verbindung")

    @property
    def firmware(self) -> str:
        return f"simulator {self.version}"

    def schliessen(self) -> None:
        if self.verbindung:
            self.verbindung.close()
            self.verbindung = None

    # ---- Ablauf

    def koppeln(self) -> bool:
        gemeldet = ""
        while not self.halt.is_set():
            daten = kv_text({"id": self.id, "name": self.name, "anfrage": self.anfrage, "firmware": self.firmware})
            status, kv = self.anfrage_senden("/falle/anmelden", daten, auth=False, timeout=10)
            zustand = kv.get("zustand")
            if status == 200 and zustand == "gekoppelt" and kv.get("token"):
                self.token = kv["token"]
                if self.token_datei:
                    self.token_datei.parent.mkdir(parents=True, exist_ok=True)
                    self.token_datei.write_text(self.token)
                    self.token_datei.chmod(0o600)
                self.log("Gekoppelt.")
                return True
            if gemeldet != zustand:
                self.log("Kopplung: In der Web-App auf „Neue Falle hinzufügen“ tippen." if zustand == "geschlossen" else
                         f"Kopplung: {zustand or status}. In der Web-App „Ja, hinzufügen“ tippen (Falle {self.id}).")
                gemeldet = zustand
            self.halt.wait(2)
        return False

    def status(self) -> bytes:
        werte = {"netz": "Simulator", "rssi": -50, "laufzeit": int(time.time() - self.start),
                 "kamera": "keine" if self.kamera_defekt else "Testbild", "firmware": self.firmware, "geraet": self.geraet,
                 "version": self.version, "updates": "ja", "leser": "Simulator"}
        if not self.steckbrett:
            werte.update(scharf=self.scharf, tuer="zu" if self.tuer_zu else "offen",
                         betrieb="funk" if self.funk else "auto",
                         akku=self.akku, hinweis=self.hinweis or None, service="ja")
        return kv_text(werte)

    @property
    def scharf(self) -> str:
        return "nein" if self.tuer_zu or self.hinweis or self.unscharf else "ja"

    def oeffnen_pruefen(self) -> None:
        if self.oeffnen_um and time.time() > self.oeffnen_um:
            self.oeffnen_um, self.tuer_zu = None, False
            self.log("Tür nach der Probe wieder geöffnet (nachgestellt)")

    def laufen(self, fang_nach: float | None = None, chip_nach: float | None = None,
               chip: str = TEST_CHIP, leeren_nach: float | None = None) -> None:
        fang_um = time.time() + fang_nach if fang_nach else None
        chip_um = time.time() + chip_nach if chip_nach else None
        leeren_um = None
        while not self.halt.is_set():
            try:
                if not self.token and not self.koppeln():
                    return
                if self.tuer_zu and leeren_nach and not leeren_um:
                    leeren_um = time.time() + leeren_nach
                if leeren_um and time.time() > leeren_um:
                    leeren_um = None
                    self.tuer_zu = False
                    self.log("Falle geleert und wieder scharf (nachgestellt)")
                self.oeffnen_pruefen()
                status, kv = self.anfrage_senden("/falle/warten", self.status())
                if status == 401:
                    self.log("Server kennt die Falle nicht mehr, neu koppeln.")
                    self.token = ""
                    if self.token_datei and self.token_datei.exists():
                        self.token_datei.unlink()
                    continue
                if status != 200:
                    self.log(f"Server antwortet {status}, warte 5 s")
                    self.halt.wait(5)
                    continue
                if fang_um and time.time() > fang_um:
                    fang_um = None
                    self.ereignis("fang", "Tür zu, Katze in der Falle (simuliert)")
                if chip_um and time.time() > chip_um:
                    chip_um = None
                    self.chip(chip)
                self.ausfuehren(kv)
            except OSError as e:
                self.log(f"Keine Verbindung zum Server ({e}), neuer Versuch in 3 s")
                self.halt.wait(3)

    def ausfuehren(self, kv: dict) -> None:
        art = kv.get("befehl", "keiner")
        if art == "keiner":
            return
        nr = int(kv.get("nr", "0") or 0)
        self.log(f"Befehl {art} (Nr. {nr})")
        if art in ("live", "foto") and self.kamera_defekt:
            self.quittung(nr, "fehler", "Kamera nicht gefunden (nachgestellt)")
        elif art == "live":
            self.live(nr, int(kv.get("dauer", "60") or 60), kv.get("groesse", "qvga"))
        elif art == "foto":
            weiter = self.bild_senden("foto", kv.get("groesse", "qvga"))
            self.quittung(nr, "ok", f"Bild {self.bild_nr}")
            if weiter.get("befehl"):
                self.ausfuehren(weiter)
        elif art == "ping":
            self.quittung(nr, "ok", "")
        elif art == "ausloesen":
            self.ausloesen(nr)
        elif art == "update":
            self.update(nr, kv.get("version", ""))
        elif art == "messen" and not self.steckbrett:
            self.messen(nr, int(kv.get("dauer", "60") or 60))
        elif art == "probe" and not self.steckbrett:
            self.quittung(nr, "fehler", "es läuft keine Messung")   # sonst sähe niemand zu
        else:
            self.quittung(nr, "unbekannt", art)

    def ausloesen(self, nr: int) -> None:
        if self.steckbrett:
            self.quittung(nr, "simuliert", "kein Hubmagnet, Türschranke frei angenommen")
        elif self.tuer_zu:
            self.quittung(nr, "fehler", "die Tür ist schon zu")
        elif self.tuer_belegt:
            self.quittung(nr, "belegt", "Türschranke belegt, Tür bleibt offen")
        else:
            self.quittung(nr, "ok", "Tür zu")
            self.ereignis("fang", "Tür zu, aus der Ferne ausgelöst (simuliert)")

    # ---- Servicebereich: Messwerte der Steuerplatine

    def messwerte_senden(self, anlass: str, werte: dict) -> dict:
        status, kv = self.anfrage_senden("/falle/messwerte", kv_text(
            {"anlass": anlass, "scharf": self.scharf, **werte}))
        if status != 200:
            raise OSError(f"Messwerte abgelehnt ({status})")
        return kv

    def messen(self, nr: int, dauer: int) -> None:
        """Messwerte schicken, bis der Server „weiter=0“ antwortet. Eine Probeauslösung gibt es nur dabei."""
        t0 = time.time()
        ende = t0 + min(dauer, 600) + 5   # eigene Grenze, falls der Server nicht mehr antwortet
        erstes, probe = True, None        # probe: Nummer, Beginn, Frist
        while not self.halt.is_set() and time.time() < ende:
            self.oeffnen_pruefen()
            jetzt = time.time()
            gedrueckt = bool(probe and jetzt - probe["um"] >= self.probe_taster_s)
            werte = self.platine.werte(jetzt - t0, self.tuer_zu, gedrueckt)
            kv = self.messwerte_senden("live", werte)
            if erstes:
                self.quittung(nr, "ok", "")
                erstes = False
            weiter, befehl = kv.get("weiter") == "1", kv.get("befehl")
            if probe and not weiter:
                self.quittung(probe["nr"], "abgebrochen", "die Messung ist zu Ende")
                probe = None
            elif probe and werte["taster"]:
                self.probe_ausloesen(probe["nr"])
                probe = None
            elif probe and jetzt - probe["um"] > probe["frist"]:
                self.quittung(probe["nr"], "abgelaufen", "niemand hat den Taster gedrückt")
                probe = None
            if befehl == "probe":
                probe = self.probe_beginnen(int(kv.get("nr", "0") or 0), int(kv.get("frist", "60") or 60))
            elif befehl == "messen":      # verlängert
                ende = time.time() + min(int(kv.get("dauer", "60") or 60), 600) + 5
                self.quittung(int(kv.get("nr", "0") or 0), "ok", "")
            elif befehl:
                self.ausfuehren(kv)
            if not weiter:
                self.log("Messung beendet")
                return
            self.halt.wait(self.messen_s)

    def probe_beginnen(self, nr: int, frist: int) -> dict | None:
        """Die Falle prüft selbst, nicht nur der Server: nie auslösen, wenn sie scharf ist oder etwas in der Tür steht."""
        grund = ("die Falle ist scharf" if self.scharf == "ja" else "die Tür ist zu, erst öffnen" if self.tuer_zu else "")
        if grund:
            self.quittung(nr, "fehler", grund)
            return None
        self.log(f"Probeauslösung: warte {frist} s auf den Taster")
        return {"nr": nr, "um": time.time(), "frist": frist}

    def probe_ausloesen(self, nr: int) -> None:
        if self.tuer_belegt:
            self.quittung(nr, "belegt", "Türschranke belegt, Tür bleibt offen")
            return
        werte = self.platine.ausloesen()
        self.tuer_zu = werte["ausl_tuer_ms"] >= 0
        if self.tuer_zu:
            self.oeffnen_um = time.time() + self.probe_oeffnen_s
        self.messwerte_senden("probe", werte)
        self.quittung(nr, "ok" if self.tuer_zu else "fehler",
                      f"Tür zu nach {werte['ausl_tuer_ms']} ms" if self.tuer_zu else "die Tür fiel nicht")

    # ---- Update, gleiche Schritte und Prüfungen wie src/fernupdate.cpp

    def paket_holen(self, version: str) -> bytes:
        """Holt das Paket in Teilen. Nach einem Verbindungsfehler geht es beim selben Stück weiter."""
        daten, gesamt = b"", None
        while gesamt is None or len(daten) < gesamt:
            status, teil = self.roh_senden("/falle/firmware", kv_text(
                {"version": version, "ab": len(daten), "laenge": KOPF_MAX + 1 if gesamt is None else TEIL}))
            if status != 200:
                raise PaketFehler(kv_lesen(teil).get("fehler", f"Server antwortet {status}"))
            daten += teil
            if gesamt is None:
                kopf, leer, _ = daten.partition(b"\n\n")
                if not leer:
                    raise PaketFehler("Kopf des Pakets unlesbar")
                gesamt = len(kopf) + 2 + int(kv_lesen(kopf).get("groesse", "0"))
        return daten

    def update(self, nr: int, version: str) -> None:
        t0 = time.time()
        try:
            p = paket_lesen(self.paket_holen(version))
            if self.schluessel and not signatur_stimmt(self.schluessel, p["signiert"], p["signatur"]):
                raise PaketFehler("Signatur falsch, nicht mit deinem Schlüssel signiert")
            if p["geraet"] != self.geraet:
                raise PaketFehler("das Paket ist für ein anderes Gerät gebaut")
            if p["version"] != version or version_tupel(version) <= version_tupel(self.version):
                raise PaketFehler("das Paket ist nicht neuer als die laufende Firmware")
        except PaketFehler as e:
            self.log(f"Update abgebrochen: {e}")
            self.quittung(nr, "fehler", str(e))
            return
        self.log(f"Update {version} geladen und geprüft{'' if self.schluessel else ' (ohne Signatur)'}, starte neu")
        self.quittung(nr, "ok", f"geladen in {time.time() - t0:.1f} s".replace(".", ","))
        self.schliessen()
        self.halt.wait(self.neustart_s)
        self.start = time.time()
        self.anfrage = secrets.token_hex(8)
        if self.update_scheitert:
            self.update_melden(version, False, "kein Kontakt zum Server im Probelauf")
        else:
            self.version = version
            self.update_melden(version, True)

    def update_melden(self, version: str, ok: bool, text: str = "") -> int:
        return self.anfrage_senden("/falle/update", kv_text(
            {"version": version, "ergebnis": "ok" if ok else "zurueck", "text": text}))[0]

    def bild_senden(self, art: str, groesse: str) -> dict:
        self.bild_nr += 1
        b, h = (640, 480) if groesse == "vga" else (320, 240)
        status, kv = self.anfrage_senden(f"/falle/bild?art={art}", testbild(b, h, self.bild_nr), "image/png")
        if status != 200:
            raise OSError(f"Bild abgelehnt ({status})")
        return kv

    def live(self, nr: int, dauer: int, groesse: str) -> None:
        ende = time.time() + min(dauer, 300) + 5    # eigene Grenze, falls der Server nicht mehr antwortet
        erstes = True
        while not self.halt.is_set() and time.time() < ende:
            t0 = time.time()
            kv = self.bild_senden("live", groesse)
            if erstes:
                self.quittung(nr, "ok", f"{groesse}, {self.fps:g} Bilder/s")
                erstes = False
            if kv.get("befehl") == "live":                 # andere Größe oder verlängert
                groesse = kv.get("groesse", groesse)
                ende = time.time() + min(int(kv.get("dauer", "60") or 60), 300) + 5
                self.quittung(int(kv.get("nr", "0") or 0), "ok", f"{groesse}")
            elif kv.get("befehl"):
                self.ausfuehren(kv)
            if kv.get("weiter") != "1":
                self.log(f"Livebild beendet nach Bild {self.bild_nr}")
                return
            self.halt.wait(max(0.0, 1 / self.fps - (time.time() - t0)))

    def quittung(self, nr: int, ergebnis: str, text: str) -> None:
        self.anfrage_senden("/falle/quittung", kv_text({"nr": nr, "ergebnis": ergebnis, "text": text}))

    def ereignis(self, art: str, text: str) -> None:
        self.log(f"Ereignis {art}: {text}")
        if art == "fang":
            self.tuer_zu = True
        self.anfrage_senden("/falle/ereignis", kv_text({"art": art, "text": text}))

    def chip(self, nummer: str, lesungen: int = 1, erste_ms: int = 0, letzte_ms: int = 0,
             sichtung: int | None = None, test: bool = True) -> int:
        """Chipsichtung melden. Mit derselben sichtung ein zweites Mal: Nachtrag. Rückgabe: HTTP-Status."""
        if sichtung is None:
            self.sichtung += 1
            sichtung = self.sichtung
        self.log(f"Chip {nummer}")
        return self.anfrage_senden("/falle/chip", kv_text(
            {"nummer": nummer, "tier": 1, "test": test, "lesungen": lesungen, "erste_ms": erste_ms,
             "letzte_ms": letzte_ms, "start": self.anfrage, "sichtung": sichtung, "leser": "Simulator"}))[0]


def main() -> None:
    ap = argparse.ArgumentParser(description="Nachgebaute Falle für den ChipRead-Fallenserver")
    ap.add_argument("--server", default="http://localhost:8090")
    ap.add_argument("--id", default="falle-simulator")
    ap.add_argument("--name", default="Simulator")
    ap.add_argument("--fps", type=float, default=2.0, help="Bilder pro Sekunde im Livebild (Standard 2)")
    ap.add_argument("--fang-nach", type=float, help="nach so vielen Sekunden einen Fang melden")
    ap.add_argument("--chip-nach", type=float, help="nach so vielen Sekunden (bis 25 s später) einen Chip melden")
    ap.add_argument("--chip", default=TEST_CHIP, help=f"Chipnummer dafür, 15 Ziffern (Standard {TEST_CHIP})")
    ap.add_argument("--geraet", default="vortest", help="gibt sich als dieses Gerät aus (Standard vortest)")
    ap.add_argument("--version", default="1.2.0", help="laufende Version, ein neueres Paket ist dann ein Update")
    ap.add_argument("--schluessel", type=Path, default=SCHLUESSEL_ORDNER / "oeffentlich.pem",
                    help="prüft damit die Signatur eines Updates, falls die Datei da ist (%(default)s)")
    ap.add_argument("--update-scheitert", action="store_true", help="Rückfall zur alten Firmware nachstellen")
    ap.add_argument("--leeren-nach", type=float, help="so viele Sekunden nach einem Fang ist die Falle wieder scharf")
    ap.add_argument("--akku", type=int, default=82, help="Ladung des Akkus in Prozent (Standard 82)")
    ap.add_argument("--funk", action="store_true", help="Schalter an der Falle steht auf FUNK statt AUTO")
    ap.add_argument("--hinweis", default="", help="Falle ist nicht scharf, aus diesem Grund")
    ap.add_argument("--tuer-belegt", action="store_true", help="etwas steht in der Tür, sie fällt nicht")
    ap.add_argument("--kamera-defekt", action="store_true", help="Kamera nicht gefunden, Livebild und Foto scheitern")
    ap.add_argument("--unscharf", action="store_true", help="Falle ist nicht scharf, so geht die Probeauslösung")
    ap.add_argument("--fehler", action="append", default=[], choices=sorted(FEHLER), metavar="ART",
                    help="Fehler an der Platine nachstellen, auch mehrere: "
                         + ", ".join(f"{k} ({v})" for k, v in FEHLER.items()))
    ap.add_argument("--steckbrett", action="store_true",
                    help="nur melden, was die Testfirmware meldet (nichts über Tür, Schalter, Akku und Messwerte)")
    ap.add_argument("--token-datei", type=Path)
    a = ap.parse_args()
    if not chip_gueltig(a.chip):
        ap.error("--chip braucht 15 Ziffern")
    if not VERSION_MUSTER.fullmatch(a.version):
        ap.error("--version braucht drei Zahlen, z. B. 1.2.0")
    datei = a.token_datei or Path.home() / ".chipread" / f"simulator-{a.id}.token"
    falle = Falle(a.server, a.id, a.name, datei, a.fps,
                  protokoll=lambda t: print(time.strftime("[%H:%M:%S] ") + t, flush=True), geraet=a.geraet,
                  version=a.version, schluessel=a.schluessel if a.schluessel.exists() else None,
                  update_scheitert=a.update_scheitert, steckbrett=a.steckbrett, akku=a.akku, funk=a.funk,
                  hinweis=a.hinweis, tuer_belegt=a.tuer_belegt, kamera_defekt=a.kamera_defekt, unscharf=a.unscharf,
                  fehler=a.fehler)
    print(f"Simulator {a.id} an {a.server}. Beenden: Strg+C")
    try:
        falle.laufen(a.fang_nach, a.chip_nach, a.chip, a.leeren_nach)
    except KeyboardInterrupt:
        print("\nBeendet.")
    finally:
        falle.schliessen()


if __name__ == "__main__":
    main()
