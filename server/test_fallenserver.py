"""Tests für den Fallenserver und den Simulator (nur Standardbibliothek).

    python3 -m unittest discover -s server -v
"""

from __future__ import annotations

import contextlib
import hashlib
import http.client
import io
import json
import socket
import struct
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fallenserver as fs  # noqa: E402
import firmware_paket as fp  # noqa: E402
import simulator as sim  # noqa: E402

PASSWORT = "nur-fuer-die-tests"   # Testwert, gilt nur im temporären Ordner dieser Tests


class Basis(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.ordner = Path(self.tmp.name)
        speicher = fs.Speicher(self.ordner)
        speicher.passwort_setzen(PASSWORT)
        self.e = fs.Einstellungen(warten_falle_s=1.0, warten_web_s=1.0, fehl_pause_s=0, sperre_s=60)
        self.starten()

    def starten(self) -> None:
        self.z = fs.Zentrale(fs.Speicher(self.ordner), self.e)
        self.server = fs.starten(self.z, 0, "127.0.0.1")
        self.port = self.server.server_address[1]
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def anhalten(self) -> None:
        self.server.shutdown()
        self.server.server_close()

    def tearDown(self) -> None:
        self.anhalten()
        self.tmp.cleanup()

    # ---- Web

    def web(self, methode: str, pfad: str, daten=None, cookie: str | None = None, kennung: bool = True):
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        kopf = {}
        if cookie:
            kopf["Cookie"] = cookie
        koerper = None
        if daten is not None:
            koerper = json.dumps(daten)
            kopf["Content-Type"] = "application/json"
            if kennung:
                kopf["X-ChipRead"] = "1"
        c.request(methode, pfad, body=koerper, headers=kopf)
        r = c.getresponse()
        inhalt = r.read()
        c.close()
        return r.status, r, inhalt

    def login(self) -> str:
        status, r, _ = self.web("POST", "/api/login", {"passwort": PASSWORT})
        self.assertEqual(status, 200)
        return r.getheader("Set-Cookie").split(";")[0]

    def zustand(self, cookie: str) -> dict:
        status, _, inhalt = self.web("GET", "/api/zustand?version=-1", cookie=cookie)
        self.assertEqual(status, 200)
        return json.loads(inhalt)

    # ---- Falle

    def falle(self, fid: str = "falle-test1") -> sim.Falle:
        f = sim.Falle(f"http://127.0.0.1:{self.port}", fid, "Testfalle", None, fps=20, protokoll=lambda t: None)
        self.addCleanup(f.schliessen)
        return f

    def roh(self, pfad: str, daten: bytes, token: str = "", typ: str = "text/plain") -> tuple[int, dict]:
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        kopf = {"Content-Type": typ}
        if token:
            kopf["Authorization"] = f"Bearer {token}"
        c.request("POST", pfad, body=daten, headers=kopf)
        r = c.getresponse()
        kv = fs.kv_lesen(r.read())
        c.close()
        return r.status, kv

    def anmelden(self, f: sim.Falle) -> dict:
        status, kv = f.anfrage_senden("/falle/anmelden", fs.kv_text(
            {"id": f.id, "name": f.name, "anfrage": f.anfrage, "firmware": "test"}), auth=False)
        self.assertEqual(status, 200)
        return kv

    def gekoppelt(self, cookie: str, fid: str = "falle-test1") -> sim.Falle:
        f = self.falle(fid)
        self.assertEqual(self.anmelden(f)["zustand"], "wartet")
        status, _, _ = self.web("POST", "/api/kopplung", {"id": fid, "zulassen": True}, cookie)
        self.assertEqual(status, 200)
        kv = self.anmelden(f)
        self.assertEqual(kv["zustand"], "gekoppelt")
        f.token = kv["token"]
        return f


class TestWeb(Basis):
    def test_seiten_ohne_anmeldung(self) -> None:
        status, r, inhalt = self.web("GET", "/")
        self.assertEqual(status, 200)
        self.assertIn("default-src 'self'", r.getheader("Content-Security-Policy"))
        self.assertIn(b"app.js", inhalt)
        for datei in ("/app.js", "/basis.js", "/technik.js", "/stil.css", "/manifest.webmanifest"):
            self.assertEqual(self.web("GET", datei)[0], 200, datei)
        status, r, inhalt = self.web("GET", "/icon-180.png")
        self.assertEqual((status, inhalt[:8]), (200, b"\x89PNG\r\n\x1a\n"))
        self.assertEqual(self.web("GET", "/api/zustand")[0], 401)
        self.assertEqual(self.web("GET", "/../fallenserver.py")[0], 404)

    def test_anmelden(self) -> None:
        self.assertEqual(self.web("POST", "/api/login", {"passwort": "falsch"})[0], 401)
        cookie = self.login()
        z = self.zustand(cookie)
        self.assertEqual((z["fallen"], z["anfragen"]), ([], []))
        self.assertEqual(self.web("POST", "/api/logout", {}, cookie)[0], 200)
        self.assertEqual(self.web("GET", "/api/zustand", cookie=cookie)[0], 401)

    def test_post_ohne_kennung_abgelehnt(self) -> None:
        cookie = self.login()
        status, _, _ = self.web("POST", "/api/befehl", {"falle": "x", "befehl": "ping"}, cookie, kennung=False)
        self.assertEqual(status, 403)

    def test_sperre_nach_fehlversuchen(self) -> None:
        self.e.fehl_sperre = 3
        for _ in range(3):
            self.assertEqual(self.web("POST", "/api/login", {"passwort": "falsch"})[0], 401)
        self.assertEqual(self.web("POST", "/api/login", {"passwort": PASSWORT})[0], 429)   # auch das richtige nicht
        self.e.sperre_s = 0
        self.assertEqual(self.web("POST", "/api/login", {"passwort": PASSWORT})[0], 200)

    def test_lange_abfrage_kommt_bei_aenderung_sofort(self) -> None:
        cookie = self.login()
        v = self.zustand(cookie)["version"]
        self.e.warten_web_s = 5
        t = threading.Timer(0.3, lambda: self.anmelden(self.falle()))
        t.start()
        t0 = time.time()
        status, _, inhalt = self.web("GET", f"/api/zustand?version={v}", cookie=cookie)
        self.assertLess(time.time() - t0, 3)
        self.assertEqual(json.loads(inhalt)["anfragen"][0]["id"], "falle-test1")
        t.join()


class TestKopplung(Basis):
    def test_koppeln(self) -> None:
        cookie = self.login()
        f = self.gekoppelt(cookie)
        z = self.zustand(cookie)
        self.assertEqual([x["id"] for x in z["fallen"]], ["falle-test1"])
        self.assertEqual(z["anfragen"], [])
        self.assertEqual(f.anfrage_senden("/falle/warten", f.status())[0], 200)

    def test_fremde_anfrage_bekommt_kein_token(self) -> None:
        cookie = self.login()
        f = self.falle()
        self.anmelden(f)
        self.web("POST", "/api/kopplung", {"id": f.id, "zulassen": True}, cookie)
        fremd = self.falle()   # gleiche ID, andere Anfrage-Nummer
        self.assertEqual(self.anmelden(fremd)["zustand"], "wartet")
        self.assertNotIn("token", self.anmelden(fremd))

    def test_token_verloren_neues_token(self) -> None:
        cookie = self.login()
        f = self.gekoppelt(cookie)
        alt = f.token
        kv = self.anmelden(f)   # Antwort ging verloren, gleiche Anfrage noch einmal
        self.assertEqual(kv["zustand"], "gekoppelt")
        self.assertNotEqual(kv["token"], alt)
        self.assertEqual(self.roh("/falle/warten", b"", alt)[0], 401)
        self.assertEqual(self.roh("/falle/ereignis", b"art=test\n", kv["token"])[0], 200)

    def test_ablehnen(self) -> None:
        cookie = self.login()
        f = self.falle()
        self.anmelden(f)
        self.assertEqual(self.web("POST", "/api/kopplung", {"id": f.id, "zulassen": False}, cookie)[0], 200)
        self.assertEqual(self.anmelden(f)["zustand"], "abgelehnt")

    def test_ungueltige_anmeldung(self) -> None:
        self.assertEqual(self.roh("/falle/anmelden", b"id=../x\nanfrage=1234567890abcdef\n")[0], 400)
        self.assertEqual(self.roh("/falle/anmelden", b"id=falle-x\nanfrage=kurz\n")[0], 400)

    def test_unbekanntes_token(self) -> None:
        self.assertEqual(self.roh("/falle/warten", b"", "0" * 32)[0], 401)
        self.assertEqual(self.roh("/falle/bild", b"x" * 100, "0" * 32, "image/jpeg")[0], 401)

    def test_entkoppeln(self) -> None:
        cookie = self.login()
        f = self.gekoppelt(cookie)
        self.assertEqual(self.web("POST", "/api/entkoppeln", {"id": f.id}, cookie)[0], 200)
        self.assertEqual(self.roh("/falle/warten", b"", f.token)[0], 401)

    def test_bleibt_nach_neustart(self) -> None:
        cookie = self.login()
        f = self.gekoppelt(cookie)
        self.anhalten()
        self.starten()
        self.assertEqual(self.roh("/falle/warten", b"netz=WLAN\n", f.token)[0], 200)
        self.assertEqual(self.zustand(cookie)["fallen"][0]["id"], f.id)   # Sitzung gilt weiter


class TestBefehle(Basis):
    def test_warten_ohne_befehl(self) -> None:
        cookie = self.login()
        f = self.gekoppelt(cookie)
        t0 = time.time()
        status, kv = f.anfrage_senden("/falle/warten", f.status())
        self.assertEqual((status, kv["befehl"]), (200, "keiner"))
        self.assertGreater(time.time() - t0, 0.8)
        z = self.zustand(cookie)
        self.assertTrue(z["fallen"][0]["online"])
        self.assertEqual(z["fallen"][0]["status"]["netz"], "Simulator")

    def test_kamera_geht_nicht(self) -> None:
        """Meldet die Falle einen Fehler der Kamera, ist das Livebild sofort zu Ende statt nach dauer."""
        cookie = self.login()
        f = self.gekoppelt(cookie)
        live = {"falle": f.id, "befehl": "live", "dauer": 120}
        self.web("POST", "/api/befehl", live, cookie)
        nr = int(f.anfrage_senden("/falle/warten", f.status())[1]["nr"])
        self.assertTrue(self.zustand(cookie)["fallen"][0]["live"]["aktiv"])
        f.quittung(nr, "fehler", "Kamera nicht gefunden")
        z = self.zustand(cookie)["fallen"][0]
        self.assertFalse(z["live"]["aktiv"])
        self.assertEqual((z["befehle"][0]["nr"], z["befehle"][0]["ergebnis"]), (nr, "fehler"))
        # ein neuer Versuch, der noch wartet, bleibt bestehen
        self.web("POST", "/api/befehl", live, cookie)
        nr = int(f.anfrage_senden("/falle/warten", f.status())[1]["nr"])
        self.web("POST", "/api/befehl", live, cookie)
        f.quittung(nr, "fehler", "Kamera nicht gefunden")
        self.assertTrue(self.zustand(cookie)["fallen"][0]["live"]["aktiv"])

    def test_live_ablauf(self) -> None:
        cookie = self.login()
        f = self.gekoppelt(cookie)
        self.e.warten_falle_s = 5
        ergebnis = {}
        t = threading.Thread(target=lambda: ergebnis.update(f.anfrage_senden("/falle/warten", f.status())[1]))
        t.start()
        time.sleep(0.2)
        t0 = time.time()
        status, _, inhalt = self.web("POST", "/api/befehl", {"falle": f.id, "befehl": "live", "dauer": 60,
                                                              "groesse": "vga"}, cookie)
        self.assertEqual(status, 200)
        t.join()
        self.assertLess(time.time() - t0, 1)
        self.assertEqual((ergebnis["befehl"], ergebnis["groesse"]), ("live", "vga"))
        self.assertGreaterEqual(int(ergebnis["dauer"]), 59)
        nr = int(ergebnis["nr"])

        kv = f.bild_senden("live", "vga")
        self.assertEqual(kv["weiter"], "1")
        f.quittung(nr, "ok", "vga")
        status, r, inhalt = self.web("GET", f"/api/bild?falle={f.id}&nach=0", cookie=cookie)
        self.assertEqual((status, r.getheader("Content-Type"), r.getheader("X-Bild-Nr")), (200, "image/png", "1"))
        self.assertEqual(inhalt[:4], b"\x89PNG")

        z = self.zustand(cookie)["fallen"][0]
        self.assertTrue(z["live"]["aktiv"])
        self.assertEqual(z["befehle"][0]["zustand"], "erledigt")
        self.assertIsNotNone(z["befehle"][0]["dauer_s"])

        self.web("POST", "/api/befehl", {"falle": f.id, "befehl": "stopp"}, cookie)
        self.assertEqual(f.bild_senden("live", "vga")["weiter"], "0")
        self.assertFalse(self.zustand(cookie)["fallen"][0]["live"]["aktiv"])

    def test_live_endet_ohne_zuschauer(self) -> None:
        cookie = self.login()
        f = self.gekoppelt(cookie)
        self.e.angesehen_s = 0.2
        self.web("POST", "/api/befehl", {"falle": f.id, "befehl": "live"}, cookie)
        self.assertEqual(f.anfrage_senden("/falle/warten", f.status())[1]["befehl"], "live")
        self.assertEqual(f.bild_senden("live", "qvga")["weiter"], "1")
        time.sleep(0.3)
        self.assertEqual(f.bild_senden("live", "qvga")["weiter"], "0")
        texte = [e["text"] for e in self.zustand(cookie)["ereignisse"]]
        self.assertIn("Livebild beendet: niemand schaut zu", texte)

    def test_befehl_waehrend_live_kommt_mit_dem_bild(self) -> None:
        cookie = self.login()
        f = self.gekoppelt(cookie)
        self.web("POST", "/api/befehl", {"falle": f.id, "befehl": "live"}, cookie)
        f.anfrage_senden("/falle/warten", f.status())
        f.bild_senden("live", "qvga")
        self.web("POST", "/api/befehl", {"falle": f.id, "befehl": "ping"}, cookie)
        kv = f.bild_senden("live", "qvga")
        self.assertEqual((kv["weiter"], kv["befehl"]), ("1", "ping"))
        # gleiche Größe: verlängern ohne neuen Befehl
        status, _, inhalt = self.web("POST", "/api/befehl", {"falle": f.id, "befehl": "live"}, cookie)
        self.assertIsNone(json.loads(inhalt)["nr"])
        # andere Größe: neuer Befehl mit dem nächsten Bild
        self.web("POST", "/api/befehl", {"falle": f.id, "befehl": "live", "groesse": "vga"}, cookie)
        kv = f.bild_senden("live", "qvga")
        self.assertEqual((kv["befehl"], kv["groesse"]), ("live", "vga"))

    def test_neue_anfrage_beendet_alte_abfrage(self) -> None:
        cookie = self.login()
        f = self.gekoppelt(cookie)
        self.e.warten_falle_s = 5
        # Falle gibt die lange Abfrage auf (eigene Verbindung, wird nie gelesen) und meldet ein Ereignis
        alt = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        self.addCleanup(alt.close)
        alt.request("POST", "/falle/warten", body=b"", headers={"Authorization": f"Bearer {f.token}"})
        time.sleep(0.2)
        f.ereignis("test", "neue Anfrage")
        time.sleep(0.1)
        nr = json.loads(self.web("POST", "/api/befehl", {"falle": f.id, "befehl": "foto", "groesse": "vga"},
                                 cookie)[2])["nr"]
        kv = f.anfrage_senden("/falle/warten", f.status())[1]   # der Befehl kommt hier an, nicht bei der alten
        self.assertEqual((kv["befehl"], kv["nr"], kv["groesse"]), ("foto", str(nr), "vga"))
        self.assertEqual(fs.kv_lesen(alt.getresponse().read())["befehl"], "keiner")

    def test_doppelter_befehl_nur_einmal(self) -> None:
        cookie = self.login()
        f = self.gekoppelt(cookie)
        a = json.loads(self.web("POST", "/api/befehl", {"falle": f.id, "befehl": "foto"}, cookie)[2])["nr"]
        b = json.loads(self.web("POST", "/api/befehl", {"falle": f.id, "befehl": "foto"}, cookie)[2])["nr"]
        self.assertEqual(a, b)

    def test_ereignis_und_quittung(self) -> None:
        cookie = self.login()
        f = self.gekoppelt(cookie)
        f.ereignis("fang", "Tür zu")
        nr = json.loads(self.web("POST", "/api/befehl", {"falle": f.id, "befehl": "ausloesen"}, cookie)[2])["nr"]
        self.assertEqual(f.anfrage_senden("/falle/warten", f.status())[1]["befehl"], "ausloesen")
        f.quittung(nr, "simuliert", "kein Hubmagnet")
        e = self.zustand(cookie)["ereignisse"]
        self.assertEqual((e[1]["art"], e[1]["text"]), ("fang", "Tür zu"))
        self.assertTrue(e[0]["text"].startswith("Auslösen nach "))
        self.assertRegex(e[0]["text"], r"nach \d+ ms|nach \d+,\d\d s")
        self.assertIn("(simuliert): kein Hubmagnet", e[0]["text"])

    def test_befehl_unbekannt(self) -> None:
        cookie = self.login()
        f = self.gekoppelt(cookie)
        self.assertEqual(self.web("POST", "/api/befehl", {"falle": f.id, "befehl": "rm"}, cookie)[0], 400)
        self.assertEqual(self.web("POST", "/api/befehl", {"falle": "gibtsnicht", "befehl": "ping"}, cookie)[0], 404)

    def test_bild_zu_gross_oder_falscher_typ(self) -> None:
        cookie = self.login()
        f = self.gekoppelt(cookie)
        # nur der Kopf: der Server antwortet, ohne den Körper zu lesen, und schließt die Verbindung
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        c.putrequest("POST", "/falle/bild?art=live")
        c.putheader("Authorization", f"Bearer {f.token}")
        c.putheader("Content-Type", "image/jpeg")
        c.putheader("Content-Length", str(fs.BILD_MAX + 1))
        c.endheaders()
        r = c.getresponse()
        self.assertEqual((r.status, r.getheader("Connection")), (413, "close"))
        c.close()
        self.assertEqual(self.roh("/falle/bild", b"<html>", f.token, "text/html")[0], 415)


class TestChip(Basis):
    A, B = "999000000000001", "999000000000002"   # Testcode 999, keine echten Tiere

    def chips(self, cookie: str) -> list[dict]:
        return self.zustand(cookie)["fallen"][0]["chips"]

    def test_lesung_und_nachtrag(self) -> None:
        cookie = self.login()
        f = self.gekoppelt(cookie)
        self.assertEqual(self.chips(cookie), [])
        self.assertEqual(f.chip(self.A, sichtung=1), 200)
        self.assertEqual(f.chip(self.A, sichtung=1), 200)          # Antwort verloren, noch einmal geschickt
        self.assertEqual(f.chip(self.A, lesungen=40, erste_ms=10000, sichtung=1), 200)   # Nachtrag
        c = self.chips(cookie)
        self.assertEqual([(x["nummer"], x["lesungen"], x["tier"], x["test"]) for x in c], [(self.A, 40, True, True)])
        self.assertLess(c[0]["alter_s"], 2)
        texte = [e["text"] for e in self.zustand(cookie)["ereignisse"] if e["art"] == "chip"]
        self.assertEqual(texte, ["Chip gelesen: 999\u00a0000000000001 (Test)"])

    def test_neueste_zuerst_und_spaet_gemeldet(self) -> None:
        cookie = self.login()
        f = self.gekoppelt(cookie)
        f.chip(self.A, test=False)
        f.chip(self.B, erste_ms=300_000, letzte_ms=290_000, test=False)   # war ohne Verbindung liegen geblieben
        c = self.chips(cookie)
        self.assertEqual([x["nummer"] for x in c], [self.A, self.B])
        self.assertAlmostEqual(c[1]["alter_s"], 290, delta=2)
        self.assertAlmostEqual(time.time() - c[1]["erste"], 300, delta=2)
        self.assertAlmostEqual(time.time() - c[1]["zeit"], 290, delta=2)   # „Zuletzt erkannt“: die letzte Lesung
        self.assertEqual(self.zustand(cookie)["ereignisse"][0]["text"],
                         "Chip gelesen: 999\u00a0000000000002 (vor 5 min, erst jetzt gemeldet)")

    def test_neuer_start_ist_eine_neue_sichtung(self) -> None:
        cookie = self.login()
        f = self.gekoppelt(cookie)
        f.chip(self.A, sichtung=1)
        f.anfrage = "0123456789abcdef"   # Falle neu gestartet, zählt wieder ab 1
        f.chip(self.A, sichtung=1)
        self.assertEqual(len(self.chips(cookie)), 2)

    def test_name(self) -> None:
        cookie = self.login()
        f = self.gekoppelt(cookie)
        f.chip(self.A)
        self.assertEqual(self.chips(cookie)[0]["name"], "")
        self.assertEqual(self.web("POST", "/api/katze", {"nummer": self.A, "name": " Minka\n"}, cookie)[0], 200)
        self.assertEqual(self.chips(cookie)[0]["name"], "Minka")
        f.chip(self.A)
        self.assertIn("Chip gelesen: Minka, 999\u00a0000000000001", self.zustand(cookie)["ereignisse"][0]["text"])
        self.anhalten()
        self.starten()   # Sichtungen und Namen überstehen einen Neustart
        self.assertEqual([x["name"] for x in self.chips(cookie)], ["Minka", "Minka"])
        self.web("POST", "/api/katze", {"nummer": self.A, "name": ""}, cookie)
        self.assertEqual(self.chips(cookie)[0]["name"], "")

    def test_ungueltig(self) -> None:
        cookie = self.login()
        f = self.gekoppelt(cookie)
        for nummer in ("", "99900000000001", "9990000000000012", "99900000000000x", "999274877906944",
                       "९९९000000000001"):
            self.assertEqual(f.chip(nummer), 400, nummer)
            self.assertEqual(self.web("POST", "/api/katze", {"nummer": nummer, "name": "x"}, cookie)[0], 400)
        kopf = f"nummer={self.A}\nstart=ab\n".encode()
        self.assertEqual(self.roh("/falle/chip", kopf + b"lesungen=viele\n", f.token)[0], 400)
        self.assertEqual(self.roh("/falle/chip", kopf, "0" * 32)[0], 401)
        self.assertEqual(self.web("POST", "/api/katze", {"nummer": self.A, "name": "x"})[0], 401)
        self.assertEqual(self.chips(cookie), [])

    def test_hoechstzahl(self) -> None:
        cookie = self.login()
        f = self.gekoppelt(cookie)
        alt, fs.CHIPS_MAX = fs.CHIPS_MAX, 12
        self.addCleanup(setattr, fs, "CHIPS_MAX", alt)
        for i in range(15):
            f.chip(f"999{i:012d}")
        self.assertEqual(len(self.z.speicher.daten["chips"]), 12)
        c = self.chips(cookie)
        self.assertEqual((len(c), c[0]["nummer"]), (fs.CHIPS_JE_FALLE, "999000000000014"))

    def test_chip_beendet_alte_abfrage(self) -> None:
        cookie = self.login()
        f = self.gekoppelt(cookie)
        self.e.warten_falle_s = 5
        alt = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        self.addCleanup(alt.close)
        alt.request("POST", "/falle/warten", body=b"", headers={"Authorization": f"Bearer {f.token}"})
        time.sleep(0.2)
        t0 = time.time()
        f.chip(self.A)
        alt.getresponse().read()
        self.assertLess(time.time() - t0, 2)

    def test_alte_datei_ohne_chips(self) -> None:
        with tempfile.TemporaryDirectory() as ordner:
            (Path(ordner) / "fallenserver.json").write_text('{"passwort": null, "sitzungen": {}, "fallen": {}}')
            s = fs.Speicher(Path(ordner))
            self.assertEqual((s.daten["katzen"], s.daten["chips"]), ({}, []))

    def test_unbekannter_pfad_schliesst_die_verbindung(self) -> None:
        cookie = self.login()
        f = self.gekoppelt(cookie)
        self.assertEqual(f.anfrage_senden("/falle/gibtsnicht", b"nummer=1\n")[0], 404)
        self.assertIsNone(f.verbindung)   # sonst läse der Server den Körper als nächste Anfrage


class TestLage(Basis):
    """Zustand der Falle in einem Wort, Fänge, Katzen und Verlauf: das, was die einfachen Ansichten zeigen."""
    A = "999000000000001"

    def lage(self, cookie: str) -> str:
        return self.zustand(cookie)["fallen"][0]["lage"]

    def melden(self, f: sim.Falle, **werte) -> None:
        """Die Falle meldet ihren Zustand und fragt nach Befehlen."""
        self.assertEqual(f.anfrage_senden("/falle/warten", fs.kv_text({"netz": "WLAN", **werte}))[0], 200)

    def buch(self, cookie: str) -> dict:
        status, _, inhalt = self.web("GET", "/api/buch", cookie=cookie)
        self.assertEqual(status, 200)
        return json.loads(inhalt)

    def test_lage(self) -> None:
        self.e.warten_falle_s = 0
        cookie = self.login()
        f = self.gekoppelt(cookie)
        self.assertEqual(self.lage(cookie), "getrennt")          # gekoppelt, aber noch nie gemeldet
        self.melden(f)
        self.assertEqual(self.lage(cookie), "unbekannt")         # Testfirmware sagt nichts über die Tür
        for scharf, lage in (("ja", "bereit"), ("gleich", "startet"), ("nein", "aus")):
            self.melden(f, scharf=scharf)
            self.assertEqual(self.lage(cookie), lage)
        self.melden(f, scharf="nein", hinweis="x" * 100)
        self.assertEqual(self.zustand(cookie)["fallen"][0]["status"]["hinweis"], "x" * 100)
        self.e.online_s = 0
        self.assertEqual(self.lage(cookie), "getrennt")

    def test_update_verdeckt_getrennt_nur_kurz(self) -> None:
        self.e.warten_falle_s = 0
        cookie = self.login()
        f = self.gekoppelt(cookie)
        self.melden(f, scharf="ja")
        falle = self.z.fallen[f.id]
        falle.update = {"version": "1.0.0", "zustand": "neustart", "zeit": time.time(), "text": "", "empfangen": 0,
                        "paket": None, "befehl": None, "versuche": 0}
        self.e.online_s = 0
        self.assertEqual(self.lage(cookie), "update")
        falle.update["zeit"] -= fs.NEUSTART_S
        self.assertEqual(self.lage(cookie), "getrennt")
        falle.update.update(zustand="freigegeben", zeit=time.time())   # noch gar nicht geholt
        self.assertEqual(self.lage(cookie), "getrennt")

    def test_fang_bleibt_bis_zur_bestaetigung(self) -> None:
        self.e.warten_falle_s = 0
        cookie = self.login()
        f = self.gekoppelt(cookie)
        f.anfrage_senden("/falle/ereignis", fs.kv_text({"art": "fang", "text": "Tür zu", "alter_ms": 600_000}))
        self.assertIn("Tür zu (vor 10 min, erst jetzt gemeldet)", [e["text"] for e in self.zustand(cookie)["ereignisse"]])
        f.ereignis("fang", "Tür zu")                             # noch einmal gemeldet: derselbe Fang
        self.assertEqual(len(self.z.speicher.daten["faenge"]), 1)
        self.anhalten()
        self.starten()
        f.schliessen()
        z = self.zustand(cookie)["fallen"][0]                    # auch nach einem Neustart und ohne Verbindung
        self.assertEqual((z["lage"], z["online"], z["fang"]["text"]), ("fang", False, "Tür zu"))
        self.assertAlmostEqual(time.time() - z["fang"]["zeit"], 600, delta=3)
        self.assertEqual(self.web("POST", "/api/fang-ende", {"falle": "gibtsnicht"}, cookie)[0], 404)
        self.assertEqual(self.web("POST", "/api/fang-ende", {"falle": f.id})[0], 401)
        self.assertEqual(self.lage(cookie), "fang")
        for _ in range(2):                                       # zwei Leute tippen gleichzeitig
            self.assertEqual(self.web("POST", "/api/fang-ende", {"falle": f.id}, cookie)[0], 200)
        self.assertEqual(self.lage(cookie), "getrennt")
        self.assertIsNotNone(self.buch(cookie)["verlauf"][0]["ende"])

    def test_fang_waehrend_des_livebilds(self) -> None:
        """Im Livebild meldet die Falle keinen Zustand. Ist die Warnung weg, darf nicht das alte „bereit“ stehen."""
        self.e.warten_falle_s = 0
        cookie = self.login()
        f = self.gekoppelt(cookie)
        self.melden(f, scharf="ja", tuer="offen")
        f.ereignis("fang", "Tür zu")
        self.web("POST", "/api/fang-ende", {"falle": f.id}, cookie)
        self.assertEqual(self.lage(cookie), "aus")
        self.assertEqual(self.zustand(cookie)["fallen"][0]["status"]["tuer"], "zu")

    def test_fang_endet_wenn_die_falle_wieder_scharf_ist(self) -> None:
        self.e.warten_falle_s = 0
        cookie = self.login()
        f = self.gekoppelt(cookie)
        self.melden(f, scharf="ja")
        f.ereignis("fang", "Tür zu")
        self.melden(f, scharf="nein", tuer="zu")
        self.assertEqual(self.lage(cookie), "fang")
        self.melden(f, scharf="ja", tuer="offen")
        self.assertEqual(self.lage(cookie), "bereit")

    def test_chips_zum_fang(self) -> None:
        cookie = self.login()
        f = self.gekoppelt(cookie)
        f.chip("999000000000003", erste_ms=300_000, letzte_ms=290_000)   # lange vorher, gehört nicht dazu
        f.chip(self.A, erste_ms=20_000, letzte_ms=10_000)
        f.ereignis("fang", "Tür zu")
        f.chip("999000000000002")
        f.chip(self.A)
        self.web("POST", "/api/katze", {"nummer": self.A, "name": "Minka"}, cookie)
        self.assertEqual([(c["nummer"], c["name"]) for c in self.zustand(cookie)["fallen"][0]["fang"]["chips"]],
                         [(self.A, "Minka"), ("999000000000002", "")])

    def test_buch(self) -> None:
        cookie = self.login()
        self.assertEqual(self.web("GET", "/api/buch")[0], 401)
        f = self.gekoppelt(cookie)
        stand = self.zustand(cookie)["buch"]
        f.chip(self.A, erste_ms=60_000, letzte_ms=60_000, sichtung=7)
        f.chip(self.A, lesungen=5, erste_ms=60_000, letzte_ms=5_000, sichtung=7)   # Nachtrag
        f.chip(self.A)
        self.web("POST", "/api/katze", {"nummer": "999000000000009", "name": "Carlo"}, cookie)   # nie gesehen
        f.ereignis("fang", "Tür zu")
        b = self.buch(cookie)
        self.assertGreater(b["buch"], stand)
        self.assertEqual(b["buch"], self.zustand(cookie)["buch"])
        self.assertEqual([(k["nummer"], k["name"], k["ort"]) for k in b["katzen"]],
                         [(self.A, "", "Testfalle"), ("999000000000009", "Carlo", "")])
        self.assertEqual([v["art"] for v in b["verlauf"]], ["fang", "chip", "chip"])
        self.assertAlmostEqual(b["verlauf"][2]["bis"] - b["verlauf"][2]["zeit"], 55, delta=2)
        f.anfrage_senden("/falle/bild?art=foto", b"bild", "image/jpeg")
        self.assertEqual(self.zustand(cookie)["buch"], b["buch"])   # Bilder ändern Katzen und Verlauf nicht
        self.web("POST", "/api/entkoppeln", {"id": f.id}, cookie)
        b = self.buch(cookie)
        self.assertEqual(b["verlauf"][0]["ort"], "entfernte Falle")
        self.assertIsNotNone(b["verlauf"][0]["ende"])

    def test_umbenennen(self) -> None:
        cookie = self.login()
        f = self.gekoppelt(cookie)
        self.assertEqual(self.web("POST", "/api/falle-name", {"id": f.id, "name": " \n"}, cookie)[0], 400)
        self.assertEqual(self.web("POST", "/api/falle-name", {"id": "gibtsnicht", "name": "x"}, cookie)[0], 404)
        self.assertEqual(self.web("POST", "/api/falle-name", {"id": f.id, "name": " Falle Gartenweg "}, cookie)[0], 200)
        f.schliessen()
        self.gekoppelt(cookie)                                   # neu gekoppelt, meldet sich als „Testfalle“
        self.anhalten()
        self.starten()
        self.assertEqual(self.zustand(cookie)["fallen"][0]["name"], "Falle Gartenweg")

    def test_ausloesen_verfaellt(self) -> None:
        """War die Falle weg, darf die Tür nicht Minuten später fallen, wenn niemand mehr hinsieht."""
        self.e.warten_falle_s = 0
        cookie = self.login()
        f = self.gekoppelt(cookie)
        self.melden(f)
        nr = json.loads(self.web("POST", "/api/befehl", {"falle": f.id, "befehl": "ausloesen"}, cookie)[2])["nr"]
        befehl = self.z.fallen[f.id].befehle[0]
        befehl["erstellt"] -= self.e.quittung_s + 1
        self.assertEqual(f.anfrage_senden("/falle/warten")[1]["befehl"], "keiner")
        b = self.zustand(cookie)["fallen"][0]["befehle"][0]
        self.assertEqual((b["nr"], b["zustand"], b["ergebnis"]), (nr, "erledigt", "verfallen"))
        # noch einmal bestätigt, bevor die Falle wieder da ist: Die Frist beginnt neu
        self.web("POST", "/api/befehl", {"falle": f.id, "befehl": "ausloesen"}, cookie)
        self.z.fallen[f.id].befehle[0]["erstellt"] -= self.e.quittung_s + 1
        self.web("POST", "/api/befehl", {"falle": f.id, "befehl": "ausloesen"}, cookie)
        self.assertEqual(f.anfrage_senden("/falle/warten")[1]["befehl"], "ausloesen")


class TestSimulator(Basis):
    def test_tuer_schliessen(self) -> None:
        self.e.warten_falle_s = 0
        cookie = self.login()
        f = self.gekoppelt(cookie)
        for belegt, ergebnis, lage in ((True, "belegt", "bereit"), (False, "ok", "fang"), (False, "fehler", "fang")):
            f.tuer_belegt = belegt
            f.anfrage_senden("/falle/warten", f.status())
            self.web("POST", "/api/befehl", {"falle": f.id, "befehl": "ausloesen"}, cookie)
            f.ausfuehren(f.anfrage_senden("/falle/warten", f.status())[1])
            z = self.zustand(cookie)["fallen"][0]
            self.assertEqual((z["befehle"][0]["ergebnis"], z["lage"]), (ergebnis, lage))

    def test_ende_zu_ende(self) -> None:
        cookie = self.login()
        f = self.falle("falle-sim")
        t = threading.Thread(target=f.laufen, daemon=True)
        t.start()
        ende = time.time() + 5
        while not self.zustand(cookie)["anfragen"] and time.time() < ende:
            time.sleep(0.05)
        self.web("POST", "/api/kopplung", {"id": "falle-sim", "zulassen": True}, cookie)
        while not self.zustand(cookie)["fallen"] and time.time() < ende:
            time.sleep(0.05)
        self.web("POST", "/api/befehl", {"falle": "falle-sim", "befehl": "live"}, cookie)
        nr = 0
        while nr < 3 and time.time() < ende + 5:
            status, r, _ = self.web("GET", f"/api/bild?falle=falle-sim&nach={nr}", cookie=cookie)
            if status == 200:
                nr = int(r.getheader("X-Bild-Nr"))
        self.assertGreaterEqual(nr, 3)
        self.web("POST", "/api/befehl", {"falle": "falle-sim", "befehl": "stopp"}, cookie)
        f.halt.set()
        t.join(5)
        texte = [e["text"] for e in self.zustand(cookie)["ereignisse"]]
        self.assertTrue(any(x.startswith("Livebild gestartet nach") for x in texte), texte)


class TestInternet(Basis):
    """Betrieb auf dem Mietserver: hinter Caddy (127.0.0.1), das die Adresse der Gegenseite in den Kopf schreibt."""

    def setUp(self) -> None:
        super().setUp()
        self.e.internet = True

    def anfrage(self, pfad: str, daten: dict, von: str, cookie: str = "") -> http.client.HTTPResponse:
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        self.addCleanup(c.close)
        kopf = {"X-Forwarded-For": von, "X-ChipRead": "1", "Cookie": cookie}
        c.request("POST", pfad, body=json.dumps(daten), headers=kopf)
        r = c.getresponse()
        r.read()
        return r

    def test_cookie_und_koepfe(self) -> None:
        _, r, _ = self.web("POST", "/api/login", {"passwort": PASSWORT})
        cookie = r.getheader("Set-Cookie")
        self.assertTrue(cookie.startswith("__Host-chipread="))
        for teil in ("; Secure", "; HttpOnly", "; SameSite=Strict", "; Path=/"):
            self.assertIn(teil, cookie)
        self.assertNotIn("Domain", cookie)
        self.assertIn("max-age=", r.getheader("Strict-Transport-Security"))
        self.assertIn("noindex", self.web("GET", "/")[1].getheader("X-Robots-Tag"))
        cookie = cookie.split(";")[0]
        self.assertEqual(self.zustand(cookie)["fallen"], [])
        self.assertEqual(self.web("GET", "/api/zustand", cookie=cookie.removeprefix("__Host-"))[0], 401)
        _, r, _ = self.web("POST", "/api/logout", {}, cookie)
        self.assertIn("__Host-chipread=; Secure; ", r.getheader("Set-Cookie"))

    def test_ohne_internet_bleibt_alles_wie_im_wlan(self) -> None:
        self.e.internet = False
        _, r, _ = self.web("POST", "/api/login", {"passwort": PASSWORT})
        self.assertTrue(r.getheader("Set-Cookie").startswith("chipread="))
        self.assertNotIn("Secure", r.getheader("Set-Cookie"))   # über http nähme der Browser es sonst nicht an
        self.assertIsNone(r.getheader("Strict-Transport-Security"))

    def test_sperre_gilt_je_adresse(self) -> None:
        self.e.fehl_sperre = 2
        falsch, richtig = {"passwort": "falsch"}, {"passwort": PASSWORT}
        for _ in range(2):
            self.assertEqual(self.anfrage("/api/login", falsch, "203.0.113.5").status, 401)
        self.assertEqual(self.anfrage("/api/login", richtig, "203.0.113.5").status, 429)
        # Was der Absender selbst in den Kopf schreibt, steht vor dem Eintrag von Caddy und zählt nicht
        self.assertEqual(self.anfrage("/api/login", richtig, "198.51.100.1, 203.0.113.5").status, 429)
        self.assertEqual(self.anfrage("/api/login", richtig, "203.0.113.6").status, 200)
        for adresse in ("2001:db8:1:2::1", "2001:db8:1:2:ffff::9"):   # ein Anschluss, viele Adressen
            self.assertEqual(self.anfrage("/api/login", falsch, adresse).status, 401)
        self.assertEqual(self.anfrage("/api/login", richtig, "2001:db8:1:2::77").status, 429)
        self.assertEqual(self.anfrage("/api/login", richtig, "2001:db8:1:3::77").status, 200)
        self.assertEqual(self.anfrage("/api/login", richtig, "Unsinn").status, 200)

    def test_kopf_zaehlt_im_wlan_nicht(self) -> None:
        self.e.internet, self.e.fehl_sperre = False, 1
        self.assertEqual(self.anfrage("/api/login", {"passwort": "falsch"}, "203.0.113.5").status, 401)
        self.assertEqual(self.anfrage("/api/login", {"passwort": PASSWORT}, "203.0.113.6").status, 429)

    def test_neue_falle_nur_auf_anfrage(self) -> None:
        cookie = self.login()
        f = self.falle()
        self.assertEqual(self.anmelden(f), {"zustand": "geschlossen"})
        z = self.zustand(cookie)
        self.assertEqual((z["anfragen"], z["kopplung"]), ([], {"noetig": True, "rest_s": 0}))
        self.assertEqual(self.web("POST", "/api/kopplung-oeffnen", {})[0], 401)
        self.assertEqual(self.web("POST", "/api/kopplung-oeffnen", {}, cookie)[0], 200)
        self.assertGreater(self.zustand(cookie)["kopplung"]["rest_s"], 500)
        f = self.gekoppelt(cookie)
        self.assertEqual(f.anfrage_senden("/falle/warten", f.status())[0], 200)
        # Danach ist wieder zu, auch für jemanden, der die Kennung der Falle kennt
        self.assertEqual(self.anmelden(self.falle())["zustand"], "geschlossen")
        self.assertEqual(self.anmelden(self.falle("falle-fremd"))["zustand"], "geschlossen")

    def test_ohne_passwort_kommt_niemand_hinein(self) -> None:
        self.z.speicher.daten["passwort"] = None
        status, _, inhalt = self.web("POST", "/api/login", {"passwort": ""})
        self.assertEqual(status, 503)
        self.assertIn("noch kein Passwort", json.loads(inhalt)["fehler"])


class TestVerbindungsabbruch(Basis):
    def ausgabe(self, fehler: Exception) -> str:
        puffer = io.StringIO()
        with contextlib.redirect_stderr(puffer):
            try:
                raise fehler
            except Exception:
                self.server.handle_error(None, ("127.0.0.1", 1))
        return puffer.getvalue()

    def test_abbruch_wird_nicht_als_fehler_gezeigt(self) -> None:
        self.assertEqual(self.ausgabe(ConnectionResetError(54, "Connection reset by peer")), "")
        self.assertEqual(self.ausgabe(BrokenPipeError()), "")

    def test_andere_fehler_bleiben_sichtbar(self) -> None:
        self.assertIn("ValueError", self.ausgabe(ValueError("kaputt")))

    def test_harter_abbruch_zwischen_zwei_anfragen(self) -> None:
        puffer = io.StringIO()
        with contextlib.redirect_stderr(puffer):
            s = socket.create_connection(self.server.server_address[:2], timeout=5)
            s.sendall(b"GET / HTTP/1.1\r\nHost: x\r\n\r\n")
            self.assertTrue(s.recv(100))
            s.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, struct.pack("ii", 1, 0))
            s.close()                      # schickt RST statt FIN, wie nach einem Stromausfall
            time.sleep(0.5)
        self.assertEqual(puffer.getvalue(), "")


class TestPaket(unittest.TestCase):
    """firmware_paket.py: Aufbau, Signatur und die Prüfungen vor dem Signieren."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.tmp = tempfile.TemporaryDirectory()
        cls.ordner = Path(cls.tmp.name) / "schluessel"   # Wegwerfschlüssel, nie der echte
        cls.pem = fp.schluessel_anlegen(cls.ordner, "")

    @classmethod
    def tearDownClass(cls) -> None:
        cls.tmp.cleanup()

    def bild(self, geraet: str = "vortest", version: str = "1.2.1", pem: str | None = None, chip: int = 9) -> bytes:
        """Sieht aus wie eine firmware.bin: Kopf des ESP32-S3, Kennung, Schlüssel, angehängte Prüfsumme."""
        kopf = bytearray(24)
        kopf[0], kopf[12], kopf[23] = 0xE9, chip, 1
        kennung = f"CHIPREAD-FW|programm=verbindungstest|geraet={geraet}|version={version}|".encode()
        inhalt = bytes(kopf) + b"\0" + kennung + b"\0" + (self.pem if pem is None else pem).encode() + bytes(500)
        return inhalt + hashlib.sha256(inhalt).digest()

    def test_packen_und_lesen(self) -> None:
        datei = Path(self.tmp.name) / "firmware.bin"
        datei.write_bytes(self.bild())
        ziel = fp.packen(datei, self.ordner, Path(self.tmp.name) / "aus")
        self.assertEqual(ziel.name, "verbindungstest-vortest-1.2.1.chipfw")
        paket = ziel.read_bytes()
        p = fp.paket_lesen(paket)
        self.assertEqual((p["geraet"], p["version"], paket[p["ab"]:]), ("vortest", "1.2.1", self.bild()))
        oeffentlich = self.ordner / "oeffentlich.pem"
        self.assertTrue(fp.signatur_stimmt(oeffentlich, p["signiert"], p["signatur"]))
        self.assertFalse(fp.signatur_stimmt(oeffentlich, p["signiert"].replace(b"vortest", b"platine"), p["signatur"]))

    def test_privater_schluessel(self) -> None:
        datei = self.ordner / "privat.pem"
        self.assertEqual(datei.stat().st_mode & 0o777, 0o600)
        self.assertEqual(self.ordner.stat().st_mode & 0o777, 0o700)
        with self.assertRaises(fp.PaketFehler):   # nie überschreiben
            fp.schluessel_anlegen(self.ordner, "")
        self.assertNotIn("PRIVATE", fp.c_kopf(self.pem))
        mit = Path(self.tmp.name) / "mit"
        fp.schluessel_anlegen(mit, "nur-fuer-tests")
        self.assertTrue(fp.verschluesselt(mit))
        self.assertFalse(fp.verschluesselt(self.ordner))
        with self.assertRaises(fp.PaketFehler):
            fp.signieren(mit, b"x", "falsch")

    def test_vor_dem_signieren(self) -> None:
        self.assertEqual(fp.firmware_pruefen(self.bild(), self.pem), ("verbindungstest", "vortest", "1.2.1"))
        self.assertEqual(fp.firmware_pruefen(self.bild("ideaspark", chip=0), self.pem)[1], "ideaspark")   # ESP32 ohne S3
        for schlecht in (b"", b"\xe9" * 10, self.bild(chip=0), self.bild("ideaspark"), self.bild(version="1.2"), self.bild()[:-40] + bytes(40),
                         self.bild(pem=""), self.bild().replace(b"CHIPREAD-FW", b"CHIPREAD-XX")):
            with self.assertRaises(fp.PaketFehler):
                fp.firmware_pruefen(schlecht, self.pem)

    def test_kaputte_pakete(self) -> None:
        firmware = b"\xe9" + bytes(5000)
        gut = fp.paket_bauen(fp.kopf_text("p", "vortest", "1.0.0", firmware, "heute"), b"x" * 70, firmware)
        fp.paket_lesen(gut)
        for schlecht in (b"", b"<html>", gut[:-1], gut + b"x", gut[:100], gut.replace(b"geraet=vortest", b"geraet=../../x"),
                         gut.replace(b"version=1.0.0", b"version=1.0"), gut.replace(b"programm=p\n", b""),
                         gut.replace(b"signatur=", b"signatur_="), gut[:-1] + b"x"):
            with self.assertRaises(fp.PaketFehler):
                fp.paket_lesen(schlecht)

    def test_version(self) -> None:
        self.assertGreater(fp.version_tupel("1.2.10"), fp.version_tupel("1.2.9"))
        self.assertLess(fp.version_tupel("kaputt"), fp.version_tupel("0.0.0"))


class TestUpdate(Basis):
    @classmethod
    def setUpClass(cls) -> None:
        cls.stmp = tempfile.TemporaryDirectory()
        cls.schluessel = Path(cls.stmp.name) / "richtig"
        cls.fremd = Path(cls.stmp.name) / "fremd"
        for ordner in (cls.schluessel, cls.fremd):
            fp.schluessel_anlegen(ordner, "")

    @classmethod
    def tearDownClass(cls) -> None:
        cls.stmp.cleanup()

    def paket(self, version: str = "1.2.1", geraet: str = "vortest", ordner: Path | None = None,
              laenge: int = 40_000) -> bytes:
        firmware = b"\xe9" + bytes(i % 251 for i in range(laenge))
        signiert = fp.kopf_text("verbindungstest", geraet, version, firmware, "2026-12-17 10:30")
        return fp.paket_bauen(signiert, fp.signieren(ordner or self.schluessel, signiert), firmware)

    def hochladen(self, cookie: str | None, paket: bytes, kennung: bool = True) -> tuple[int, dict]:
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        kopf = {"Content-Type": "application/octet-stream", **({"X-ChipRead": "1"} if kennung else {}),
                **({"Cookie": cookie} if cookie else {})}
        try:
            c.request("POST", "/api/firmware", body=paket, headers=kopf)
        except (BrokenPipeError, ConnectionResetError):
            pass   # abgelehnt, bevor alles gesendet war
        r = c.getresponse()
        antwort = json.loads(r.read())
        c.close()
        return r.status, antwort

    def verbunden(self, cookie: str, **werte) -> sim.Falle:
        """Gekoppelt und einmal mit ihren Werten beim Server gemeldet."""
        f = self.gekoppelt(cookie)
        f.schluessel, f.neustart_s = self.schluessel / "oeffentlich.pem", 0
        for name, wert in werte.items():
            setattr(f, name, wert)
        self.warten(f)
        return f

    def warten(self, f: sim.Falle) -> dict:
        self.e.warten_falle_s = 0.05
        return f.anfrage_senden("/falle/warten", f.status())[1]

    def stand(self, cookie: str) -> dict:
        return self.zustand(cookie)["fallen"][0]["update"]

    def freigeben(self, cookie: str, version: str = "1.2.1", fid: str = "falle-test1") -> int:
        return self.web("POST", "/api/update", {"falle": fid, "version": version}, cookie)[0]

    def texte(self, cookie: str) -> list[str]:
        return [e["text"] for e in self.zustand(cookie)["ereignisse"]]

    # ---- Ablage

    def test_hochladen(self) -> None:
        cookie = self.login()
        paket = self.paket()
        self.assertEqual(self.hochladen(None, paket)[0], 401)
        self.assertEqual(self.hochladen(cookie, paket, kennung=False)[0], 401)
        self.assertEqual(self.hochladen(cookie, paket[:-5])[0], 400)
        self.assertEqual(self.zustand(cookie)["firmware"], [])
        self.assertEqual(self.hochladen(cookie, paket), (200, {"ok": True, "geraet": "vortest", "version": "1.2.1"}))
        self.anhalten()
        self.starten()   # übersteht einen Neustart
        self.assertEqual([(x["geraet"], x["version"]) for x in self.zustand(cookie)["firmware"]], [("vortest", "1.2.1")])
        self.hochladen(cookie, self.paket("1.3.0"))   # ersetzt das alte für dieses Gerät
        self.hochladen(cookie, self.paket("1.3.0", "platine"))
        self.assertEqual([(x["geraet"], x["version"]) for x in self.zustand(cookie)["firmware"]],
                         [("platine", "1.3.0"), ("vortest", "1.3.0")])
        self.assertEqual(self.web("POST", "/api/firmware-entfernen", {"geraet": "platine"}, cookie)[0], 200)
        self.assertEqual(self.web("POST", "/api/firmware-entfernen", {"geraet": "../x"}, cookie)[0], 404)
        self.assertEqual([d.name for d in (self.ordner / "firmware").iterdir()], ["vortest.chipfw"])

    def test_zu_gross(self) -> None:
        cookie = self.login()
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        c.putrequest("POST", "/api/firmware")
        for name, wert in (("Cookie", cookie), ("X-ChipRead", "1"), ("Content-Length", str(fp.DATEI_MAX + 1))):
            c.putheader(name, wert)
        c.endheaders()
        self.assertEqual(c.getresponse().status, 413)
        c.close()

    def test_kaputte_datei_stoert_den_start_nicht(self) -> None:
        self.anhalten()
        (self.ordner / "firmware").mkdir()
        (self.ordner / "firmware" / "vortest.chipfw").write_bytes(b"kaputt")
        self.starten()
        self.assertEqual(self.zustand(self.login())["firmware"], [])

    # ---- Freigabe

    def test_nur_passende_updates(self) -> None:
        cookie = self.login()
        f = self.verbunden(cookie)
        self.assertIsNone(self.stand(cookie)["verfuegbar"])
        self.hochladen(cookie, self.paket("9.0.0", "platine"))
        self.assertIsNone(self.stand(cookie)["verfuegbar"])        # anderes Gerät
        self.assertEqual(self.freigeben(cookie, "9.0.0"), 409)
        self.hochladen(cookie, self.paket("1.2.0"))
        self.assertIsNone(self.stand(cookie)["verfuegbar"])        # läuft schon
        self.hochladen(cookie, self.paket("1.2.1"))
        self.assertEqual(self.stand(cookie)["verfuegbar"]["version"], "1.2.1")
        self.assertEqual(self.freigeben(cookie, "1.2.2"), 409)     # nicht die angezeigte Version
        self.assertEqual(self.web("POST", "/api/update", {"falle": "falle-test1", "version": "1.2.1"})[0], 401)
        self.assertEqual(self.freigeben(cookie, fid="gibtsnicht"), 404)
        self.assertEqual(self.freigeben(cookie), 200)
        self.assertEqual(self.freigeben(cookie), 409)              # läuft schon eines
        self.assertEqual(self.warten(f)["version"], "1.2.1")

    def test_alte_firmware_bekommt_keines(self) -> None:
        cookie = self.login()
        f = self.gekoppelt(cookie)
        self.hochladen(cookie, self.paket())
        self.e.warten_falle_s = 0.05
        f.anfrage_senden("/falle/warten", fs.kv_text({"firmware": "verbindungstest 1.1"}))       # kennt geraet nicht
        self.assertIsNone(self.stand(cookie)["verfuegbar"])
        f.anfrage_senden("/falle/warten", fs.kv_text({"geraet": "vortest", "version": "1.2.0", "updates": "nein"}))
        self.assertFalse(self.stand(cookie)["annahme"])
        self.assertEqual(self.freigeben(cookie), 409)

    def test_ohne_freigabe_keine_firmware(self) -> None:
        cookie = self.login()
        f = self.verbunden(cookie)
        self.hochladen(cookie, self.paket())
        frage = fs.kv_text({"version": "1.2.1", "ab": 0, "laenge": 1001})
        self.assertEqual(f.anfrage_senden("/falle/firmware", frage)[0], 409)
        self.assertEqual(self.roh("/falle/firmware", frage, "0" * 32)[0], 401)
        self.assertEqual(self.roh("/falle/firmware", frage)[0], 401)
        self.freigeben(cookie)
        self.assertEqual(f.anfrage_senden("/falle/firmware", frage.replace(b"1.2.1", b"1.2.2"))[0], 409)
        for ab, laenge in ((-1, 10), (10 ** 9, 10), (0, 0)):
            falsch = fs.kv_text({"version": "1.2.1", "ab": ab, "laenge": laenge})
            self.assertEqual(f.anfrage_senden("/falle/firmware", falsch)[0], 400)

    # ---- Ablauf

    def test_update_fertig(self) -> None:
        cookie = self.login()
        f = self.verbunden(cookie)
        self.hochladen(cookie, self.paket())
        self.assertEqual(self.freigeben(cookie), 200)
        self.assertEqual(self.stand(cookie)["stand"]["zustand"], "freigegeben")
        f.ausfuehren(self.warten(f))
        self.assertEqual((f.version, self.stand(cookie)["stand"]["zustand"]), ("1.2.1", "fertig"))
        self.assertEqual(self.stand(cookie)["stand"]["anteil"], 1)
        self.assertEqual(f.update_melden("1.2.1", True), 200)      # Antwort verloren, noch einmal gemeldet
        self.warten(f)
        self.assertIsNone(self.stand(cookie)["verfuegbar"])
        texte = self.texte(cookie)
        self.assertEqual(texte.count("läuft jetzt mit Firmware 1.2.1"), 1)
        self.assertIn("Update auf 1.2.1 freigegeben", texte)
        self.assertTrue(any(x.startswith("Firmware 1.2.1 geladen und geprüft nach") for x in texte), texte)

    def test_fremde_signatur(self) -> None:
        cookie = self.login()
        f = self.verbunden(cookie)
        self.hochladen(cookie, self.paket(ordner=self.fremd))      # der Server kann das nicht erkennen
        self.freigeben(cookie)
        f.ausfuehren(self.warten(f))
        stand = self.stand(cookie)["stand"]
        self.assertEqual((f.version, stand["zustand"]), ("1.2.0", "fehler"))
        self.assertIn("Signatur falsch", stand["text"])
        self.hochladen(cookie, self.paket())                       # das richtige geht danach
        self.assertEqual(self.freigeben(cookie), 200)
        f.ausfuehren(self.warten(f))
        self.assertEqual(f.version, "1.2.1")

    def test_rueckfall(self) -> None:
        cookie = self.login()
        f = self.verbunden(cookie, update_scheitert=True)
        self.hochladen(cookie, self.paket())
        self.freigeben(cookie)
        f.ausfuehren(self.warten(f))
        self.warten(f)
        self.assertEqual((f.version, self.stand(cookie)["stand"]["zustand"]), ("1.2.0", "zurueck"))
        self.assertIn("Update auf 1.2.1 gescheitert: kein Kontakt zum Server im Probelauf", self.texte(cookie))
        self.assertEqual(self.stand(cookie)["verfuegbar"]["version"], "1.2.1")   # noch einmal möglich

    def test_abbrechen(self) -> None:
        cookie = self.login()
        f = self.verbunden(cookie)
        self.hochladen(cookie, self.paket())
        self.freigeben(cookie)
        self.assertEqual(self.web("POST", "/api/update-abbrechen", {"falle": f.id}, cookie)[0], 200)
        self.assertEqual(self.warten(f)["befehl"], "keiner")       # vor dem Abholen zurückgenommen
        self.freigeben(cookie)
        kv = self.warten(f)
        self.assertEqual(f.anfrage_senden("/falle/firmware", fs.kv_text(
            {"version": "1.2.1", "ab": 0, "laenge": 1001}))[0], 200)
        self.assertEqual(self.stand(cookie)["stand"]["zustand"], "laedt")
        self.assertEqual(self.web("POST", "/api/update-abbrechen", {"falle": f.id}, cookie)[0], 200)
        f.ausfuehren(kv)                                           # mitten im Laden: der nächste Teil kommt nicht mehr
        self.assertEqual(f.version, "1.2.0")
        self.assertIsNone(self.stand(cookie)["stand"])
        self.assertEqual(self.web("POST", "/api/update-abbrechen", {"falle": f.id}, cookie)[0], 409)

    def test_falle_gibt_beim_laden_auf(self) -> None:
        cookie = self.login()
        f = self.verbunden(cookie)
        self.hochladen(cookie, self.paket())
        self.freigeben(cookie)
        self.warten(f)
        f.anfrage_senden("/falle/firmware", fs.kv_text({"version": "1.2.1", "ab": 0, "laenge": 1001}))
        self.warten(f)                                             # fragt wieder nach Befehlen, lädt also nicht
        self.assertEqual(self.stand(cookie)["stand"]["zustand"], "fehler")

    def test_befehl_unterwegs_verloren(self) -> None:
        cookie = self.login()
        f = self.verbunden(cookie)
        self.hochladen(cookie, self.paket())
        self.freigeben(cookie)
        self.assertEqual([self.warten(f)["befehl"] for _ in range(4)], ["update"] * 3 + ["keiner"])
        self.assertEqual(self.stand(cookie)["stand"]["zustand"], "fehler")

    def test_server_neu_gestartet(self) -> None:
        cookie = self.login()
        f = self.verbunden(cookie)
        self.hochladen(cookie, self.paket())
        self.freigeben(cookie)
        f.schliessen()
        self.anhalten()
        self.starten()
        f.port = self.port
        self.assertEqual(f.anfrage_senden("/falle/firmware", fs.kv_text(
            {"version": "1.2.1", "ab": 0, "laenge": 10}))[0], 409)   # die Freigabe gilt nicht weiter
        self.assertEqual(f.update_melden("1.2.1", True), 200)      # war schon geladen: das Ergebnis kommt trotzdem an
        self.assertEqual(self.stand(cookie)["stand"]["zustand"], "fertig")
        self.assertEqual(f.anfrage_senden("/falle/update", b"version=x\nergebnis=ok\n")[0], 400)

    def test_waehrenddessen_keine_anderen_befehle(self) -> None:
        cookie = self.login()
        f = self.verbunden(cookie)
        self.hochladen(cookie, self.paket())
        self.web("POST", "/api/befehl", {"falle": f.id, "befehl": "live"}, cookie)
        self.freigeben(cookie)
        self.assertFalse(self.zustand(cookie)["fallen"][0]["live"]["aktiv"])
        status, _, inhalt = self.web("POST", "/api/befehl", {"falle": f.id, "befehl": "ausloesen"}, cookie)
        self.assertEqual((status, json.loads(inhalt)["fehler"]), (409, "Es läuft ein Update"))
        self.assertEqual(self.warten(f)["befehl"], "update")       # das Livebild davor ist weg


class TestHilfen(unittest.TestCase):
    def test_kv(self) -> None:
        text = fs.kv_text({"a": 1, "b": "x\ny=2", "c": True, "d": None})
        self.assertEqual(fs.kv_lesen(text), {"a": "1", "b": "x y=2", "c": "1"})
        self.assertEqual(fs.kv_lesen(b"ohne gleich\n=leer\nk = v \n"), {"k": "v"})

    def test_zeit_text(self) -> None:
        self.assertEqual((fs.zeit_text(0.0123), fs.zeit_text(1.5)), ("12 ms", "1,50 s"))

    def test_alter_text(self) -> None:
        self.assertEqual([fs.alter_text(s) for s in (61, 300, 7200, 93600, 200000)],
                         ["1 min", "5 min", "2 h", "26 h", "2 Tagen"])

    def test_testbild(self) -> None:
        png = sim.testbild(320, 240, 7)
        self.assertEqual(png[:8], b"\x89PNG\r\n\x1a\n")


if __name__ == "__main__":
    unittest.main()
